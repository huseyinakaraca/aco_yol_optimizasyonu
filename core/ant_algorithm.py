"""
Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO) Çekirdek Modülü.

Senaryo 8 kapsamında Isparta AFAD merkezinden kalkan nakliye dronunun tüm afet
ve acil durum toplanma alanlarına uğrayıp tekrar merkeze döndüğü en kısa kapalı
rotayı (Gezgin Satıcı Problemi - TSP) bulur.
"""

from dataclasses import dataclass
from typing import List, Optional
import numpy as np


@dataclass
class ACOResult:
    """ACO çalıştırma sonuçlarını düzenli şekilde tutan veri sınıfı."""

    best_route: List[int]                 # En kısa tur düğüm sırası (başlangıç ve bitiş aynı)
    best_distance: float                  # En kısa turun toplam mesafesi (km)
    best_duration: float                  # En kısa turun toplam süresi (dakika)
    global_best_history: List[float]      # İterasyonlara göre küresel en kısa mesafe (yakınsama)
    iteration_best_history: List[float]   # Her iterasyonun kendi en kısa mesafesi
    iteration_mean_history: List[float]   # Her iterasyondaki karıncaların ortalama mesafesi
    pheromone_matrix: np.ndarray          # Son feromon matrisi


class AntColonyOptimizer:
    """
    Karınca Kolonisi Algoritması (Ant System) sınıfı.

    Parametreler:
        distance_matrix: N x N boyutunda mesafe matrisi (km).
        ant_count: Her iterasyonda rota oluşturan karınca sayısı.
        iterations: Toplam iterasyon sayısı.
        alpha (α): Feromon yoğunluğunun seçim olasılığına etkisi.
        beta (β): Sezgisel bilginin (1 / mesafe) seçim olasılığına etkisi.
        evaporation_rate (ρ): Feromon buharlaşma oranı (0 ile 1 arasında).
        q: Karıncaların bıraktığı toplam feromon miktarı sabiti (Q).
        initial_pheromone: Başlangıç feromon seviyesi (τ0).
        start_node: Dronun kalkış ve dönüş yapacağı merkez indeks (varsayılan: 0).
        random_seed: Tekrarlanabilir sonuçlar için rastgelelik tohumu (opsiyonel).
    """

    def __init__(
        self,
        distance_matrix: np.ndarray,
        ant_count: int = 30,
        iterations: int = 100,
        alpha: float = 1.0,
        beta: float = 3.0,
        evaporation_rate: float = 0.35,
        q: float = 100.0,
        initial_pheromone: float = 0.1,
        start_node: int = 0,
        random_seed: Optional[int] = None,
    ) -> None:
        self.distance_matrix = np.array(distance_matrix, dtype=float)
        self.num_nodes = self.distance_matrix.shape[0]

        if self.num_nodes < 2:
            raise ValueError("Rota optimizasyonu için en az 2 nokta gereklidir.")
        if not (0.0 <= evaporation_rate < 1.0):
            raise ValueError("Buharlaşma oranı [0.0, 1.0) aralığında olmalıdır.")

        self.ant_count = max(1, int(ant_count))
        self.iterations = max(1, int(iterations))
        self.alpha = float(alpha)
        self.beta = float(beta)
        self.evaporation_rate = float(evaporation_rate)
        self.q = float(q)
        self.initial_pheromone = float(initial_pheromone)
        self.start_node = int(start_node)
        self.rng = np.random.default_rng(random_seed)

        # Feromon matrisi (τ): başlangıçta tüm kenarlarda eşit yoğunluk
        self.pheromone = np.full(
            (self.num_nodes, self.num_nodes),
            fill_value=self.initial_pheromone,
            dtype=float,
        )
        np.fill_diagonal(self.pheromone, 0.0)

        # Sezgisel görünürlük matrisi (η = 1 / mesafe): sıfıra bölünmeyi önlemek için küçük epsilon eklenir
        with np.errstate(divide="ignore"):
            self.visibility = np.where(
                self.distance_matrix > 1e-9,
                1.0 / np.maximum(self.distance_matrix, 1e-9),
                0.0,
            )
        np.fill_diagonal(self.visibility, 0.0)

    def _select_next_node(self, current_node: int, unvisited: List[int]) -> int:
        """
        Mevcut düğümden ziyaret edilmemiş düğümlere geçiş olasılıklarını hesaplar
        ve rulet tekerleği (roulette wheel) yöntemiyle bir sonraki durağı seçer.

        Formül:
            P(i -> j) = [τ(i,j)^α * η(i,j)^β] / Σ [τ(i,k)^α * η(i,k)^β]
        """
        candidates = np.array(unvisited, dtype=int)

        tau = np.power(self.pheromone[current_node, candidates], self.alpha)
        eta = np.power(self.visibility[current_node, candidates], self.beta)
        weights = tau * eta

        total_weight = float(np.sum(weights))
        if total_weight <= 0.0 or not np.isfinite(total_weight):
            # Tüm ağırlıklar çok küçülürse eşit olasılıkla rastgele seç
            return int(self.rng.choice(candidates))

        probabilities = weights / total_weight
        return int(self.rng.choice(candidates, p=probabilities))

    def _construct_single_ant_tour(self) -> List[int]:
        """Tek bir karınca için başlangıç noktasından başlayıp tüm noktaları gezen kapalı tur üretir."""
        tour = [self.start_node]
        unvisited = [ idx for idx in range(self.num_nodes) if idx != self.start_node ]

        current_node = self.start_node
        while unvisited:
            next_node = self._select_next_node(current_node, unvisited)
            tour.append(next_node)
            unvisited.remove(next_node)
            current_node = next_node

        # Turu kapatmak için tekrar başlangıç merkezine (AFAD Depo) dön
        tour.append(self.start_node)
        return tour

    def calculate_tour_cost(
        self, tour: List[int], matrix: Optional[np.ndarray] = None
    ) -> float:
        """Verilen kapalı turun belirtilen matris üzerindeki toplam maliyetini (mesafe/süre) hesaplar."""
        target_matrix = self.distance_matrix if matrix is None else matrix
        total = 0.0
        for i in range(len(tour) - 1):
            total += float(target_matrix[tour[i], tour[i + 1]])
        return total

    def _update_pheromones(self, all_tours: List[List[int]], all_distances: List[float]) -> None:
        """
        İterasyon sonunda tüm kenarlarda buharlaşma uygular ve karıncaların
        buldukları tur uzunluklarıyla ters orantılı feromon bırakmasını sağlar.
        """
        # 1. Buharlaşma aşaması: τ <- (1 - ρ) * τ
        self.pheromone *= (1.0 - self.evaporation_rate)

        # 2. Feromon ekleme aşaması: Δτ = Q / L_k
        for tour, dist in zip(all_tours, all_distances):
            if dist <= 0.0:
                continue
            deposit = self.q / dist
            for i in range(len(tour) - 1):
                u, v = tour[i], tour[i + 1]
                self.pheromone[u, v] += deposit

        # Sayısal kararlılık için alt sınır koruması
        self.pheromone = np.maximum(self.pheromone, 1e-10)
        np.fill_diagonal(self.pheromone, 0.0)

    def run(self, duration_matrix: Optional[np.ndarray] = None) -> ACOResult:
        """
        ACO algoritmasını belirlenen iterasyon sayısı boyunca çalıştırır ve
        en kısa rotayı yakınsama geçmişiyle birlikte döndürür.
        """
        best_route: List[int] = []
        best_distance: float = float("inf")

        global_best_history: List[float] = []
        iteration_best_history: List[float] = []
        iteration_mean_history: List[float] = []

        for _ in range(self.iterations):
            all_tours: List[List[int]] = []
            all_distances: List[float] = []

            for _ant in range(self.ant_count):
                tour = self._construct_single_ant_tour()
                dist = self.calculate_tour_cost(tour)
                all_tours.append(tour)
                all_distances.append(dist)

                if dist < best_distance:
                    best_distance = dist
                    best_route = tour

            # Feromon matrisini buharlaştır ve güncelle
            self._update_pheromones(all_tours, all_distances)

            # İstatistikleri kaydet
            iter_best = float(np.min(all_distances))
            iter_mean = float(np.mean(all_distances))

            iteration_best_history.append(iter_best)
            iteration_mean_history.append(iter_mean)
            global_best_history.append(best_distance)

        best_duration = 0.0
        if duration_matrix is not None and best_route:
            best_duration = self.calculate_tour_cost(best_route, duration_matrix)

        return ACOResult(
            best_route=best_route,
            best_distance=best_distance,
            best_duration=best_duration,
            global_best_history=global_best_history,
            iteration_best_history=iteration_best_history,
            iteration_mean_history=iteration_mean_history,
            pheromone_matrix=self.pheromone.copy(),
        )
