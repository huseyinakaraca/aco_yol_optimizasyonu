"""
Senaryo 8: Isparta Merkez Afet ve Acil Durum Toplanma Alanları.
0. nokta kalkış/dönüş merkezi (Isparta AFAD İl Müdürlüğü),
diğer 14 nokta toplanma alanlarıdır.
"""

from copy import deepcopy
import googlemaps


TOPLANMA_ALANLARI = [
    {
        "ad": "Isparta AFAD İl Müdürlüğü (Merkez Depo)",
        "adres": "Isparta İl Afet ve Acil Durum Müdürlüğü, Sanayi Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7985,
        "lon": 30.5682,
    },
    {
        "ad": "15 Temmuz Demokrasi Meydanı (Kaymakkapı)",
        "adres": "Kaymakkapı Meydanı, Pirimehmet Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7631,
        "lon": 30.5542,
    },
    {
        "ad": "Isparta Atatürk Şehir Stadyumu",
        "adres": "Isparta Atatürk Stadyumu, Kepeci Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7680,
        "lon": 30.5611,
    },
    {
        "ad": "Gökkubbe Fuar ve Kongre Merkezi",
        "adres": "Gökkubbe Fuar ve Kongre Merkezi, Batıkent Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7684,
        "lon": 30.5190,
    },
    {
        "ad": "Gökçay Mesirelik Alanı",
        "adres": "Gökçay Mesireliği, Merkez, Isparta, Türkiye",
        "lat": 37.7482,
        "lon": 30.5455,
    },
    {
        "ad": "Ayazmana Mesireliği",
        "adres": "Ayazmana Mesireliği, Ayazmana Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7494,
        "lon": 30.5856,
    },
    {
        "ad": "Halıkent Mahallesi Merkez Parkı",
        "adres": "Halıkent Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7519,
        "lon": 30.5755,
    },
    {
        "ad": "Emre Mahallesi Parkı",
        "adres": "Emre Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7497,
        "lon": 30.5536,
    },
    {
        "ad": "Işıkkent Spor Salonu Alanı",
        "adres": "Işıkkent Spor Salonu, Işıkkent Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7605,
        "lon": 30.5250,
    },
    {
        "ad": "Modernevler Mahallesi Parkı",
        "adres": "Modernevler Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7730,
        "lon": 30.5420,
    },
    {
        "ad": "Fatih Mahallesi Zafer Parkı",
        "adres": "Fatih Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7861,
        "lon": 30.5365,
    },
    {
        "ad": "Karaağaç Mahallesi Parkı",
        "adres": "Karaağaç Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7676,
        "lon": 30.5651,
    },
    {
        "ad": "Davraz Mahallesi Parkı",
        "adres": "Davraz Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.7717,
        "lon": 30.5730,
    },
    {
        "ad": "Bahçelievler (Iyaşpark) Alanı",
        "adres": "Iyaşpark AVM, Bahçelievler Mah., Merkez, Isparta, Türkiye",
        "lat": 37.7828,
        "lon": 30.5468,
    },
    {
        "ad": "Çünür Yeni Şehir Parkı",
        "adres": "Çünür Mahallesi, Merkez, Isparta, Türkiye",
        "lat": 37.8178,
        "lon": 30.5447,
    },
]


def varsayilan_noktalari_getir():
    """Isparta toplanma alanlarının kopyasını döndürür."""
    return deepcopy(TOPLANMA_ALANLARI)


def google_ile_koordinat_guncelle(noktalar, api_key):
    """
    Google Maps Geocoding API kullanarak her adresin güncel enlem/boylam
    bilgisini alır ve listeyi günceller.
    """
    gmaps = googlemaps.Client(key=api_key)
    guncel = deepcopy(noktalar)
    basarili = 0

    for nokta in guncel:
        sonuc = gmaps.geocode(nokta["adres"], region="tr", language="tr")
        if sonuc:
            konum = sonuc[0]["geometry"]["location"]
            nokta["lat"] = float(konum["lat"])
            nokta["lon"] = float(konum["lng"])
            basarili += 1

    return guncel, basarili
