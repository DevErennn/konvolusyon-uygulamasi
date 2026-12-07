"""Sekmelerin paylaştığı küçük yardımcılar.

Bu modül yalnızca arayüz katmanında kullanılır. Sinyal hizalama ve sayı
biçimlendirme gibi tekrar eden işleri tek yerde toplar.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from konvolusyon.sinyal import Sinyal

SinyalSaglayici = Callable[[], tuple[Sinyal, Sinyal]]
"""Ana konvolüsyon sekmesinden ``(x, h)`` çifti sağlayan geri çağırma."""


def kisa_sayi(deger: float | complex | np.number) -> str:
    """Sayıyı tablo ve etiketler için kısa biçimde yazar.

    Karmaşık sayılar ``a+bj`` biçiminde, gerçek sayılar 4 anlamlı basamakla
    gösterilir.

    Example:
        >>> kisa_sayi(1.234567)
        '1.235'
        >>> kisa_sayi(1 + 2j)
        '1+2j'
    """
    if np.iscomplexobj(deger):
        karmasik = complex(deger)
        return f"{karmasik.real:.4g}{karmasik.imag:+.4g}j"
    # np.iscomplexobj bir tür daraltması sağlamadığından gerçek kısmı açıkça al.
    return f"{float(complex(deger).real):.4g}"


def hizala_cift(
    a: Sinyal, b: Sinyal
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """İki sinyali ortak zaman eksenine sıfır dolgusuyla hizalar.

    Args:
        a: Birinci sinyal.
        b: İkinci sinyal.

    Returns:
        ``(indisler, a_degerleri, b_degerleri)`` üçlüsü. Tüm diziler aynı
        uzunluktadır ve ``indisler`` birleşik desteği kapsar.

    Example:
        >>> i, av, bv = hizala_cift(Sinyal([1.0], 0), Sinyal([2.0], -1))
        >>> i.tolist(), av.tolist(), bv.tolist()
        ([-1, 0], [0.0, 1.0], [2.0, 0.0])
    """
    bas = min(a.baslangic, b.baslangic)
    son = max(a.bitis, b.bitis)
    indisler = np.arange(bas, son + 1, dtype=int)
    tur = np.result_type(a.degerler.dtype, b.degerler.dtype)
    a_degerleri = np.zeros(indisler.size, dtype=tur)
    b_degerleri = np.zeros(indisler.size, dtype=tur)
    a_konum = a.baslangic - bas
    b_konum = b.baslangic - bas
    a_degerleri[a_konum : a_konum + a.uzunluk] = a.degerler
    b_degerleri[b_konum : b_konum + b.uzunluk] = b.degerler
    return indisler, a_degerleri, b_degerleri
