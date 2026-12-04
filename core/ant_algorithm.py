"""
Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO).

Amaç: Başlangıç noktasından (0: AFAD Depo) çıkıp tüm toplanma alanlarını
birer kez ziyaret ederek tekrar başlangıca dönen en kısa rotayı bulmak.
"""

import numpy as np


def tur_uzunlugu_hesapla(rota, matris):
    """Verilen rotadaki ardışık noktalar arası mesafelerin toplamını döndürür."""
    toplam = 0.0
    for i in range(len(rota) - 1):
        toplam += float(matris[rota[i], rota[i + 1]])
    return toplam


def aco_calistir(
    mesafe_matrisi,
    sure_matrisi=None,
    karinca_sayisi=30,
    iterasyon_sayisi=100,
    alpha=1.0,
    beta=3.0,
    buharlasma_orani=0.35,
    q=100.0,
    baslangic_feromon=0.1,
    baslangic_dugumu=0,
    seed=42,
):
    """
    Karınca Kolonisi Algoritmasını çalıştırır.

    Parametreler:
        mesafe_matrisi   : N x N mesafe matrisi (km)
        karinca_sayisi   : Her iterasyonda tur atan karınca sayısı
        iterasyon_sayisi : Toplam tekrar sayısı
        alpha (α)        : Feromon izinin seçim olasılığına etkisi
        beta (β)         : Yakın mesafenin (1/mesafe) seçim olasılığına etkisi
        buharlasma_orani : Her tur sonunda feromonun azalma oranı (ρ)
        q                : Karıncaların bıraktığı feromon sabiti (Q)
    """
    rng = np.random.default_rng(seed)
    n = len(mesafe_matrisi)

    # 1. Başlangıç feromon matrisi (tau) ve görünürlük matrisi (eta = 1 / mesafe)
    feromon = np.full((n, n), baslangic_feromon, dtype=float)
    np.fill_diagonal(feromon, 0.0)

    gorunurluk = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            if i != j and mesafe_matrisi[i, j] > 0:
                gorunurluk[i, j] = 1.0 / mesafe_matrisi[i, j]

    en_iyi_rota = []
    en_iyi_mesafe = float("inf")
    en_iyi_gecmis = []
    iterasyon_en_iyi = []

    # 2. Ana ACO döngüsü
    for _ in range(iterasyon_sayisi):
        tum_rotalar = []
        tum_mesafeler = []

        # Her karınca kendi turunu oluşturur
        for _ in range(karinca_sayisi):
            rota = [baslangic_dugumu]
            ziyaret_edilmemis = [i for i in range(n) if i != baslangic_dugumu]
            mevcut = baslangic_dugumu

            while ziyaret_edilmemis:
                # Geçiş olasılıkları: (feromon^alpha) * (1/mesafe)^beta
                adaylar = np.array(ziyaret_edilmemis)
                agirliklar = (feromon[mevcut, adaylar] ** alpha) * (
                    gorunurluk[mevcut, adaylar] ** beta
                )

                toplam = agirliklar.sum()
                if toplam > 0:
                    olasiliklar = agirliklar / toplam
                    sonraki = int(rng.choice(adaylar, p=olasiliklar))
                else:
                    sonraki = int(rng.choice(adaylar))

                rota.append(sonraki)
                ziyaret_edilmemis.remove(sonraki)
                mevcut = sonraki

            # Turu kapatmak için başlangıç noktasına (AFAD) geri dön
            rota.append(baslangic_dugumu)
            mesafe = tur_uzunlugu_hesapla(rota, mesafe_matrisi)

            tum_rotalar.append(rota)
            tum_mesafeler.append(mesafe)

            if mesafe < en_iyi_mesafe:
                en_iyi_mesafe = mesafe
                en_iyi_rota = rota

        # 3. Feromon güncelleme: önce buharlaşma, sonra yeni iz ekleme
        feromon *= 1.0 - buharlasma_orani
        for rota, mesafe in zip(tum_rotalar, tum_mesafeler):
            eklenecek_iz = q / mesafe
            for k in range(len(rota) - 1):
                u, v = rota[k], rota[k + 1]
                feromon[u, v] += eklenecek_iz

        feromon = np.maximum(feromon, 1e-10)
        np.fill_diagonal(feromon, 0.0)

        # 4. İterasyon istatistiklerini kaydet
        iterasyon_en_iyi.append(min(tum_mesafeler))
        en_iyi_gecmis.append(en_iyi_mesafe)

    en_iyi_sure = (
        tur_uzunlugu_hesapla(en_iyi_rota, sure_matrisi)
        if sure_matrisi is not None
        else 0.0
    )

    return {
        "en_iyi_rota": en_iyi_rota,
        "en_iyi_mesafe": en_iyi_mesafe,
        "en_iyi_sure": en_iyi_sure,
        "en_iyi_gecmis": en_iyi_gecmis,
        "iterasyon_en_iyi": iterasyon_en_iyi,
    }
