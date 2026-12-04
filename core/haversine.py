"""
İki koordinat arasındaki kuş uçuşu mesafeyi (km) Haversine formülü ile hesaplar.
"""

import math
import numpy as np


def haversine_km(lat1, lon1, lat2, lon2):
    """İki enlem/boylam noktası arasındaki mesafeyi kilometre cinsinden döndürür."""
    r = 6371.0  # Dünya yarıçapı (km)

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def haversine_matrisi_olustur(noktalar):
    """Tüm noktalar arasında N x N kuş uçuşu mesafe matrisi (km) oluşturur."""
    n = len(noktalar)
    matris = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(i + 1, n):
            d = haversine_km(
                noktalar[i]["lat"],
                noktalar[i]["lon"],
                noktalar[j]["lat"],
                noktalar[j]["lon"],
            )
            matris[i, j] = d
            matris[j, i] = d

    return matris
