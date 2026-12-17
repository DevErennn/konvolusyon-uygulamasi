"""LTI sistem bağlantıları: seri, paralel ve geri besleme.

Seri bağlantı iki sistemin dürtü yanıtlarının konvolüsyonudur; paralel
bağlantı ise toplamıdır. Geri besleme döngüsü, sonsuz bir seri açılımla
sonlu uzunlukta yaklaşıklanır. Tüm fonksiyonlar ``Sinyal`` döndürür ve
Tkinter/Matplotlib'den bağımsızdır.
"""

from __future__ import annotations

import numpy as np

from .cekirdek import konvolusyon
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal
from .yardimci import MAKS_SINYAL_UZUNLUGU


def seri_baglanti(h1: Sinyal, h2: Sinyal) -> Sinyal:
    """İki sistemi seri bağlar: ``h_eq = h1 * h2``.

    Özellikle birleşme özelliğinin sistem karşılığıdır; hangi sıranın
    kullanıldığı sonucu değiştirmez.

    Example:
        >>> h1, h2 = Sinyal([1, 1], 0), Sinyal([1, -1], 0)
        >>> seri_baglanti(h1, h2).degerler.tolist()
        [1.0, 0.0, -1.0]
    """
    if not isinstance(h1, Sinyal) or not isinstance(h2, Sinyal):
        raise GecersizSinyalHatasi("Seri bağlantı girdileri Sinyal olmalı.")
    return konvolusyon(h1, h2, "vektor")


def paralel_baglanti(h1: Sinyal, h2: Sinyal) -> Sinyal:
    """İki sistemi paralel bağlar: ``h_eq = h1 + h2``.

    Dağılma özelliğinin sistem karşılığıdır.

    Example:
        >>> h1, h2 = Sinyal([1, 2], 0), Sinyal([3], -1)
        >>> paralel_baglanti(h1, h2).degerler.tolist()
        [3.0, 1.0, 2.0]
    """
    if not isinstance(h1, Sinyal) or not isinstance(h2, Sinyal):
        raise GecersizSinyalHatasi("Paralel bağlantı girdileri Sinyal olmalı.")
    return h1.topla(h2)


def geri_besleme(
    h1: Sinyal,
    h2: Sinyal,
    uzunluk: int = 100,
    terim_sayisi: int = 50,
) -> Sinyal:
    """Negatif geri beslemeli döngünün eşdeğer dürtü yanıtını yaklaşıklar.

    İleri yol ``h1``, geri besleme yolu ``h2`` olmak üzere kapalı çevrim

    ``H = H1 / (1 + z^{-1} H1 H2) = H1 (1 - z^{-1} H1 H2 + (z^{-1} H1 H2)^2 - ...)``

    serisiyle hesaplanır. Döngüdeki bir örneklik gecikme (``z^{-1}``), çıkışın
    aynı andaki kendisine bağlı olduğu gecikmesiz (cebirsel) döngüyü önler. Seri, ``terim_sayisi`` kadar terimde kesilir ve
    sonuç ilk ``uzunluk`` örnekle sınırlanır. Yaklaşıklık, kararlı sistemlerde
    yeterli sayıda terimle iyileşir.

    Args:
        h1: İleri yol dürtü yanıtı (nedensel).
        h2: Geri besleme yolu dürtü yanıtı (nedensel).
        uzunluk: Döndürülecek örnek sayısı.
        terim_sayisi: Seri açılımda kullanılacak terim sayısı (en az 1).

    Returns:
        Yaklaşık eşdeğer dürtü yanıtı; başlangıç indeksi 0'dır.

    Raises:
        GecersizSinyalHatasi: Girdiler nedensel değilse veya uzunluk geçersizse.

    Example:
        >>> h1 = Sinyal([1.0], 0)
        >>> h2 = Sinyal([0.5], 0)
        >>> geri_besleme(h1, h2, uzunluk=4, terim_sayisi=4).degerler.tolist()
        [1.0, -0.5, 0.25, -0.125]
    """
    if not isinstance(h1, Sinyal) or not isinstance(h2, Sinyal):
        raise GecersizSinyalHatasi("Geri besleme girdileri Sinyal olmalı.")
    if h1.baslangic != 0 or h2.baslangic != 0:
        raise GecersizSinyalHatasi(
            "Geri besleme için dürtü yanıtları 0 indeksinden başlamalı."
        )
    if isinstance(uzunluk, bool) or not isinstance(uzunluk, (int, np.integer)):
        raise GecersizSinyalHatasi("Geri besleme uzunluğu tamsayı olmalı.")
    if int(uzunluk) < 1:
        raise GecersizSinyalHatasi("Geri besleme uzunluğu en az 1 olmalı.")
    if int(uzunluk) > MAKS_SINYAL_UZUNLUGU:
        raise GecersizSinyalHatasi(
            f"Geri besleme uzunluğu en fazla {MAKS_SINYAL_UZUNLUGU} olabilir."
        )
    if isinstance(terim_sayisi, bool) or not isinstance(
        terim_sayisi, (int, np.integer)
    ):
        raise GecersizSinyalHatasi("Terim sayısı tamsayı olmalı.")
    if int(terim_sayisi) < 1:
        raise GecersizSinyalHatasi("Terim sayısı en az 1 olmalı.")

    hedef = int(uzunluk)
    tur = np.result_type(h1.degerler.dtype, h2.degerler.dtype)
    toplam = np.zeros(hedef, dtype=tur)
    # Seri: h1 - z^-1 (h1*h2)*h1 + z^-2 (h1*h2)*(h1*h2)*h1 - ...
    terim = np.zeros(hedef, dtype=tur)
    terim[: min(hedef, h1.uzunluk)] = h1.degerler[:hedef]
    for _ in range(int(terim_sayisi)):
        toplam += terim
        # Bir örnek gecikme, geri besleme döngüsünün nedenselliğini sağlar.
        gecikmeli = np.concatenate((np.zeros(1, dtype=tur), terim))[:hedef]
        ara = konvolusyon(Sinyal(gecikmeli, 0), h2, "vektor")
        ara = konvolusyon(ara, h1, "vektor")
        terim = -ara.degerler[:hedef]
        if not np.any(terim):
            break

    return Sinyal(toplam, 0, "h_geri_besleme")
