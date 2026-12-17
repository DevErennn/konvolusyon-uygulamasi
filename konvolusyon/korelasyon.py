"""Çapraz ve öz korelasyon.

``r_xy[n] = Σ_k x[k] y*[k-n]`` tanımı, ``y`` sinyalinin zamanda ters
çevrilmiş eşleniğiyle konvolüsyon olarak hesaplanır:

``r_xy = x * y*[-n]``.

Gerçek değerli sinyallerde eşlenik etkisizdir; karmaşık sinyallerde
``r_xx[0]`` değerinin enerjiye eşit olmasını sağlar.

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
        ``r_xy[n] = Σ x[k] y*[k-n]`` korelasyon sinyali. Başlangıç indeksi
        ``x.baslangic - y.bitis``, uzunluğu ``N + M - 1`` olur.

    Example:
        >>> x = Sinyal([1.0, 2.0, 3.0], 0)
        >>> capraz_korelasyon(x, x).degerler.tolist()
        [3.0, 8.0, 14.0, 8.0, 3.0]
    """
    if not isinstance(x, Sinyal) or not isinstance(y, Sinyal):
        raise GecersizSinyalHatasi("Korelasyon girdileri Sinyal olmalı.")
    ters = y.ters_cevir()
    eslenik = Sinyal(np.conj(ters.degerler), ters.baslangic, ters.ad)
    return konvolusyon(x, eslenik, "vektor")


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
    """Korelasyonu en büyük mutlak değeri 1 olacak biçimde ölçekler.

    Öz korelasyonda en büyük değer ``r[0]`` (enerji) olduğundan ``r[0] = 1``
    olur. Sıfır sinyalde bölme yapılmaz; sinyal olduğu gibi döner.
    """
    if not isinstance(r, Sinyal):
        raise GecersizSinyalHatasi("Normalize edilecek girdi Sinyal olmalı.")
    en_buyuk = float(np.max(np.abs(r.degerler)))
    if en_buyuk == 0.0:
        return r
    return r.olcekle(1.0 / en_buyuk)
