"""
Streamlit Arayüzü — Senaryo 8:
Isparta Merkez Afet ve Acil Durum Toplanma Alanları için
Karınca Kolonisi Algoritması (ACO) ile Dron Rota Optimizasyonu.

Çalıştırma:
    streamlit run main.py
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import config
from core.ant_algorithm import aco_calistir
from core.matrix_utils import api_anahtari_yukle, mesafe_matrisi_al
from data.coordinates import google_ile_koordinat_guncelle, varsayilan_noktalari_getir
from visual.plotting import harita_olustur, rota_grafigi_ciz, yakinsama_grafigi_ciz

st.set_page_config(page_title="Isparta Dron ACO Rota Optimizasyonu", layout="wide")

if "noktalar" not in st.session_state:
    st.session_state.noktalar = varsayilan_noktalari_getir()
if "sonuc" not in st.session_state:
    st.session_state.sonuc = None
if "mesafe_matrisi" not in st.session_state:
    st.session_state.mesafe_matrisi = None
if "kaynak_adi" not in st.session_state:
    st.session_state.kaynak_adi = ""

st.title("Isparta Acil Durum Dronu — ACO Rota Optimizasyonu")
st.write(
    "**Senaryo 8:** Isparta AFAD Merkez Depodan kalkan dronun 14 afet toplanma alanına "
    "uğrayıp depoya döndüğü en kısa rotayı Karınca Kolonisi Algoritması (ACO) ile bulur."
)

# --- Sol Panel: API ve ACO Parametreleri ---
with st.sidebar:
    st.header("Ayarlar")

    kayitli_anahtar = api_anahtari_yukle()
    gecici_anahtar = ""
    if kayitli_anahtar:
        st.success("API anahtarı .env / secrets.toml dosyasından yüklendi.")
    else:
        st.warning("API anahtarı bulunamadı (.env veya secrets.toml).")
        gecici_anahtar = st.text_input("Google Maps API Anahtarı (Opsiyonel)", type="password")

    aktif_anahtar = api_anahtari_yukle(gecici_anahtar)

    yontem = st.radio(
        "Mesafe Kaynağı",
        options=["google", "haversine"],
        format_func=lambda x: "Google Maps API (Driving Distance)" if x == "google" else "Kuş Uçuşu (Haversine)",
        index=0 if aktif_anahtar else 1,
    )

    if st.button("Koordinatları Google API ile Doğrula", use_container_width=True):
        if not aktif_anahtar:
            st.error("Önce Google Maps API anahtarı girmelisiniz.")
        else:
            with st.spinner("Google Geocoding API sorgulanıyor..."):
                guncel, adet = google_ile_koordinat_guncelle(st.session_state.noktalar, aktif_anahtar)
                st.session_state.noktalar = guncel
                st.session_state.sonuc = None
                st.success(f"{adet}/{len(guncel)} nokta güncellendi.")

    st.divider()
    st.subheader("ACO Parametreleri")
    karinca_sayisi = st.slider("Karınca Sayısı", 5, 100, config.KARINCA_SAYISI, step=5)
    iterasyon_sayisi = st.slider("İterasyon Sayısı", 10, 300, config.ITERASYON_SAYISI, step=10)
    alpha = st.slider("Feromon Önemi (α)", 0.1, 5.0, config.ALPHA, step=0.1)
    beta = st.slider("Mesafe Önemi (β)", 0.1, 8.0, config.BETA, step=0.1)
    buharlasma = st.slider("Buharlaşma Oranı (ρ)", 0.05, 0.90, config.BUHARLASMA_ORANI, step=0.05)

    baslat = st.button("Algoritmayı Başlat", type="primary", use_container_width=True)

# --- Algoritmayı Çalıştır ---
if baslat:
    try:
        with st.spinner("Mesafe matrisi oluşturuluyor ve ACO çalıştırılıyor..."):
            mesafe, sure, kaynak = mesafe_matrisi_al(
                st.session_state.noktalar,
                yontem=yontem,
                api_key=aktif_anahtar,
                dron_hizi_kmh=config.DRON_HIZI_KMH,
            )
            sonuc = aco_calistir(
                mesafe_matrisi=mesafe,
                sure_matrisi=sure,
                karinca_sayisi=karinca_sayisi,
                iterasyon_sayisi=iterasyon_sayisi,
                alpha=alpha,
                beta=beta,
                buharlasma_orani=buharlasma,
                q=config.Q,
                baslangic_feromon=config.BASLANGIC_FEROMON,
                baslangic_dugumu=config.BASLANGIC_DUGUMU,
                seed=42,
            )
            st.session_state.mesafe_matrisi = mesafe
            st.session_state.sonuc = sonuc
            st.session_state.kaynak_adi = kaynak

            # Grafikleri figure/ klasörüne kaydet
            f1 = rota_grafigi_ciz(
                st.session_state.noktalar,
                sonuc["en_iyi_rota"],
                sonuc["en_iyi_mesafe"],
                kaynak_adi=kaynak,
                kayit_yolu=config.ROTA_GRAFIK_YOLU,
            )
            f2 = yakinsama_grafigi_ciz(
                sonuc["en_iyi_gecmis"],
                sonuc["iterasyon_en_iyi"],
                kayit_yolu=config.YAKINSAMA_GRAFIK_YOLU,
            )
            plt.close(f1)
            plt.close(f2)
    except Exception as hata:
        st.error(f"Hata: {hata}")

# --- Sonuçların Gösterimi ---
sonuc = st.session_state.sonuc
noktalar = st.session_state.noktalar

if sonuc:
    c1, c2, c3 = st.columns(3)
    c1.metric("En Kısa Mesafe", f"{sonuc['en_iyi_mesafe']:.2f} km")
    c2.metric("Tahmini Süre", f"{sonuc['en_iyi_sure']:.1f} dk")
    c3.metric("Nokta Sayısı", f"{len(noktalar)} Nokta")
    st.caption(f"Mesafe Kaynağı: {st.session_state.kaynak_adi}")

tab_harita, tab_grafik, tab_liste = st.tabs(["Harita", "Yakınsama Grafiği ve Rota", "Toplanma Alanları"])

with tab_harita:
    rota = sonuc["en_iyi_rota"] if sonuc else None
    harita = harita_olustur(noktalar, rota=rota)
    st_folium(harita, width=None, height=520, returned_objects=[])

with tab_grafik:
    if not sonuc:
        st.info("Grafikleri görmek için sol panelden 'Algoritmayı Başlat' butonuna basın.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            fig_yak = yakinsama_grafigi_ciz(sonuc["en_iyi_gecmis"], sonuc["iterasyon_en_iyi"])
            st.pyplot(fig_yak, use_container_width=True)
            plt.close(fig_yak)
        with col2:
            fig_rota = rota_grafigi_ciz(
                noktalar, sonuc["en_iyi_rota"], sonuc["en_iyi_mesafe"], st.session_state.kaynak_adi
            )
            st.pyplot(fig_rota, use_container_width=True)
            plt.close(fig_rota)

        st.subheader("Durak Sıralaması")
        mesafe_mat = st.session_state.mesafe_matrisi
        adimlar = []
        toplam = 0.0
        for k in range(len(sonuc["en_iyi_rota"]) - 1):
            u, v = sonuc["en_iyi_rota"][k], sonuc["en_iyi_rota"][k + 1]
            etap = float(mesafe_mat[u, v])
            toplam += etap
            adimlar.append({
                "Etap": k + 1,
                "Nereden": noktalar[u]["ad"],
                "Nereye": noktalar[v]["ad"],
                "Mesafe (km)": round(etap, 2),
                "Toplam (km)": round(toplam, 2),
            })
        st.dataframe(pd.DataFrame(adimlar), use_container_width=True, hide_index=True)

with tab_liste:
    st.dataframe(pd.DataFrame(noktalar), use_container_width=True, hide_index=True)
