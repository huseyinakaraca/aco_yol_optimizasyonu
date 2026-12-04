"""
Streamlit Ana Uygulama Dosyası — Senaryo 8:
Isparta Merkez Afet ve Acil Durum Toplanma Alanlarına Acil Durum Nakliye Dronu
ile Paket Taşıma İçin Karınca Kolonisi Algoritması (ACO) Rota Optimizasyonu.

Çalıştırmak için:
    streamlit run main.py
"""

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import config
from core.ant_algorithm import AntColonyOptimizer
from core.matrix_utils import get_distance_matrix, load_api_key
from data.coordinates import (
    geocode_locations_with_google,
    geocode_single_address,
    get_default_locations,
)
from visual.plotting import (
    create_folium_route_map,
    plot_convergence,
    plot_static_route,
)

# --- Sayfa Yapılandırması ---
st.set_page_config(
    page_title="Isparta Acil Durum Dronu — ACO Rota Optimizasyonu",
    page_icon="🚁",
    layout="wide",
)

# --- Session State Başlatma ---
if "locations" not in st.session_state:
    st.session_state.locations = get_default_locations()
if "aco_result" not in st.session_state:
    st.session_state.aco_result = None
if "distance_matrix" not in st.session_state:
    st.session_state.distance_matrix = None
if "duration_matrix" not in st.session_state:
    st.session_state.duration_matrix = None
if "method_used" not in st.session_state:
    st.session_state.method_used = ""

# --- Başlık ve Senaryo Özeti ---
st.title("🚁 Isparta Merkez Acil Durum Nakliye Dronu Rota Optimizasyonu")
st.markdown(
    """
    **Senaryo 8:** Isparta AFAD İl Müdürlüğü lojistik merkezinden havalanan acil durum nakliye dronunun,
    Isparta Merkez'deki **Afet ve Acil Durum Toplanma Alanlarına** tıbbi ve yaşamsal yardım paketlerini
    dağıtıp tekrar merkeze döndüğü **en kısa rotanın Karınca Kolonisi Algoritması (ACO)** ile belirlenmesi.
    """
)

# --- Sol Panel (Sidebar): API ve ACO Parametreleri ---
with st.sidebar:
    st.header("⚙️ Kontrol Paneli")

    # 1. API Anahtarı ve Mesafe Kaynağı
    st.subheader("1. Google Maps API ve Mesafe Türü")
    detected_key = load_api_key()
    temp_api_key = ""

    if detected_key:
        st.success("API anahtarı güvenli dosyadan (.env / secrets.toml) yüklendi.")
    else:
        st.warning(
            "`.env` veya `.streamlit/secrets.toml` içinde API anahtarı bulunamadı."
        )
        temp_api_key = st.text_input(
            "Geçici Google Maps API Anahtarı (İsteğe Bağlı)",
            type="password",
            help="Kalıcı kullanım için .env dosyasına GOOGLE_MAPS_API_KEY ekleyin.",
        )

    active_api_key = load_api_key(temp_api_key)

    distance_method = st.radio(
        "Mesafe Matrisi Yöntemi",
        options=["google_driving", "haversine"],
        format_func=lambda x: (
            "Google Maps API (Driving Distance)"
            if x == "google_driving"
            else "Dron Kuş Uçuşu Mesafe (Haversine)"
        ),
        index=0 if active_api_key else 1,
        help=(
            "Ödev kriteri gereği Google Maps API Driving Distance desteklenir. "
            "API anahtarı henüz girilmediyse Haversine (kuş uçuşu) modunda da test edebilirsiniz."
        ),
    )

    refresh_api_cache = st.checkbox(
        "API önbelleğini yoksay (Canlı sorgula)",
        value=False,
        help="İşaretlenirse mesafe matrisi yerel önbellek yerine doğrudan Google Maps API'den yeniden çekilir.",
    )

    if st.button("📍 Koordinatları Google Geocoding ile Doğrula", width="stretch"):
        if not active_api_key:
            st.error("Geocoding sorgusu için önce Google Maps API anahtarı giriniz.")
        else:
            with st.spinner("Google Maps Geocoding API üzerinden koordinatlar alınıyor..."):
                try:
                    updated_locs, count = geocode_locations_with_google(
                        st.session_state.locations, active_api_key
                    )
                    st.session_state.locations = updated_locs
                    st.session_state.aco_result = None
                    st.success(f"{count}/{len(updated_locs)} noktanın koordinatı güncellendi!")
                except Exception as exc:
                    st.error(f"Geocoding hatası: {exc}")

    st.divider()

    # 2. ACO Algoritma Parametreleri
    st.subheader("2. ACO Algoritma Parametreleri")
    ant_count = st.slider(
        "Karınca Sayısı",
        min_value=5,
        max_value=120,
        value=config.DEFAULT_ANT_COUNT,
        step=5,
        help="Her iterasyonda tüm toplanma alanlarını gezen yapay karınca sayısı.",
    )
    iterations = st.slider(
        "İterasyon Sayısı",
        min_value=10,
        max_value=400,
        value=config.DEFAULT_ITERATIONS,
        step=10,
        help="Algoritmanın toplam tekrar (jenerasyon) sayısı.",
    )
    alpha = st.slider(
        "Feromon Önemi (α)",
        min_value=0.1,
        max_value=5.0,
        value=float(config.DEFAULT_ALPHA),
        step=0.1,
        help="Yollardaki feromon izinin bir sonraki nokta seçimine etkisi.",
    )
    beta = st.slider(
        "Sezgisel/Mesafe Önemi (β)",
        min_value=0.1,
        max_value=8.0,
        value=float(config.DEFAULT_BETA),
        step=0.1,
        help="Yakın mesafeli noktaların seçilme eğilimini belirleyen katsayı (1/mesafe).",
    )
    evaporation = st.slider(
        "Buharlaşma Oranı (ρ)",
        min_value=0.05,
        max_value=0.90,
        value=float(config.DEFAULT_EVAPORATION),
        step=0.05,
        help="Her iterasyon sonunda mevcut feromonun ne kadarının buharlaşacağı.",
    )
    q_constant = st.number_input(
        "Feromon Sabiti (Q)",
        min_value=1.0,
        max_value=1000.0,
        value=float(config.DEFAULT_Q),
        step=10.0,
    )
    use_fixed_seed = st.checkbox("Sabit Rastgelelik Tohumu (Tekrarlanabilirlik)", value=False)
    seed_value = (
        st.number_input("Seed Değeri", min_value=0, max_value=99999, value=config.DEFAULT_RANDOM_SEED)
        if use_fixed_seed
        else None
    )

    run_button = st.button(
        "🚀 Algoritmayı Başlat ve En Kısa Rotayı Bul",
        type="primary",
        width="stretch",
    )

# --- Algoritmayı Çalıştırma ---
if run_button:
    if distance_method == "google_driving" and not active_api_key:
        st.error(
            "Google Maps API (Driving Distance) seçildi ancak API anahtarı bulunamadı! "
            "Lütfen `.env` dosyasına `GOOGLE_MAPS_API_KEY` ekleyin veya sol panelden geçici anahtar girin "
            "(ya da test için 'Dron Kuş Uçuşu Mesafe (Haversine)' seçeneğini işaretleyin)."
        )
    else:
        with st.spinner("Mesafe matrisi hazırlanıyor ve Karınca Kolonisi Algoritması çalıştırılıyor..."):
            try:
                dist_mat, dur_mat, method_label = get_distance_matrix(
                    locations=st.session_state.locations,
                    method=distance_method,
                    api_key=active_api_key,
                    use_cache=not refresh_api_cache,
                    drone_speed_kmh=config.AVERAGE_DRONE_SPEED_KMH,
                )

                optimizer = AntColonyOptimizer(
                    distance_matrix=dist_mat,
                    ant_count=ant_count,
                    iterations=iterations,
                    alpha=alpha,
                    beta=beta,
                    evaporation_rate=evaporation,
                    q=q_constant,
                    initial_pheromone=config.DEFAULT_INITIAL_PHEROMONE,
                    start_node=config.START_NODE_INDEX,
                    random_seed=int(seed_value) if seed_value is not None else None,
                )
                result = optimizer.run(duration_matrix=dur_mat)

                st.session_state.distance_matrix = dist_mat
                st.session_state.duration_matrix = dur_mat
                st.session_state.aco_result = result
                st.session_state.method_used = method_label

                # Çıktı görsellerini figure/ klasörüne kaydet (.gitignore ile korunur)
                fig_r = plot_static_route(
                    st.session_state.locations,
                    result.best_route,
                    result.best_distance,
                    method_label=method_label,
                    save_path=config.ROUTE_FIGURE_PATH,
                )
                fig_c = plot_convergence(
                    result.global_best_history,
                    result.iteration_best_history,
                    result.iteration_mean_history,
                    save_path=config.CONVERGENCE_FIGURE_PATH,
                )
                import matplotlib.pyplot as plt

                plt.close(fig_r)
                plt.close(fig_c)

            except Exception as exc:
                st.error(f"Çalıştırma sırasında hata oluştu: {exc}")

# --- Sonuç Özeti Kartları ---
aco_res = st.session_state.aco_result
locations = st.session_state.locations

if aco_res is not None:
    initial_best = aco_res.iteration_best_history[0]
    improvement_pct = (
        ((initial_best - aco_res.best_distance) / initial_best) * 100.0
        if initial_best > 0
        else 0.0
    )

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("En Kısa Toplam Mesafe", f"{aco_res.best_distance:.2f} km")
    col_m2.metric("Tahmini Toplam Süre", f"{aco_res.best_duration:.1f} dk")
    col_m3.metric("Toplanma Alanı Sayısı", f"{len(locations) - 1} Nokta (+1 Üs)")
    col_m4.metric("İlk İterasyona Göre Kazanç", f"%{improvement_pct:.1f}")
    st.caption(f"**Kullanılan Mesafe Verisi:** {st.session_state.method_used}")

# --- Sekmeli Ana Görünüm ---
tab_map, tab_charts, tab_locations, tab_matrix = st.tabs(
    [
        "🗺️ Harita ve En Kısa Rota",
        "📈 Yakınsama Grafiği & Rota Adımları",
        "📍 Toplanma Alanları (Ekle / Düzenle)",
        "🔢 Mesafe Matrisi",
    ]
)

with tab_map:
    st.subheader("Isparta Merkez Toplanma Alanları ve En Kısa Dron Rotası")
    if aco_res is None:
        st.info(
            "Haritada şu anda Isparta AFAD Lojistik Merkezi (kırmızı) ve toplanma alanları (mavi) "
            "gösterilmektedir. En kısa rotayı çizdirmek için sol panelden **Algoritmayı Başlat** butonuna tıklayın."
        )

    folium_map = create_folium_route_map(
        locations=locations,
        route=aco_res.best_route if aco_res else None,
        distance_matrix=st.session_state.distance_matrix,
    )
    st_folium(folium_map, width=None, height=560, returned_objects=[])

with tab_charts:
    if aco_res is None:
        st.info("Yakınsama grafiğini ve adım adım teslimat sırasını görmek için algoritmayı başlatın.")
    else:
        col_left, col_right = st.columns([1.15, 1.0])

        with col_left:
            st.subheader("İterasyonlara Göre En Kısa Mesafe Değişimi")
            conv_fig = plot_convergence(
                aco_res.global_best_history,
                aco_res.iteration_best_history,
                aco_res.iteration_mean_history,
                save_path=None,
            )
            st.pyplot(conv_fig, width="stretch")

        with col_right:
            st.subheader("Statik Rota Çizimi")
            static_fig = plot_static_route(
                locations,
                aco_res.best_route,
                aco_res.best_distance,
                method_label=st.session_state.method_used,
                save_path=None,
            )
            st.pyplot(static_fig, width="stretch")

        st.subheader("📋 Optimum Dron Teslimat Sıralaması")
        dist_mat = st.session_state.distance_matrix
        dur_mat = st.session_state.duration_matrix
        steps_data = []
        cumulative_km = 0.0

        for step_idx in range(len(aco_res.best_route) - 1):
            u = aco_res.best_route[step_idx]
            v = aco_res.best_route[step_idx + 1]
            leg_km = float(dist_mat[u, v])
            leg_min = float(dur_mat[u, v]) if dur_mat is not None else 0.0
            cumulative_km += leg_km
            steps_data.append(
                {
                    "Etap": step_idx + 1,
                    "Kalkış Noktası": locations[u]["name"],
                    "Varış Noktası": locations[v]["name"],
                    "Teslim Edilen Paket": locations[v].get("package", "-"),
                    "Etap Mesafesi (km)": round(leg_km, 2),
                    "Kümülatif Mesafe (km)": round(cumulative_km, 2),
                    "Tahmini Süre (dk)": round(leg_min, 1),
                }
            )

        st.dataframe(pd.DataFrame(steps_data), width="stretch", hide_index=True)

with tab_locations:
    st.subheader("Isparta Merkez Afet ve Acil Durum Toplanma Alanları Listesi")
    loc_df = pd.DataFrame(
        [
            {
                "Sıra / ID": idx,
                "Rol": loc.get("role", ""),
                "Toplanma Alanı Adı": loc["name"],
                "Mahalle": loc.get("neighborhood", ""),
                "Enlem (Lat)": round(float(loc["lat"]), 5),
                "Boylam (Lon)": round(float(loc["lon"]), 5),
                "Taşınacak Paket": loc.get("package", ""),
                "Adres": loc.get("address", ""),
            }
            for idx, loc in enumerate(locations)
        ]
    )
    st.dataframe(loc_df, width="stretch", hide_index=True)

    with st.expander("➕ Yeni Toplanma Alanı Ekle"):
        with st.form("add_location_form"):
            c1, c2 = st.columns(2)
            new_name = c1.text_input(
                "Toplanma Alanı Adı", placeholder="Örn: SDÜ Doğu Kampüsü Meydanı"
            )
            new_pkg = c2.text_input(
                "Taşınacak Acil Paket", value="Acil İlk Yardım Paketi"
            )
            new_address = st.text_input(
                "Google Maps Adresi (Geocoding için)",
                placeholder="Örn: Süleyman Demirel Üniversitesi Doğu Kampüsü, Merkez, Isparta",
            )
            c3, c4 = st.columns(2)
            manual_lat = c3.number_input("Enlem (API yoksa manuel)", value=37.8295, format="%.5f")
            manual_lon = c4.number_input("Boylam (API yoksa manuel)", value=30.5262, format="%.5f")

            submitted = st.form_submit_button("Listeye Ekle")
            if submitted:
                if not new_name.strip():
                    st.warning("Lütfen toplanma alanı adını girin.")
                else:
                    try:
                        new_entry = geocode_single_address(
                            name=new_name.strip(),
                            address=new_address.strip() or f"{new_name}, Isparta, Türkiye",
                            api_key=active_api_key if active_api_key else None,
                            lat=manual_lat,
                            lon=manual_lon,
                        )
                        new_entry["id"] = len(st.session_state.locations)
                        new_entry["package"] = new_pkg.strip() or "Acil Yardım Paketi"
                        st.session_state.locations.append(new_entry)
                        st.session_state.aco_result = None
                        st.success(f"'{new_name}' başarıyla eklendi! Algoritmayı yeniden çalıştırabilirsiniz.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Lokasyon eklenemedi: {exc}")

    if len(locations) > 15:
        if st.button("🔄 Varsayılan 15 Isparta Noktasına Sıfırla"):
            st.session_state.locations = get_default_locations()
            st.session_state.aco_result = None
            st.rerun()

with tab_matrix:
    st.subheader("Noktalar Arası Mesafe Matrisi (km)")
    if st.session_state.distance_matrix is None:
        st.info("Mesafe matrisini oluşturmak için sol panelden algoritmayı çalıştırın.")
    else:
        short_names = [f"{i}-{loc['name'][:18]}" for i, loc in enumerate(locations)]
        mat_df = pd.DataFrame(
            st.session_state.distance_matrix,
            index=short_names,
            columns=short_names,
        ).round(2)
        st.dataframe(mat_df, width="stretch")
