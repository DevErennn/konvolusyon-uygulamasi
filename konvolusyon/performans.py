"""Konvolüsyon yöntemlerinin performans ölçümü.

Ölçümler duvarsaati (wall-clock) süresini milisaniye cinsinden raporlar.
Sonuçlar donanıma ve yazılım sürümlerine bağlıdır; karşılaştırma yaparken
:func:`ortam_bilgisi` ile birlikte sunulmalıdır.

Modül Tkinter/Matplotlib'e bağımlı değildir.
"""

from __future__ import annotations

import platform
import time
from collections.abc import Iterable, Sequence
from typing import Any

import numpy as np

from .cekirdek import YONTEMLER, konvolusyon
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal


def ortam_bilgisi() -> dict[str, str]:
    """Ölçüm ortamının tanıtıcı bilgilerini döndürür.

    Returns:
        ``platform``, ``python``, ``numpy``, ``islemci`` ve ``makine``
        anahtarlarını içeren sözlük.
    """
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "islemci": platform.processor() or platform.machine(),
        "makine": platform.machine(),
    }


def _dogrula(n: int, m: int, tekrar: int) -> tuple[int, int, int]:
    for ad, deger in (("n", n), ("m", m), ("tekrar", tekrar)):
        if isinstance(deger, bool) or not isinstance(deger, (int, np.integer)):
            raise GecersizSinyalHatasi(f"'{ad}' tamsayı olmalı.")
        if int(deger) < 1:
            raise GecersizSinyalHatasi(f"'{ad}' en az 1 olmalı.")
    return int(n), int(m), int(tekrar)


def _sureleri_olc(x: Sinyal, h: Sinyal, yontem: str, tekrar: int) -> dict[str, Any]:
    sureler: list[float] = []
    islem = 0
    for _ in range(tekrar):
        basla = time.perf_counter()
        y, olcum = konvolusyon(x, h, yontem, olc=True)
        sureler.append((time.perf_counter() - basla) * 1000.0)
        islem = olcum.islem_sayisi
        if y.uzunluk != x.uzunluk + h.uzunluk - 1:  # pragma: no cover - savunma
            raise GecersizSinyalHatasi("Ölçüm sırasında beklenmeyen sonuç uzunluğu.")
    dizi = np.asarray(sureler, dtype=float)
    return {
        "yontem": yontem,
        "n": x.uzunluk,
        "m": h.uzunluk,
        "tekrar": tekrar,
        "medyan_ms": float(np.median(dizi)),
        "std_ms": float(np.std(dizi, ddof=1)) if tekrar > 1 else 0.0,
        "min_ms": float(np.min(dizi)),
        "max_ms": float(np.max(dizi)),
        "islem_sayisi": int(islem),
        "sureler_ms": [float(s) for s in sureler],
    }


def olc(
    yontem: str,
    n: int,
    m: int,
    tekrar: int = 5,
    tohum: int = 0,
) -> dict[str, Any]:
    """Tek bir yöntemi rastgele bir sinyal çifti üzerinde ölçer.

    Args:
        yontem: ``dogrudan``, ``vektor``, ``toeplitz``, ``dairesel`` veya ``fft``.
        n: İlk sinyalin uzunluğu.
        m: İkinci sinyalin uzunluğu.
        tekrar: Ölçüm tekrarı (en az 1).
        tohum: Rastgele sinyal tohumu.

    Returns:
        Medyan, standart sapma, min/max süre ve işlem sayısı içeren sözlük.

    Raises:
        GecersizSinyalHatasi: Uzunluk veya tekrar geçersizse.
        YontemHatasi: Yöntem adı bilinmiyorsa.

    Example:
        >>> sonuc = olc("vektor", 8, 5, tekrar=2)
        >>> sonuc["yontem"]
        'vektor'
        >>> sonuc["min_ms"] <= sonuc["medyan_ms"] <= sonuc["max_ms"]
        True
    """
    n, m, tekrar = _dogrula(n, m, tekrar)
    rng = np.random.default_rng(tohum)
    x = Sinyal(rng.normal(size=n), 0, "x")
    h = Sinyal(rng.normal(size=m), 0, "h")
    return _sureleri_olc(x, h, yontem, tekrar)


def karsilastir(
    n: int,
    m: int,
    tekrar: int = 5,
    yontemler: Sequence[str] = YONTEMLER,
    tohum: int = 0,
) -> list[dict[str, Any]]:
    """Aynı sinyal çifti üzerinde birden çok yöntemi ölçer.

    Adil karşılaştırma için tüm yöntemler aynı ``x`` ve ``h`` sinyallerini
    kullanır.

    Example:
        >>> satirlar = karsilastir(6, 4, tekrar=1, yontemler=("vektor", "fft"))
        >>> [s["yontem"] for s in satirlar]
        ['vektor', 'fft']
    """
    n, m, tekrar = _dogrula(n, m, tekrar)
    rng = np.random.default_rng(tohum)
    x = Sinyal(rng.normal(size=n), 0, "x")
    h = Sinyal(rng.normal(size=m), 0, "h")
    return [_sureleri_olc(x, h, yontem, tekrar) for yontem in yontemler]


def tarama(
    uzunluklar: Iterable[int],
    tekrar: int = 3,
    yontemler: Sequence[str] = YONTEMLER,
    tohum: int = 0,
) -> list[dict[str, Any]]:
    """Uzunluk taraması yaparak her ``(uzunluk, yöntem)`` için ölçüm üretir.

    Args:
        uzunluklar: Denenecek uzunluklar (``n = m = uzunluk``).
        tekrar: Her ölçümün tekrarı.
        yontemler: Ölçülecek yöntemler.
        tohum: Rastgele sinyal tohumu.

    Returns:
        Her satırda ``n``, ``m`` ve yöntem ölçümü bulunan düz liste.

    Example:
        >>> satirlar = tarama([4, 8], tekrar=1, yontemler=("vektor",))
        >>> len(satirlar)
        2
    """
    if isinstance(tekrar, bool) or not isinstance(tekrar, (int, np.integer)):
        raise GecersizSinyalHatasi("'tekrar' tamsayı olmalı.")
    if int(tekrar) < 1:
        raise GecersizSinyalHatasi("'tekrar' en az 1 olmalı.")

    satirlar: list[dict[str, Any]] = []
    for uzunluk in uzunluklar:
        if isinstance(uzunluk, bool) or not isinstance(uzunluk, (int, np.integer)):
            raise GecersizSinyalHatasi("Tarama uzunlukları tamsayı olmalı.")
        if int(uzunluk) < 1:
            raise GecersizSinyalHatasi("Tarama uzunlukları en az 1 olmalı.")
        for olcum in karsilastir(
            int(uzunluk), int(uzunluk), int(tekrar), yontemler, tohum
        ):
            satirlar.append(olcum)
    return satirlar

