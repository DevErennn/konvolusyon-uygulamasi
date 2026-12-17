"""Ortak sabitler ve günlükleme yardımcıları.

Bu modül arayüzden bağımsızdır; yalnızca standart kütüphane ve NumPy kullanır.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

VARSAYILAN_TOLERANS = 1e-9
MAKS_SINYAL_UZUNLUGU = 100_000
MAKS_GIRIS_UZUNLUGU = 3_000_000
"""En uzun sinyalin (100.000 örnek) kayıpsız metnini de kapsayan karakter sınırı."""

_GUNLUK_ADI = "konvolusyon"
_gunluk = logging.getLogger(_GUNLUK_ADI)
if not _gunluk.handlers:  # pragma: no cover - içe aktarma yan etkisi
    _gunluk.addHandler(logging.NullHandler())


def sayi_metni(deger: complex | float) -> str:
    """Sayıyı, geri okunduğunda birebir aynı değeri verecek metne çevirir.

    ``:g`` biçimi yalnızca 6 anlamlı basamak tuttuğu için dosyaya yazma ve
    giriş kutusuna aktarma sırasında veri kaybettirir; burada en kısa kayıpsız
    gösterim (``repr``) kullanılır.

    Example:
        >>> sayi_metni(2.0), sayi_metni(1234567.5), sayi_metni(1 - 2j)
        ('2', '1234567.5', '1-2j')
    """
    if isinstance(deger, complex):
        sanal = sayi_metni(deger.imag)
        isaret = "" if sanal.startswith("-") else "+"
        return f"{sayi_metni(deger.real)}{isaret}{sanal}j"
    return repr(float(deger)).removesuffix(".0")


def gunluk_ayarla(
    dosya: str | Path | None = None,
    seviye: int = logging.INFO,
) -> logging.Logger:
    """Dönen (rotating) dosya günlüğünü yapılandırır.

    Yinelenen çağrılar önceki işleyicilerin yerine geçer; aynı kayıt birden
    çok kez yazılmaz.

    Args:
        dosya: Günlük dosyası yolu. ``None`` ise yalnızca konsol çıktısı.
        seviye: Günlük düzeyi (varsayılan ``logging.INFO``).

    Returns:
        Yapılandırılmış ``logging.Logger`` nesnesi.
    """
    gunluk = logging.getLogger(_GUNLUK_ADI)
    gunluk.setLevel(seviye)
    for eski in list(gunluk.handlers):
        eski.close()
        gunluk.removeHandler(eski)
    bicim = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if dosya is not None:
        yol = Path(dosya)
        yol.parent.mkdir(parents=True, exist_ok=True)
        dosya_isleci = RotatingFileHandler(
            yol,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        dosya_isleci.setFormatter(bicim)
        gunluk.addHandler(dosya_isleci)

    konsol = logging.StreamHandler()
    konsol.setFormatter(bicim)
    gunluk.addHandler(konsol)
    return gunluk
