"""Sekmelerin paylaştığı küçük yardımcılar.

Bu modül yalnızca arayüz katmanında kullanılır. Sinyal hizalama ve sayı
biçimlendirme gibi tekrar eden işleri tek yerde toplar.
"""

from __future__ import annotations

import logging
import math
import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox

import numpy as np

from konvolusyon.hatalar import GirdiAyristirmaHatasi, KonvolusyonHatasi
from konvolusyon.sinyal import Sinyal

from .metinler import METINLER as M

_gunluk = logging.getLogger("konvolusyon.arayuz")

SinyalSaglayici = Callable[[], tuple[Sinyal, Sinyal]]
"""Ana konvolüsyon sekmesinden ``(x, h)`` çifti sağlayan geri çağırma."""


def hata_metni(hata: BaseException) -> str:
    """Bir istisnayı kullanıcıya gösterilecek Türkçe metne çevirir."""
    if isinstance(hata, KonvolusyonHatasi):
        return str(hata)
    if isinstance(hata, MemoryError):
        return M["hata_bellek"]
    return M["hata_beklenmeyen"].format(tur=type(hata).__name__, ayrinti=hata)


def hata_goster(ust: tk.Misc, hata: BaseException) -> None:
    """Hatayı günlüğe yazar ve uyarı penceresinde gösterir."""
    if isinstance(hata, KonvolusyonHatasi):
        _gunluk.warning("%s: %s", type(hata).__name__, hata)
    else:
        _gunluk.error("Beklenmeyen hata", exc_info=hata)
    messagebox.showerror(M["hata"], hata_metni(hata), parent=ust)


def ondalik_oku(metin: str, ad: str) -> float:
    """Metni sonlu ondalık sayıya çevirir (virgül de kabul edilir).

    Example:
        >>> ondalik_oku("0,5", "dt")
        0.5
    """
    try:
        deger = float(metin.strip().replace(",", "."))
    except ValueError as exc:
        raise GirdiAyristirmaHatasi(f"{ad} sayı olmalı; girilen: '{metin}'.") from exc
    if not math.isfinite(deger):
        raise GirdiAyristirmaHatasi(f"{ad} sonlu bir sayı olmalı; girilen: '{metin}'.")
    return deger


def tamsayi_oku(metin: str, ad: str) -> int:
    """Metni tamsayıya çevirir; ``2.7`` gibi değerleri sessizce kırpmaz.

    Example:
        >>> tamsayi_oku("-3", "Başlangıç")
        -3
    """
    try:
        return int(metin.strip())
    except ValueError:
        pass
    try:
        deger = ondalik_oku(metin, ad)
    except GirdiAyristirmaHatasi:
        deger = math.nan
    if not deger.is_integer():
        raise GirdiAyristirmaHatasi(f"{ad} tamsayı olmalı; girilen: '{metin}'.")
    return int(deger)


def ayni_sinyal(a: Sinyal | None, b: Sinyal | None) -> bool:
    """İki sinyal birebir aynı mı? (``None`` yalnızca ``None`` ile eşittir.)"""
    if a is None or b is None:
        return a is b
    return a.esit(b, tolerans=0.0)


def kisa_sayi(deger: float | complex | np.number) -> str:
    """Sayıyı tablo ve etiketler için kısa biçimde yazar.

    Karmaşık sayılar ``a+bj`` biçiminde, gerçek sayılar 4 anlamlı basamakla
    gösterilir. Bir milyardan küçük tamsayılar yuvarlanmadan yazılır.

    Example:
        >>> kisa_sayi(1.234567)
        '1.235'
        >>> kisa_sayi(1234567.0)
        '1234567'
        >>> kisa_sayi(1 + 2j)
        '1+2j'
    """
    if np.iscomplexobj(deger):
        karmasik = complex(deger)
        return f"{karmasik.real:.4g}{karmasik.imag:+.4g}j"
    # np.iscomplexobj bir tür daraltması sağlamadığından gerçek kısmı açıkça al.
    gercek = float(complex(deger).real)
    if gercek.is_integer() and abs(gercek) < 1e9:
        return str(int(gercek))
    return f"{gercek:.4g}"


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
