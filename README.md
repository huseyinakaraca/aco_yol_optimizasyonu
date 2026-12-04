# Isparta'da Afet Anı Dron Teslimatı: Karınca Kolonisi ile Rota Bulma

Ders ödevi · Senaryo 8 · Hüseyin Arif Karaca (2412721058)

## Problem

Isparta'da bir afet olduğunu düşünelim. Isparta AFAD İl Müdürlüğü'ndeki depodan kalkan bir dron,
şehir merkezindeki toplanma alanlarına sırayla yardım malzemesi bırakıp depoya geri dönüyor.
Dronun pili de zamanı da sınırlı olduğu için **her alana tam bir kez uğrayan ve toplamı en kısa
olan kapalı turu** bulmamız gerekiyor. Bu, klasik Gezgin Satıcı Problemi'nin (TSP) bir örneği.

15 nokta için olası tur sayısı 14! ≈ 87 milyar. Hepsini denemek yerine Karınca Kolonisi
Algoritması (ACO) ile iyi bir çözüme iterasyonlarla yaklaşıyoruz.

## Çözüm Akışı

1. `data/coordinates.py` depoyu ve toplanma alanlarını adres + koordinat olarak tutar.
2. `core/matrix_utils.py` noktalar arası mesafeyi Google Maps Distance Matrix API'den (karayolu)
   alır. API anahtarı yoksa `core/haversine.py` ile kuş uçuşu mesafeye geçer.
3. `core/ant_algorithm.py` karıncaları turlara çıkarır, feromonu günceller, en iyi turu saklar.
4. `visual/plotting.py` rotayı haritada, iterasyon başına mesafe düşüşünü grafikte gösterir.
5. `main.py` hepsini Streamlit arayüzünde birleştirir.

## ACO Burada Nasıl Çalışıyor?

Her karınca depodan çıkar, gitmediği noktalardan birini olasılıkla seçer. Bir kenarın seçilme
ağırlığı iki şeyin çarpımıdır:

```
ağırlık(i→j) = feromon(i,j)^α  ×  (1 / mesafe(i,j))^β
```

- **α** büyüdükçe karıncalar önceki iyi turların izini daha çok takip eder.
- **β** büyüdükçe karıncalar yakındaki noktaya daha çok yönelir (açgözlü davranış).

Tüm karıncalar turunu bitirince feromon güncellenir:

```
feromon ← (1 − ρ) × feromon  +  Σ (Q / tur_uzunluğu)
```

Önce **ρ** oranında buharlaşma olur (kötü izler silinir), sonra kısa tur yapan karıncalar
yoluna daha çok feromon bırakır. Birkaç düzine iterasyon sonra kısa kenarlar belirginleşir.

| Parametre | Anlamı | Varsayılan |
|---|---|---|
| Karınca sayısı | Her iterasyondaki tur sayısı | 30 |
| İterasyon | Tekrar sayısı | 100 |
| α | İz takibi ağırlığı | 1.0 |
| β | Mesafe tercihi ağırlığı | 3.0 |
| ρ | Buharlaşma oranı | 0.35 |
| Q | Bırakılan feromon sabiti | 100 |

Değerleri `config.py` içinden ya da arayüzün sol panelinden değiştirebilirsin.

## Kurulum ve Çalıştırma

```bash
git clone https://github.com/huseyinakaraca/aco_drone_rotasi.git
cd aco_drone_rotasi
pip install -r requirements.txt
```

Google Maps anahtarını (Geocoding + Distance Matrix API açık) proje köküne `.env` dosyası
olarak koy. Bu dosya `.gitignore`'dadır, GitHub'a gitmez:

```
GOOGLE_MAPS_API_KEY="buraya_kendi_anahtarin"
```

Anahtarı `.streamlit/secrets.toml` içine `GOOGLE_MAPS_API_KEY = "..."` olarak da yazabilirsin.

```bash
streamlit run main.py
```

Anahtar yoksa arayüz uyarı verir ve Haversine (kuş uçuşu) seçeneğiyle yine çalışır.

## Klasör Düzeni

```
main.py                 arayüz
config.py               varsayılan ACO ayarları
data/coordinates.py     noktalar ve geocoding
core/haversine.py       kuş uçuşu mesafe
core/matrix_utils.py    Google mesafe matrisi + önbellek
core/ant_algorithm.py   ACO
visual/plotting.py      harita ve grafikler
aco_drone_rotasi.ipynb  adım adım anlatım (teslim dosyası)
figure/                 çıktı görselleri (GitHub'a yüklenmez)
```

## Sınırlamalar

- Dron düz uçar, araç yolu kullanmaz. Karayolu mesafesi ödev şartı olduğu için varsayılan
  tercih budur, kuş uçuşu ise karşılaştırma için bırakıldı.
- ACO en iyi sonucu **garanti etmez**, iyi bir yaklaşık çözüm üretir. Farklı rastgele
  tohumlarda sonuç biraz değişebilir.
- Pil kapasitesi, yük ağırlığı ve rüzgâr modellenmedi.
- Toplanma alanı koordinatlarının resmî listeyle (e-Devlet sorgusu) teyit edilmesi gerekir.
