"""Ters konvolüsyon (dekonvolüsyon).

``y = x * h`` ilişkisinde ``x`` bilinmiyorken, ``h[0] != 0`` koşuluyla
polinom bölmesi (yinelemeli geri yerine koyma) kullanılarak ``x`` bulunur.
Sayısal olarak kararsız olabilir; gürültülü çıktılarda sonuç hızla bozulur.
Modül Tkinter/Matplotlib'den bağımsızdır.
"""

from __future__ import annotations

import warnings

import numpy as np

from .cekirdek import konvolusyon
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal

VARSAYILAN_UYARI_ESIGI = 1e-6
"""Göreli artık bu eşiği aşarsa sayısal kararsızlık uyarısı verilir."""


def dekonvolusyon(
    y: Sinyal,
    h: Sinyal,
    uyari_esigi: float = VARSAYILAN_UYARI_ESIGI,
) -> Sinyal:
    """``y = x * h`` denkleminden ``x`` sinyalini yinelemeli olarak çözer.

    Args:
        y: Konvolüsyon çıktısı.
        h: Bilinen dürtü yanıtı; ``h[0]`` sıfırdan farklı olmalı.
        uyari_esigi: Artık/giriş oranı bu değeri aşarsa uyarı verilir.

    Returns:
        Tahmin edilen ``x`` sinyali. Uzunluğu ``len(y) - len(h) + 1``,
        başlangıcı ``y.baslangic - h.baslangic`` olur.

    Raises:
        GecersizSinyalHatasi: Girdiler ``Sinyal`` değilse, ``y`` çok kısaysa,
            ``h[0]`` sıfıra çok yakınsa veya eşik negatifse.

    Example:
        >>> x = Sinyal([1, 2, 3], 0)
        >>> h = Sinyal([1, 1], 0)
        >>> y = konvolusyon(x, h, "vektor")
        >>> dekonvolusyon(y, h).degerler.tolist()
        [1.0, 2.0, 3.0]
    """
    if not isinstance(y, Sinyal) or not isinstance(h, Sinyal):
        raise GecersizSinyalHatasi("Dekonvolüsyon girdileri Sinyal olmalı.")
    if uyari_esigi < 0:
        raise GecersizSinyalHatasi("Uyarı eşiği negatif olamaz.")
    if y.uzunluk < h.uzunluk:
        raise GecersizSinyalHatasi(
            "Çıktı sinyali dürtü yanıtından kısa; dekonvolüsyon yapılamaz."
        )
    if abs(h.degerler[0]) <= np.finfo(float).eps:
        raise GecersizSinyalHatasi(
            "h[0] sıfıra çok yakın; dekonvolüsyon sayısal olarak kararsız."
        )

    n = y.uzunluk - h.uzunluk + 1
    m = h.uzunluk
    tur = np.result_type(y.degerler.dtype, h.degerler.dtype)
    xd = np.zeros(n, dtype=tur)
    hd = h.degerler.astype(tur)
    yd = y.degerler.astype(tur)

    for i in range(n):
        birikim = yd[i]
        for k in range(1, min(i + 1, m)):
            birikim -= hd[k] * xd[i - k]
        xd[i] = birikim / hd[0]

    tahmin = Sinyal(xd, y.baslangic - h.baslangic, "x_tahmin")
    artık = konvolusyon(tahmin, h, "vektor")
    karsilastirma_uzunlugu = min(artık.uzunluk, y.uzunluk)
    fark = np.max(
        np.abs(artık.degerler[:karsilastirma_uzunlugu] - yd[:karsilastirma_uzunlugu])
    )
    olcek = max(1.0, float(np.max(np.abs(yd))))
    if float(fark) / olcek > uyari_esigi:
        warnings.warn(
            "Dekonvolüsyon artığı yüksek; giriş gürültülü veya h[0] küçük olabilir.",
            RuntimeWarning,
            stacklevel=2,
        )
    return tahmin
