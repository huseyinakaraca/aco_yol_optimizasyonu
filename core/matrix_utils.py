"""
Google Maps Distance Matrix API ve Mesafe Matrisi Yardımcı Modülü.
API anahtarını .env veya .streamlit/secrets.toml dosyasından güvenli şekilde okur.
"""

import os
from pathlib import Path

import googlemaps
import numpy as np
from dotenv import load_dotenv

from core.haversine import haversine_matrisi_olustur

PROJE_KOK = Path(__file__).resolve().parent.parent
load_dotenv(PROJE_KOK / ".env")


def api_anahtari_yukle(gecici_anahtar=None):
    """
    Google Maps API anahtarını sırasıyla arar:
    1. Arayüzden/fonksiyondan verilen geçici anahtar
    2. .env dosyasındaki GOOGLE_MAPS_API_KEY
    3. .streamlit/secrets.toml içindeki GOOGLE_MAPS_API_KEY
    """
    if gecici_anahtar and gecici_anahtar.strip():
        return gecici_anahtar.strip()

    env_key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
    if env_key:
        return env_key

    secrets_dosyasi = PROJE_KOK / ".streamlit" / "secrets.toml"
    if secrets_dosyasi.exists():
        try:
            import streamlit as st

            secret_key = str(st.secrets.get("GOOGLE_MAPS_API_KEY", "")).strip()
            if secret_key:
                return secret_key
        except Exception:
            pass

    return ""


def google_mesafe_matrisi_olustur(noktalar, api_key):
    """
    Google Maps Distance Matrix API kullanarak noktalar arası gerçek
    karayolu mesafesi (km) ve süresi (dk) matrislerini oluşturur.
    """
    gmaps = googlemaps.Client(key=api_key.strip())
    n = len(noktalar)
    mesafe = np.zeros((n, n), dtype=float)
    sure = np.zeros((n, n), dtype=float)

    koordinatlar = [(p["lat"], p["lon"]) for p in noktalar]
    yedek_haversine = haversine_matrisi_olustur(noktalar)

    # Google API tek istekte en fazla 100 eleman (satır x sütun) destekler
    parca_boyutu = max(1, min(25, 100 // n))

    for baslangic in range(0, n, parca_boyutu):
        bitis = min(baslangic + parca_boyutu, n)
        yanit = gmaps.distance_matrix(
            origins=koordinatlar[baslangic:bitis],
            destinations=koordinatlar,
            mode="driving",
            language="tr",
            units="metric",
        )

        for satir_no, satir in enumerate(yanit.get("rows", [])):
            i = baslangic + satir_no
            for j, eleman in enumerate(satir.get("elements", [])):
                if i == j:
                    mesafe[i, j] = 0.0
                    sure[i, j] = 0.0
                elif eleman.get("status") == "OK":
                    mesafe[i, j] = eleman["distance"]["value"] / 1000.0
                    sure[i, j] = eleman["duration"]["value"] / 60.0
                else:
                    mesafe[i, j] = yedek_haversine[i, j]
                    sure[i, j] = yedek_haversine[i, j] * 1.5

    return mesafe, sure


def mesafe_matrisi_al(noktalar, yontem="google", api_key=None, dron_hizi_kmh=60.0):
    """Seçilen yönteme göre (mesafe_matrisi, sure_matrisi, kaynak_adi) döndürür."""
    anahtar = api_anahtari_yukle(api_key)

    if yontem == "google":
        if not anahtar:
            raise ValueError("Google Maps API anahtarı bulunamadı (.env veya secrets.toml kontrol edin).")
        mesafe, sure = google_mesafe_matrisi_olustur(noktalar, anahtar)
        return mesafe, sure, "Google Maps API (Driving Distance)"

    mesafe = haversine_matrisi_olustur(noktalar)
    sure = (mesafe / dron_hizi_kmh) * 60.0
    return mesafe, sure, "Kuş Uçuşu Mesafe (Haversine)"
