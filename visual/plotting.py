"""
Rota ve İterasyon Yakınsama (Convergence) Görselleştirme Modülü.

Bu modül:
1. Folium ile Isparta Merkez haritası üzerinde en kısa dron rotasını interaktif çizer.
2. Matplotlib ile statik rota haritasını (`figure/rota.png`) üretir ve kaydeder.
3. Matplotlib ile iterasyonlara göre en kısa mesafe değişimini (`figure/convergence.png`) çizer.
"""

from pathlib import Path
from typing import Dict, List, Optional

import folium
from folium.plugins import AntPath
import matplotlib.pyplot as plt
import numpy as np


def _ensure_parent_dir(filepath: str) -> Path:
    """Kaydedilecek görselin üst klasörünü (ör. figure/) yoksa oluşturur."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def create_folium_route_map(
    locations: List[Dict],
    route: Optional[List[int]] = None,
    distance_matrix: Optional[np.ndarray] = None,
) -> folium.Map:
    """
    Isparta Merkez toplanma alanlarını ve (varsa) ACO ile hesaplanan en kısa rotayı
    Folium haritası üzerinde gösterir.
    """
    lats = [float(loc["lat"]) for loc in locations]
    lons = [float(loc["lon"]) for loc in locations]
    center_lat = float(np.mean(lats))
    center_lon = float(np.mean(lons))

    fmap = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # Eğer rota hesaplandıysa her düğümün kaçıncı sırada ziyaret edildiğini bul
    visit_order: Dict[int, int] = {}
    if route:
        for step_idx, node_idx in enumerate(route[:-1]):
            visit_order[node_idx] = step_idx

    # Nokta işaretleyicilerini (Marker) ekle
    for idx, loc in enumerate(locations):
        is_depot = idx == 0
        order_num = visit_order.get(idx)

        order_badge = (
            "Kalkış / Dönüş Üssü (0)"
            if is_depot
            else (f"{order_num}. Durak" if order_num is not None else f"Nokta #{idx}")
        )

        popup_html = f"""
        <div style="font-family: Arial, sans-serif; min-width: 220px;">
            <h4 style="margin: 0 0 6px 0; color: {'#b91c1c' if is_depot else '#1d4ed8'};">
                {order_badge}
            </h4>
            <b>{loc['name']}</b><br>
            <small style="color: #555;">{loc.get('neighborhood', '')}</small>
            <hr style="margin: 6px 0;">
            <b>Görev / Paket:</b> {loc.get('package', '-')}<br>
            <b>Koordinat:</b> {loc['lat']:.4f}, {loc['lon']:.4f}
        </div>
        """

        if is_depot:
            icon = folium.Icon(color="red", icon="home", prefix="fa")
        else:
            icon = folium.Icon(color="blue", icon="medkit", prefix="fa")

        folium.Marker(
            location=[float(loc["lat"]), float(loc["lon"])],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{order_badge}: {loc['name']}",
            icon=icon,
        ).add_to(fmap)

        # Harita üzerinde sıra numarasını doğrudan gösteren küçük etiket
        if order_num is not None and not is_depot:
            folium.map.Marker(
                [float(loc["lat"]), float(loc["lon"])],
                icon=folium.DivIcon(
                    icon_size=(26, 26),
                    icon_anchor=(-8, 28),
                    html=(
                        f'<div style="background:#1e3a8a;color:#fff;border-radius:50%;'
                        f'width:22px;height:22px;line-height:22px;text-align:center;'
                        f'font-weight:bold;font-size:11px;border:2px solid #fff;'
                        f'box-shadow:0 1px 4px rgba(0,0,0,0.4);">{order_num}</div>'
                    ),
                ),
            ).add_to(fmap)

    # Rota çizgisini (hareketli karınca/dron izi AntPath ile) haritaya ekle
    if route and len(route) > 1:
        route_coords = [
            [float(locations[node_idx]["lat"]), float(locations[node_idx]["lon"])]
            for node_idx in route
        ]

        AntPath(
            locations=route_coords,
            color="#dc2626",
            pulse_color="#fef08a",
            weight=5,
            opacity=0.85,
            delay=900,
            tooltip="ACO En Kısa Dron Rotası",
        ).add_to(fmap)

        # Her segmentin üzerine mesafe bilgisini ekle (varsa)
        if distance_matrix is not None:
            for i in range(len(route) - 1):
                u, v = route[i], route[i + 1]
                seg_dist = float(distance_matrix[u, v])
                mid_lat = (float(locations[u]["lat"]) + float(locations[v]["lat"])) / 2.0
                mid_lon = (float(locations[u]["lon"]) + float(locations[v]["lon"])) / 2.0
                folium.CircleMarker(
                    location=[mid_lat, mid_lon],
                    radius=3,
                    color="#991b1b",
                    fill=True,
                    fill_opacity=0.9,
                    tooltip=(
                        f"{i + 1}. Etap: {locations[u]['name']} → {locations[v]['name']} "
                        f"({seg_dist:.2f} km)"
                    ),
                ).add_to(fmap)

    return fmap


def plot_static_route(
    locations: List[Dict],
    route: List[int],
    total_distance: float,
    method_label: str = "",
    save_path: Optional[str] = "figure/rota.png",
) -> plt.Figure:
    """
    Bulunan en kısa rotayı koordinat düzleminde oklarla çizer ve `figure/rota.png`
    olarak kaydeder (Notebook ve rapor çıktıları için).
    """
    fig, ax = plt.subplots(figsize=(10, 7), dpi=130)

    lons = [float(loc["lon"]) for loc in locations]
    lats = [float(loc["lat"]) for loc in locations]

    # Rota oklarını çiz
    for step in range(len(route) - 1):
        u, v = route[step], route[step + 1]
        x1, y1 = lons[u], lats[u]
        x2, y2 = lons[v], lats[v]
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="->",
                color="#dc2626",
                lw=1.8,
                shrinkA=6,
                shrinkB=6,
                alpha=0.85,
            ),
        )

    # Noktaları çiz
    ax.scatter(
        lons[1:],
        lats[1:],
        c="#2563eb",
        s=90,
        zorder=4,
        edgecolors="white",
        linewidth=1.2,
        label="Afet Toplanma Alanları",
    )
    ax.scatter(
        [lons[0]],
        [lats[0]],
        c="#dc2626",
        s=190,
        marker="*",
        zorder=5,
        edgecolors="black",
        linewidth=1.0,
        label="Kalkış/Dönüş: Isparta AFAD Merkezi",
    )

    # Sıra numaralarını ve kısa isimleri yazdır
    visit_step = {node_idx: s for s, node_idx in enumerate(route[:-1])}
    for idx, loc in enumerate(locations):
        step_no = visit_step.get(idx, idx)
        short_label = loc["name"].split("(")[0].strip()[:22]
        prefix = "MERKEZ" if idx == 0 else f"{step_no}"
        ax.annotate(
            f"{prefix}: {short_label}",
            (lons[idx], lats[idx]),
            textcoords="offset points",
            xytext=(5, 6),
            fontsize=8,
            fontweight="bold" if idx == 0 else "normal",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#cbd5e1", alpha=0.85),
        )

    subtitle = f" ({method_label})" if method_label else ""
    ax.set_title(
        f"En Kısa Acil Durum Dron Rotası — Toplam: {total_distance:.2f} km{subtitle}",
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Boylam (Longitude)", fontsize=10)
    ax.set_ylabel("Enlem (Latitude)", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="best", frameon=True)
    fig.tight_layout()

    if save_path:
        out = _ensure_parent_dir(save_path)
        fig.savefig(out, dpi=150, bbox_inches="tight")

    return fig


def plot_convergence(
    global_best_history: List[float],
    iteration_best_history: Optional[List[float]] = None,
    iteration_mean_history: Optional[List[float]] = None,
    save_path: Optional[str] = "figure/convergence.png",
) -> plt.Figure:
    """
    İterasyonlara göre en kısa mesafenin değişimini (yakınsama grafiği) çizer
    ve `figure/convergence.png` olarak kaydeder.
    """
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=130)
    iterations = np.arange(1, len(global_best_history) + 1)

    if iteration_mean_history is not None:
        ax.plot(
            iterations,
            iteration_mean_history,
            color="#94a3b8",
            linestyle=":",
            linewidth=1.3,
            label="İterasyon Ortalaması",
        )

    if iteration_best_history is not None:
        ax.plot(
            iterations,
            iteration_best_history,
            color="#60a5fa",
            alpha=0.65,
            linewidth=1.4,
            label="İterasyon En Kısa Mesafe",
        )

    ax.plot(
        iterations,
        global_best_history,
        color="#dc2626",
        linewidth=2.5,
        label="Küresel En Kısa Mesafe (Global Best)",
    )

    best_val = float(np.min(global_best_history))
    best_iter = int(np.argmin(global_best_history)) + 1
    ax.scatter([best_iter], [best_val], color="#dc2626", s=65, zorder=5)
    ax.annotate(
        f"En Kısa: {best_val:.2f} km ({best_iter}. iterasyon)",
        xy=(best_iter, best_val),
        xytext=(max(1, len(iterations) * 0.45), best_val + (max(global_best_history) - best_val) * 0.18 + 0.2),
        arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1.2),
        fontsize=9,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#fef2f2", ec="#dc2626"),
    )

    ax.set_title(
        "ACO Yakınsama Grafiği (İterasyonlara Göre En Kısa Mesafe Değişimi)",
        fontsize=12,
        fontweight="bold",
        pad=10,
    )
    ax.set_xlabel("İterasyon Sayısı", fontsize=10)
    ax.set_ylabel("Toplam Rota Mesafesi (km)", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()

    if save_path:
        out = _ensure_parent_dir(save_path)
        fig.savefig(out, dpi=150, bbox_inches="tight")

    return fig
