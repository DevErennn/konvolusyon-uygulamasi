"""Çapraz ve öz korelasyon.

``r_xy[n] = Σ_k x[k] y[k-n]`` tanımı, ``y`` sinyalinin zamanda ters
çevrilmişiyle konvolüsyon olarak hesaplanır:

``r_xy = x * y[-n]``.

Bu modül Tkinter/Matplotlib'den bağımsızdır.
"""

from __future__ import annotations

import numpy as np

from .cekirdek import konvolusyon
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal


def capraz_korelasyon(x: Sinyal, y: Sinyal) -> Sinyal:
    """İki sinyal arasındaki çapraz korelasyonu döndürür.

    Args:
        x: Birinci sinyal.
        y: İkinci sinyal.

    Returns:
        ``r_xy[n] = Σ x[k] y[k-n]`` korelasyon sinyali. Başlangıç indeksi
        ``x.baslangic - y.bitis``, uzunluğu ``N + M - 1`` olur.

    Example:
        >>> x = Sinyal([1.0, 2.0, 3.0], 0)
        >>> capraz_korelasyon(x, x).degerler.tolist()
        [3.0, 8.0, 14.0, 8.0, 3.0]
    """
    if not isinstance(x, Sinyal) or not isinstance(y, Sinyal):
        raise GecersizSinyalHatasi("Korelasyon girdileri Sinyal olmalı.")
    return konvolusyon(x, y.ters_cevir(), "vektor")


def oz_korelasyon(x: Sinyal) -> Sinyal:
    """Bir sinyalin öz korelasyonunu döndürür.

    ``n = 0`` gecikmesindeki değer sinyalin enerjisine eşittir.

    Example:
        >>> x = Sinyal([1.0, 2.0], 0)
        >>> oz_korelasyon(x).degerler.tolist()
        [2.0, 5.0, 2.0]
    """
    return capraz_korelasyon(x, x)


def normalize_korelasyon(r: Sinyal) -> Sinyal:
    """Korelasyonu sıfır gecikmedeki en büyük genliğe göre ölçekler.

    Öz korelasyonda ``r[0]`` enerji olduğundan sonuç ``[-1, 1]`` aralığına
    yaklaşır. Sıfır sinyalde bölme yapılmaz; sinyal olduğu gibi döner.
    """
    if not isinstance(r, Sinyal):
        raise GecersizSinyalHatasi("Normalize edilecek girdi Sinyal olmalı.")
    en_buyuk = float(np.max(np.abs(r.degerler)))
    if en_buyuk == 0.0:
        return r
    return r.olcekle(1.0 / en_buyuk)
