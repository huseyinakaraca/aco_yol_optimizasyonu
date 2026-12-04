"""
Senaryo 8: Isparta Merkez Afet ve Acil Durum Toplanma Alanları Veri Modülü.

Bu modül:
1. Isparta Merkez'deki kalkış noktası (AFAD İl Müdürlüğü) ve resmi toplanma alanlarının
   adres ve doğrulanmış başlangıç koordinatlarını tutar.
2. Google Maps Geocoding API anahtarı sağlandığında adreslerin güncel koordinatlarını
   doğrudan Google Maps üzerinden sorgulayıp günceller.
"""

from copy import deepcopy
from typing import Dict, List, Optional, Tuple
import googlemaps


# Isparta Merkez Acil Durum Nakliye Dronu Noktaları (0. indeks: Kalkış ve Dönüş Merkezi)
ISPARTA_LOCATIONS: List[Dict] = [
    {
        "id": 0,
        "name": "Isparta AFAD İl Müdürlüğü (Merkez Depo)",
        "neighborhood": "Sanayi Mah.",
        "address": "Isparta İl Afet ve Acil Durum Müdürlüğü, Sanayi Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7985,
        "lon": 30.5682,
        "role": "Kalkış / Dönüş Merkezi",
        "package": "Ana Lojistik İkmal Üssü",
    },
    {
        "id": 1,
        "name": "15 Temmuz Demokrasi Meydanı (Kaymakkapı)",
        "neighborhood": "Pirimehmet Mah.",
        "address": "Kaymakkapı Meydanı, Pirimehmet Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7631,
        "lon": 30.5542,
        "role": "Toplanma Alanı",
        "package": "Acil İlk Yardım ve Travma Kiti",
    },
    {
        "id": 2,
        "name": "Isparta Atatürk Şehir Stadyumu Açık Alanı",
        "neighborhood": "Kepeci Mah.",
        "address": "Isparta Atatürk Stadyumu, Kepeci Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7680,
        "lon": 30.5611,
        "role": "Toplanma Alanı",
        "package": "Tıbbi İlaç ve Serum Paketi",
    },
    {
        "id": 3,
        "name": "Gökkubbe Fuar ve Kongre Merkezi Alanı",
        "neighborhood": "Batıkent Mah.",
        "address": "Gökkubbe Fuar ve Kongre Merkezi, Batıkent Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7684,
        "lon": 30.5190,
        "role": "Toplanma Alanı",
        "package": "Afet Haberleşme ve Güç Ünitesi",
    },
    {
        "id": 4,
        "name": "Gökçay Mesirelik Toplanma Alanı",
        "neighborhood": "Doğancı Mah.",
        "address": "Gökçay Mesireliği, Merkez, Isparta, Türkiye",
        "lat": 37.7482,
        "lon": 30.5455,
        "role": "Toplanma Alanı",
        "package": "Termal Battaniye ve İlk Yardım",
    },
    {
        "id": 5,
        "name": "Ayazmana Mesireliği Toplanma Alanı",
        "neighborhood": "Ayazmana Mah.",
        "address": "Ayazmana Mesireliği, Ayazmana Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7494,
        "lon": 30.5856,
        "role": "Toplanma Alanı",
        "package": "Acil Su Arıtma ve Hijyen Paketi",
    },
    {
        "id": 6,
        "name": "Halıkent Mahallesi Merkez Parkı",
        "neighborhood": "Halıkent Mah.",
        "address": "Halıkent Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7519,
        "lon": 30.5755,
        "role": "Toplanma Alanı",
        "package": "Kronik Hasta İlaç Paketi (İnsülin vb.)",
    },
    {
        "id": 7,
        "name": "Emre Mahallesi Parkı Toplanma Alanı",
        "neighborhood": "Emre Mah.",
        "address": "Emre Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7497,
        "lon": 30.5536,
        "role": "Toplanma Alanı",
        "package": "Bebek Maması ve Pediatrik Tıbbi Kit",
    },
    {
        "id": 8,
        "name": "Işıkkent Spor Salonu Açık Toplanma Alanı",
        "neighborhood": "Işıkkent Mah.",
        "address": "Işıkkent Spor Salonu, Işıkkent Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7605,
        "lon": 30.5250,
        "role": "Toplanma Alanı",
        "package": "Defibrilatör (AED) ve Acil Müdahale",
    },
    {
        "id": 9,
        "name": "Modernevler Mahallesi Parkı",
        "neighborhood": "Modernevler Mah.",
        "address": "Modernevler Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7730,
        "lon": 30.5420,
        "role": "Toplanma Alanı",
        "package": "Tıbbi Sarf ve Bandaj Paketi",
    },
    {
        "id": 10,
        "name": "Fatih Mahallesi Zafer Parkı",
        "neighborhood": "Fatih Mah.",
        "address": "Fatih Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7861,
        "lon": 30.5365,
        "role": "Toplanma Alanı",
        "package": "Acil Gıda Rasyonu ve İlk Yardım",
    },
    {
        "id": 11,
        "name": "Karaağaç Mahallesi Toplanma Parkı",
        "neighborhood": "Karaağaç Mah.",
        "address": "Karaağaç Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7676,
        "lon": 30.5651,
        "role": "Toplanma Alanı",
        "package": "Telsiz Röle ve Aydınlatma Modülü",
    },
    {
        "id": 12,
        "name": "Davraz Mahallesi Parkı Toplanma Alanı",
        "neighborhood": "Davraz Mah.",
        "address": "Davraz Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7717,
        "lon": 30.5730,
        "role": "Toplanma Alanı",
        "package": "Kanama Durdurucu ve Cerrahi Kit",
    },
    {
        "id": 13,
        "name": "Bahçelievler (Iyaşpark) Açık Toplanma Alanı",
        "neighborhood": "Bahçelievler Mah.",
        "address": "Iyaşpark AVM, Bahçelievler Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7828,
        "lon": 30.5468,
        "role": "Toplanma Alanı",
        "package": "Solunum Destek ve Oksijen Kiti",
    },
    {
        "id": 14,
        "name": "Çünür Yeni Şehir Parkı Toplanma Alanı",
        "neighborhood": "Çünür Mah.",
        "address": "Çünür Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.8178,
        "lon": 30.5447,
        "role": "Toplanma Alanı",
        "package": "Çoklu Travma ve Triyaj Paketi",
    },
]


def get_default_locations() -> List[Dict]:
    """Varsayılan Isparta toplanma alanlarının derin kopyasını döndürür."""
    return deepcopy(ISPARTA_LOCATIONS)


def geocode_locations_with_google(
    locations: List[Dict], api_key: str
) -> Tuple[List[Dict], int]:
    """
    Google Maps Geocoding API kullanarak listedeki adreslerin güncel enlem, boylam
    ve resmi adres (formatted_address) bilgilerini çeker.

    Parametreler:
        locations: Lokasyon sözlüklerinin listesi.
        api_key: Google Maps API anahtarı.

    Döndürür:
        (güncellenmiş_lokasyon_listesi, başarılı_sorgu_sayısı)
    """
    gmaps = googlemaps.Client(key=api_key)
    updated_locations = deepcopy(locations)
    success_count = 0

    for item in updated_locations:
        query_address = item.get("address") or f"{item['name']}, Isparta, Türkiye"
        geocode_result = gmaps.geocode(query_address, region="tr", language="tr")

        if geocode_result:
            geometry = geocode_result[0]["geometry"]["location"]
            item["lat"] = float(geometry["lat"])
            item["lon"] = float(geometry["lng"])
            item["formatted_address"] = geocode_result[0].get(
                "formatted_address", query_address
            )
            success_count += 1
        else:
            item["formatted_address"] = query_address

    return updated_locations, success_count


def geocode_single_address(
    name: str, address: str, api_key: Optional[str] = None, lat: float = 0.0, lon: float = 0.0
) -> Dict:
    """
    Kullanıcının arayüzden yeni bir toplanma alanı eklemesi durumunda
    Google Maps API ile (varsa) veya manuel koordinat ile yeni kayıt üretir.
    """
    resolved_lat, resolved_lon = lat, lon
    resolved_address = address

    if api_key:
        gmaps = googlemaps.Client(key=api_key)
        result = gmaps.geocode(address, region="tr", language="tr")
        if not result:
            raise ValueError(f"Google Maps üzerinde adres bulunamadı: {address}")
        loc = result[0]["geometry"]["location"]
        resolved_lat = float(loc["lat"])
        resolved_lon = float(loc["lng"])
        resolved_address = result[0].get("formatted_address", address)

    return {
        "name": name,
        "neighborhood": "Eklenen Nokta",
        "address": resolved_address,
        "lat": resolved_lat,
        "lon": resolved_lon,
        "role": "Toplanma Alanı",
        "package": "Acil Yardım Paketi",
    }
