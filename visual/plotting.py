"""
Harita (Folium) ve Grafik (Matplotlib) Görselleştirme Modülü.
"""

from pathlib import Path
import folium
import matplotlib.pyplot as plt
import numpy as np


def _klasor_olustur(dosya_yolu):
    yol = Path(dosya_yolu)
    yol.parent.mkdir(parents=True, exist_ok=True)
    return yol


def harita_olustur(noktalar, rota=None):
    """Isparta toplanma alanlarını ve bulunan en kısa rotayı Folium haritasında çizer."""
    merkez_lat = float(np.mean([p["lat"] for p in noktalar]))
    merkez_lon = float(np.mean([p["lon"] for p in noktalar]))

    harita = folium.Map(
        location=[merkez_lat, merkez_lon],
        zoom_start=13,
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
    )

    ziyaret_sirasi = {}
    if rota:
        for sira, dugum in enumerate(rota[:-1]):
            ziyaret_sirasi[dugum] = sira

    for idx, nokta in enumerate(noktalar):
        sira = ziyaret_sirasi.get(idx)
        etiket = "MERKEZ (0)" if idx == 0 else (f"{sira}. Durak" if sira else f"Nokta {idx}")
        renk = "red" if idx == 0 else "blue"

        folium.Marker(
            location=[nokta["lat"], nokta["lon"]],
            popup=f"<b>{etiket}</b><br>{nokta['ad']}",
            tooltip=f"{etiket}: {nokta['ad']}",
            icon=folium.Icon(color=renk),
        ).add_to(harita)

    if rota:
        cizgi_noktalari = [[noktalar[i]["lat"], noktalar[i]["lon"]] for i in rota]
        folium.PolyLine(
            locations=cizgi_noktalari,
            color="red",
            weight=4,
            opacity=0.85,
            tooltip="ACO En Kısa Rota",
        ).add_to(harita)

    return harita


def rota_grafigi_ciz(noktalar, rota, toplam_mesafe, kaynak_adi="", kayit_yolu=None):
    """En kısa rotayı koordinat düzleminde oklarla çizer."""
    fig, ax = plt.subplots(figsize=(9, 6))

    lons = [p["lon"] for p in noktalar]
    lats = [p["lat"] for p in noktalar]

    for k in range(len(rota) - 1):
        u, v = rota[k], rota[k + 1]
        ax.annotate(
            "",
            xy=(lons[v], lats[v]),
            xytext=(lons[u], lats[u]),
            arrowprops=dict(arrowstyle="->", color="red", lw=1.6),
        )

    ax.scatter(lons[1:], lats[1:], c="blue", s=70, zorder=4, label="Toplanma Alanları")
    ax.scatter([lons[0]], [lats[0]], c="red", s=160, marker="*", zorder=5, label="AFAD Merkez")

    sira_haritasi = {dugum: sira for sira, dugum in enumerate(rota[:-1])}
    for idx, nokta in enumerate(noktalar):
        etiket = "0-AFAD" if idx == 0 else str(sira_haritasi.get(idx, idx))
        ax.annotate(etiket, (lons[idx], lats[idx]), xytext=(5, 5), textcoords="offset points", fontsize=9)

    baslik = f"ACO En Kısa Dron Rotası — Toplam: {toplam_mesafe:.2f} km"
    if kaynak_adi:
        baslik += f"\n({kaynak_adi})"
    ax.set_title(baslik)
    ax.set_xlabel("Boylam (Lon)")
    ax.set_ylabel("Enlem (Lat)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()

    if kayit_yolu:
        fig.savefig(_klasor_olustur(kayit_yolu), dpi=150)

    return fig


def yakinsama_grafigi_ciz(en_iyi_gecmis, iterasyon_en_iyi=None, kayit_yolu=None):
    """İterasyonlara göre en kısa mesafenin değişimini (yakınsama) çizer."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    iterasyonlar = range(1, len(en_iyi_gecmis) + 1)

    if iterasyon_en_iyi is not None:
        ax.plot(iterasyonlar, iterasyon_en_iyi, color="skyblue", alpha=0.7, label="İterasyon En İyisi")

    ax.plot(iterasyonlar, en_iyi_gecmis, color="red", lw=2.2, label="Genel En Kısa Mesafe")
    ax.set_title("İterasyonlara Göre En Kısa Mesafe Değişimi")
    ax.set_xlabel("İterasyon")
    ax.set_ylabel("Toplam Mesafe (km)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()

    if kayit_yolu:
        fig.savefig(_klasor_olustur(kayit_yolu), dpi=150)

    return fig
