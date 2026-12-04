"""
Google Maps Distance Matrix API ve Mesafe Matrisi Yardımcı Modülü.

Bu modül:
1. API anahtarını güvenli biçimde `.env` veya `.streamlit/secrets.toml` dosyasından okur.
2. Google Maps Distance Matrix API üzerinden `driving` (karayolu) mesafelerini çekerek
   N x N mesafe (km) ve süre (dakika) matrislerini oluşturur.
3. API'nin tek sorguda 100 eleman (origins x destinations <= 100) sınırına takılmamak için
   istekleri otomatik olarak parçalara (batch) bölerek gönderir.
4. Gereksiz API kotası tüketimini önlemek için yerel önbellekleme (cache) destekler.
"""

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import googlemaps
import numpy as np
from dotenv import load_dotenv

from core.haversine import create_haversine_matrix

# Proje kök dizinindeki .env dosyasını yükle
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def load_api_key(override_key: Optional[str] = None) -> str:
    """
    Google Maps API anahtarını öncelik sırasıyla yükler:
    1. Fonksiyona doğrudan verilen geçici anahtar (override_key)
    2. Ortam değişkeni / `.env` dosyası (`GOOGLE_MAPS_API_KEY`)
    3. `.streamlit/secrets.toml` dosyası (`st.secrets["GOOGLE_MAPS_API_KEY"]`)
    """
    if override_key and override_key.strip():
        return override_key.strip()

    env_key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
    if env_key:
        return env_key

    # Streamlit secrets kontrolü (Streamlit dışında çalışırken hata vermemesi için korumalı)
    secrets_path = PROJECT_ROOT / ".streamlit" / "secrets.toml"
    if secrets_path.exists():
        try:
            import streamlit as st

            secret_key = str(st.secrets.get("GOOGLE_MAPS_API_KEY", "")).strip()
            if secret_key:
                return secret_key
        except Exception:
            pass

    return ""


def _build_cache_path(locations: List[Dict], mode: str) -> Path:
    """Lokasyon listesinin koordinat/adres özetine göre yerel önbellek dosya yolunu üretir."""
    signature = json.dumps(
        [
            {
                "name": loc.get("name"),
                "address": loc.get("address"),
                "lat": round(float(loc.get("lat", 0.0)), 5),
                "lon": round(float(loc.get("lon", 0.0)), 5),
            }
            for loc in locations
        ],
        ensure_ascii=False,
        sort_keys=True,
    )
    digest = hashlib.md5(signature.encode("utf-8")).hexdigest()[:10]
    return PROJECT_ROOT / "data" / f"cache_{mode}_{digest}.json"


def create_google_distance_matrix(
    locations: List[Dict],
    api_key: str,
    mode: str = "driving",
    use_cache: bool = True,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Google Maps Distance Matrix API kullanarak lokasyonlar arası gerçek yol mesafesi (km)
    ve tahmini sürüş süresi (dk) matrislerini oluşturur.

    Not: Google Distance Matrix API tek bir çağrıda en fazla 100 eleman döndürdüğü için,
    satırlar (origins) güvenli bloklar halinde sorgulanır.
    """
    if not api_key or not api_key.strip():
        raise ValueError(
            "Google Maps API anahtarı bulunamadı! Lütfen .env veya .streamlit/secrets.toml "
            "dosyasına GOOGLE_MAPS_API_KEY değerini ekleyin."
        )

    cache_path = _build_cache_path(locations, mode)
    if use_cache and cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            return (
                np.array(cached["distance_km"], dtype=float),
                np.array(cached["duration_min"], dtype=float),
            )
        except Exception:
            pass

    gmaps = googlemaps.Client(key=api_key.strip())
    n = len(locations)
    distance_matrix = np.zeros((n, n), dtype=float)
    duration_matrix = np.zeros((n, n), dtype=float)

    # Koordinat çiftleri üzerinden sorgulama (Geocoding ile doğrulanmış koordinatlar en kesin sonucu verir)
    coord_points = [(float(loc["lat"]), float(loc["lon"])) for loc in locations]
    fallback_haversine = create_haversine_matrix(coord_points)

    # Her istekte (batch_size * n <= 100) olacak şekilde origin satırlarını böl
    batch_size = max(1, min(25, 100 // max(1, n)))

    for start_idx in range(0, n, batch_size):
        end_idx = min(start_idx + batch_size, n)
        origins_batch = coord_points[start_idx:end_idx]

        response = gmaps.distance_matrix(
            origins=origins_batch,
            destinations=coord_points,
            mode=mode,
            language="tr",
            units="metric",
        )

        rows = response.get("rows", [])
        for local_i, row in enumerate(rows):
            global_i = start_idx + local_i
            elements = row.get("elements", [])
            for j, element in enumerate(elements):
                if global_i == j:
                    distance_matrix[global_i, j] = 0.0
                    duration_matrix[global_i, j] = 0.0
                elif element.get("status") == "OK":
                    # API metre ve saniye döndürür -> km ve dakikaya çeviriyoruz
                    distance_matrix[global_i, j] = (
                        element["distance"]["value"] / 1000.0
                    )
                    duration_matrix[global_i, j] = element["duration"]["value"] / 60.0
                else:
                    # Nadiren yol bulunamazsa kuş uçuşu mesafe ile güvenli yedekleme yap
                    distance_matrix[global_i, j] = fallback_haversine[global_i, j]
                    duration_matrix[global_i, j] = fallback_haversine[global_i, j] * 1.5

    if use_cache:
        try:
            cache_payload = {
                "mode": mode,
                "distance_km": distance_matrix.tolist(),
                "duration_min": duration_matrix.tolist(),
            }
            cache_path.write_text(
                json.dumps(cache_payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except Exception:
            pass

    return distance_matrix, duration_matrix


def get_distance_matrix(
    locations: List[Dict],
    method: str = "google_driving",
    api_key: Optional[str] = None,
    use_cache: bool = True,
    drone_speed_kmh: float = 60.0,
) -> Tuple[np.ndarray, np.ndarray, str]:
    """
    Seçilen yönteme göre mesafe (km) ve süre (dk) matrislerini döndürür.

    Parametreler:
        method:
            - "google_driving": Google Maps Distance Matrix API (Driving Distance - Zorunlu Kriter)
            - "haversine": Dron Kuş Uçuşu Mesafesi (Haversine Formülü)

    Döndürür:
        (distance_matrix_km, duration_matrix_min, kullanılan_yöntem_açıklaması)
    """
    resolved_key = load_api_key(api_key)

    if method == "google_driving":
        dist_km, dur_min = create_google_distance_matrix(
            locations=locations,
            api_key=resolved_key,
            mode="driving",
            use_cache=use_cache,
        )
        return dist_km, dur_min, "Google Maps API (Driving Distance)"

    coords = [(float(loc["lat"]), float(loc["lon"])) for loc in locations]
    dist_km = create_haversine_matrix(coords)
    dur_min = (dist_km / max(1.0, drone_speed_kmh)) * 60.0
    return dist_km, dur_min, "Kuş Uçuşu Dron Mesafesi (Haversine)"
