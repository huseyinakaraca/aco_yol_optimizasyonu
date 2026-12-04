"""
Karınca Kolonisi Algoritması (ACO) için varsayılan ayarlar.
Tüm parametreler buradan veya Streamlit arayüzünden değiştirilebilir.
"""

# ACO varsayılan parametreleri
KARINCA_SAYISI = 30        # Her iterasyondaki karınca sayısı
ITERASYON_SAYISI = 100     # Toplam döngü (iterasyon) sayısı
ALPHA = 1.0                # Feromon izinin ağırlığı (α)
BETA = 3.0                 # Mesafe yakınlığının ağırlığı (β)
BUHARLASMA_ORANI = 0.35    # Feromon buharlaşma oranı (ρ)
Q = 100.0                  # Bırakılan feromon sabiti (Q)
BASLANGIC_FEROMON = 0.1    # Başlangıç feromon seviyesi

# Senaryo 8 ayarları
BASLANGIC_DUGUMU = 0       # 0: Isparta AFAD İl Müdürlüğü (kalkış/dönüş)
DRON_HIZI_KMH = 60.0       # Haversine modunda tahmini süre hesabı için hız

# Grafik kayıt yolları (.gitignore ile korunur)
ROTA_GRAFIK_YOLU = "figure/rota.png"
YAKINSAMA_GRAFIK_YOLU = "figure/convergence.png"
