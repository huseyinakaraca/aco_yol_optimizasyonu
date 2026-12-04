# Isparta Acil Durum Dronu — ACO Yol Optimizasyonu (Senaryo 8)

**Öğrenci:** Hüseyin Arif Karaca  
**Okul No:** 2412721058  
**GitHub Repo:** https://github.com/huseyinakaraca/aco_yol_optimizasyonu  

## Problem Tanımı

Senaryo 8 kapsamında, Isparta AFAD İl Müdürlüğü deposundan kalkan bir acil durum nakliye dronunun Isparta merkezdeki **14 Afet ve Acil Durum Toplanma Alanına** paket bırakıp tekrar merkeze dönmesi için en kısa rotanın **Karınca Kolonisi Algoritması (ACO)** ile bulunması hedeflenmiştir.

## Nasıl Çalışır?

1. **Veri (`data/coordinates.py`):** 1 merkez depo + 14 toplanma alanının adres ve koordinatlarını tutar; Google Maps Geocoding API ile koordinatları güncelleyebilir.
2. **Mesafe Matrisi (`core/matrix_utils.py`, `core/haversine.py`):** Google Maps Distance Matrix API (`driving`) ile noktalar arası gerçek yol mesafelerini alır. API anahtarı yoksa Haversine (kuş uçuşu) mesafe ile çalışır.
3. **ACO Algoritması (`core/ant_algorithm.py`):**
   - Her karınca bir sonraki durağı `feromon^α × (1/mesafe)^β` ağırlığına göre olasılıkla seçer.
   - Tur sonunda feromonlar `ρ` oranında buharlaşır ve kısa tur yapan karıncalar `Q / mesafe` kadar daha fazla feromon bırakır.
4. **Görselleştirme ve Arayüz (`visual/plotting.py`, `main.py`):** Streamlit üzerinden parametre ayarlama, Folium harita çizimi ve yakınsama grafiği sunar.

## Kurulum ve Çalıştırma

```bash
git clone https://github.com/huseyinakaraca/aco_yol_optimizasyonu.git
cd aco_yol_optimizasyonu
pip install -r requirements.txt
```

Proje kök dizininde `.env` dosyası oluşturup kendi Google Maps API anahtarınızı ekleyin (`.gitignore` ile korunur, GitHub'a yüklenmez):

```env
GOOGLE_MAPS_API_KEY=buraya_api_anahtarinizi_yazin
```

Alternatif olarak `.streamlit/secrets.toml` dosyasına da yazabilirsiniz.

Streamlit uygulamasını başlatmak için:

```bash
streamlit run main.py
```

## Klasör Yapısı

```text
aco_yol_optimizasyonu/
├── main.py                      # Streamlit ana uygulama
├── config.py                    # ACO varsayılan parametreleri
├── requirements.txt             # Gerekli Python kütüphaneleri
├── aco_yol_optimizasyonu.ipynb  # Google Colab teslim notebook'u
├── data/
│   └── coordinates.py           # Isparta toplanma alanları ve Geocoding
├── core/
│   ├── haversine.py             # Kuş uçuşu mesafe hesabı
│   ├── matrix_utils.py          # Google Maps Distance Matrix API
│   └── ant_algorithm.py         # Karınca Kolonisi Algoritması (ACO)
├── visual/
│   └── plotting.py              # Folium harita ve Matplotlib grafikleri
├── .gitignore                   # .env, secrets.toml ve figure/ koruması
└── README.md                    # Proje açıklaması
```
