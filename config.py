"""
ACO (Karınca Kolonisi Algoritması) ve Uygulama Varsayılan Yapılandırma Ayarları.
Tüm parametreler hem buradan hem de Streamlit arayüzünden dinamik olarak değiştirilebilir.
"""

# --- Karınca Kolonisi Algoritması (ACO) Varsayılan Parametreleri ---
DEFAULT_ANT_COUNT = 30          # Her iterasyonda tura çıkan karınca sayısı
DEFAULT_ITERATIONS = 100        # Toplam iterasyon (döngü) sayısı
DEFAULT_ALPHA = 1.0             # Feromon izinin seçim olasılığına etkisi (α)
DEFAULT_BETA = 3.0              # Sezgisel bilginin (1 / mesafe) seçim olasılığına etkisi (β)
DEFAULT_EVAPORATION = 0.35      # Feromon buharlaşma oranı (ρ) [0.0 - 1.0 arası]
DEFAULT_Q = 100.0               # Karıncaların bıraktığı toplam feromon sabiti (Q)
DEFAULT_INITIAL_PHEROMONE = 0.1 # Başlangıç feromon yoğunluğu (τ0)
DEFAULT_RANDOM_SEED = 42        # Tekrarlanabilir sonuçlar için varsayılan tohum değeri

# --- Senaryo 8: Isparta Merkez Acil Durum Nakliye Dronu Ayarları ---
SCENARIO_TITLE = "Senaryo 8: Isparta Merkez Acil Durum Nakliye Dronu Rota Optimizasyonu"
START_NODE_INDEX = 0            # Kalkış ve dönüş noktası (0: Isparta AFAD İl Müdürlüğü)
AVERAGE_DRONE_SPEED_KMH = 60.0  # Tahmini uçuş süresi hesabı için ortalama dron hızı (km/sa)

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

# --- Çıktı Klasör ve Dosya Yolları ---
FIGURE_DIR = str(PROJECT_DIR / "figure")
ROUTE_FIGURE_PATH = str(PROJECT_DIR / "figure" / "rota.png")
CONVERGENCE_FIGURE_PATH = str(PROJECT_DIR / "figure" / "convergence.png")
