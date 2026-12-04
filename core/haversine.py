"""
Haversine Formülü ile Kuş Uçuşu (Dron Hava Hattı) Mesafe Hesaplama Modülü.

İki coğrafi koordinat (enlem, boylam) arasındaki Dünya eğriliğini dikkate alan
en kısa küresel yüzey mesafesini kilometre (km) cinsinden hesaplar.
"""

import math
from typing import List, Tuple
import numpy as np

# Dünya'nın ortalama yarıçapı (kilometre)
EARTH_RADIUS_KM = 6371.0


def haversine_distance(
    coord1: Tuple[float, float], coord2: Tuple[float, float]
) -> float:
    """
    İki (lat, lon) koordinatı arasındaki kuş uçuşu mesafeyi km olarak döndürür.

    Formül:
        a = sin²(Δφ/2) + cos(φ1) * cos(φ2) * sin²(Δλ/2)
        c = 2 * atan2(√a, √(1−a))
        d = R * c
    """
    lat1, lon1 = coord1
    lat2, lon2 = coord2

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    return EARTH_RADIUS_KM * c


def create_haversine_matrix(coordinates: List[Tuple[float, float]]) -> np.ndarray:
    """
    Verilen koordinat listesi için N x N boyutunda simetrik kuş uçuşu
    mesafe matrisi (km) oluşturur.
    """
    n = len(coordinates)
    matrix = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(i + 1, n):
            dist = haversine_distance(coordinates[i], coordinates[j])
            matrix[i, j] = dist
            matrix[j, i] = dist

    return matrix
