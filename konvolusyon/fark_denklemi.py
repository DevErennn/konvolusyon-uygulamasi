"""Fark denklemi çözücü ve dürtü yanıtı üretimi.

Doğrusal, sabit katsayılı bir fark denklemi

``a[0] y[n] + a[1] y[n-1] + ... = b[0] x[n] + b[1] x[n-1] + ...``

biçiminde verilir. Çözüm, sıfır başlangıç koşullarıyla (sistem durgunken)
yinelemeli olarak hesaplanır. Modül Tkinter/Matplotlib'den bağımsızdır.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal
from .yardimci import MAKS_SINYAL_UZUNLUGU

Katsayi = Sequence[float | complex] | np.ndarray


def _katsayi_dizisi(katsayilar: Katsayi, ad: str) -> np.ndarray:
    """Katsayıları doğrulanmış, en az bir elemanlı sayısal diziye çevirir."""
    try:
        dizi = np.asarray(katsayilar)
    except Exception as exc:  # pragma: no cover - NumPy'nin kendi hatası
        raise GecersizSinyalHatasi(f"'{ad}' katsayıları diziye çevrilemedi.") from exc
    if dizi.ndim != 1 or dizi.size == 0:
        raise GecersizSinyalHatasi(f"'{ad}' katsayıları boş olmayan 1B dizi olmalı.")
    if not np.issubdtype(dizi.dtype, np.number):
        raise GecersizSinyalHatasi(f"'{ad}' katsayıları sayısal olmalı.")
    dizi = dizi.astype(np.complex128 if np.iscomplexobj(dizi) else np.float64)
    if not np.all(np.isfinite(dizi)):
        raise GecersizSinyalHatasi(f"'{ad}' katsayıları NaN/sonsuz içeremez.")
    return dizi


def fark_denklemi_coz(
    b: Katsayi,
    a: Katsayi,
    x: Sinyal | Sequence[float | complex] | np.ndarray,
    baslangic: int = 0,
) -> Sinyal:
    """Fark denklemini sıfır başlangıç koşuluyla yinelemeli çözer.

    Args:
        b: Giriş tarafı katsayıları ``[b0, b1, ...]``.
        a: Çıkış tarafı katsayıları ``[a0, a1, ...]``; ``a0 != 0``.
        x: Giriş sinyali (``Sinyal``) veya sayı dizisi.
        baslangic: ``x`` dizi olarak verildiğinde kullanılacak zaman indeksi.

    Returns:
        ``x`` ile aynı zaman desteğinde ``y`` sinyali.

    Raises:
        GecersizSinyalHatasi: Katsayılar geçersizse, ``a0`` sıfırsa veya
            giriş boşsa.

    Example:
        >>> y = fark_denklemi_coz([1.0], [1.0, -0.5], [1.0, 0.0, 0.0])
        >>> y.degerler.tolist()
        [1.0, 0.5, 0.25]
    """
    bb = _katsayi_dizisi(b, "b")
    aa = _katsayi_dizisi(a, "a")
    if aa[0] == 0:
        raise GecersizSinyalHatasi("a[0] sıfır olamaz; fark denklemi çözülemez.")

    if isinstance(x, Sinyal):
        girdi = x.degerler
        bas = x.baslangic
        ad = f"{x.ad}→y"
    else:
        try:
            girdi = np.asarray(x)
        except Exception as exc:  # pragma: no cover
            raise GecersizSinyalHatasi("Giriş sinyali diziye çevrilemedi.") from exc
        if girdi.ndim != 1 or girdi.size == 0:
            raise GecersizSinyalHatasi("Giriş sinyali boş olmayan 1B dizi olmalı.")
        if not np.issubdtype(girdi.dtype, np.number):
            raise GecersizSinyalHatasi("Giriş sinyali sayısal olmalı.")
        if not np.all(np.isfinite(girdi)):
            raise GecersizSinyalHatasi("Giriş sinyali NaN/sonsuz içeremez.")
        bas = int(baslangic)
        ad = "y"

    tur = np.result_type(bb.dtype, aa.dtype, girdi.dtype)
    xd = girdi.astype(tur)
    y = np.zeros(xd.size, dtype=tur)

    for n in range(xd.size):
        toplam = tur.type(0)
        for k in range(min(bb.size, n + 1)):
            toplam += bb[k] * xd[n - k]
        for k in range(1, min(aa.size, n + 1)):
            toplam -= aa[k] * y[n - k]
        y[n] = toplam / aa[0]

    return Sinyal(y, bas, ad)


def durtu_yaniti(
    b: Katsayi,
    a: Katsayi,
    uzunluk: int = 30,
    baslangic: int = 0,
) -> Sinyal:
    """Fark denkleminin birim dürtü yanıtını ``h[n]`` üretir.

    Args:
        b: Giriş tarafı katsayıları.
        a: Çıkış tarafı katsayıları.
        uzunluk: Üretilecek örnek sayısı (en az 1).
        baslangic: Dürtünün zaman indeksi.

    Returns:
        ``h[n]`` sinyali.

    Example:
        >>> h = durtu_yaniti([1.0], [1.0, -0.5], uzunluk=4)
        >>> h.degerler.tolist()
        [1.0, 0.5, 0.25, 0.125]
    """
    if isinstance(uzunluk, bool) or not isinstance(uzunluk, (int, np.integer)):
        raise GecersizSinyalHatasi("Dürtü yanıtı uzunluğu tamsayı olmalı.")
    if int(uzunluk) < 1:
        raise GecersizSinyalHatasi("Dürtü yanıtı uzunluğu en az 1 olmalı.")
    if int(uzunluk) > MAKS_SINYAL_UZUNLUGU:
        raise GecersizSinyalHatasi(
            f"Dürtü yanıtı uzunluğu en fazla {MAKS_SINYAL_UZUNLUGU} olabilir."
        )
    durtu = np.zeros(int(uzunluk))
    durtu[0] = 1.0
    return fark_denklemi_coz(b, a, durtu, baslangic=baslangic)
