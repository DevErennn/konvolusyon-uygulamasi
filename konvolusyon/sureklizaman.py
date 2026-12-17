"""Sürekli zaman konvolüsyonunun örnekleme ile yaklaşıklanması.

Sürekli zaman konvolüsyonu

``y(t) = ∫ x(τ) h(t-τ) dτ``

örneklenmiş sinyallerle ``y[k] ≈ Δ · Σ_i x[i] h[k-i]`` biçiminde yaklaşıklanır.
``Δ`` küçüldükçe yaklaşım analitik sonuca yakınsar. Modül Tkinter/Matplotlib
bağımlılığı taşımaz.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from .cekirdek import konvolusyon_vektor
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal

OrnekFonksiyonu = Callable[[np.ndarray], np.ndarray]


def _dogrula(t0: float, t1: float, dt: float) -> tuple[float, float, float]:
    for ad, deger in (("t0", t0), ("t1", t1), ("dt", dt)):
        if not np.isfinite(deger):
            raise GecersizSinyalHatasi(f"'{ad}' sonlu olmalı.")
    if t1 <= t0:
        raise GecersizSinyalHatasi("Bitiş zamanı başlangıçtan büyük olmalı.")
    if dt <= 0:
        raise GecersizSinyalHatasi("Örnekleme adımı pozitif olmalı.")
    return float(t0), float(t1), float(dt)


def ornekle(f: OrnekFonksiyonu, t0: float, t1: float, dt: float) -> tuple[np.ndarray, np.ndarray]:
    """Bir fonksiyonu ``[t0, t1]`` aralığında ``dt`` adımla örnekler.

    Returns:
        ``(t, f(t))`` çifti. ``t`` uç noktaları dahil eder.

    Example:
        >>> t, v = ornekle(lambda t: 2.0 * t, 0.0, 1.0, 0.5)
        >>> t.tolist(), v.tolist()
        ([0.0, 0.5, 1.0], [0.0, 1.0, 2.0])
    """
    t0, t1, dt = _dogrula(t0, t1, dt)
    t = np.arange(t0, t1 + dt * 0.5, dt)
    if t.size == 0 or t[-1] < t1 - dt * 1e-9:
        t = np.append(t, t1)
    degerler = np.asarray(f(t), dtype=float)
    if degerler.shape != t.shape:
        raise GecersizSinyalHatasi(
            "Fonksiyon, zaman dizisiyle aynı boyutta değer döndürmeli."
        )
    if not np.all(np.isfinite(degerler)):
        raise GecersizSinyalHatasi("Örneklenen değerler NaN/sonsuz içeremez.")
    return t, degerler


def surekli_konvolusyon(
    x: np.ndarray,
    h: np.ndarray,
    dt: float,
    t0: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Örneklenmiş iki sinyalin sürekli zaman konvolüsyonunu yaklaşıklar.

    Args:
        x: ``x(t)`` örnekleri.
        h: ``h(t)`` örnekleri.
        dt: Örnekleme adımı.
        t0: Örneklerin başladığı zaman (saniye).

    Returns:
        ``(t, y)`` çifti; ``t`` konvolüsyon çıktısının zaman eksenidir ve
        ``2*t0``'dan başlar. ``y`` değerleri ``dt`` ile ölçeklenmiştir.

    Raises:
        GecersizSinyalHatasi: Diziler boş, tek boyutlu değil veya ``dt``
            pozitif değilse.

    Example:
        >>> x = np.ones(3)
        >>> t, y = surekli_konvolusyon(x, x, dt=0.5)
        >>> y.tolist()
        [0.5, 1.0, 1.5, 1.0, 0.5]
    """
    if dt <= 0 or not np.isfinite(dt):
        raise GecersizSinyalHatasi("Örnekleme adımı pozitif ve sonlu olmalı.")
    xd = np.asarray(x, dtype=float)
    hd = np.asarray(h, dtype=float)
    for ad, dizi in (("x", xd), ("h", hd)):
        if dizi.ndim != 1 or dizi.size == 0:
            raise GecersizSinyalHatasi(f"'{ad}' boş olmayan 1B dizi olmalı.")
        if not np.all(np.isfinite(dizi)):
            raise GecersizSinyalHatasi(f"'{ad}' NaN/sonsuz içeremez.")

    y = konvolusyon_vektor(Sinyal(xd, 0), Sinyal(hd, 0)).degerler * dt
    t = float(t0) * 2.0 + np.arange(y.size) * dt
    return t, np.asarray(y, dtype=float)


def analitik_yakinlasma(
    x: OrnekFonksiyonu,
    h: OrnekFonksiyonu,
    t0: float,
    t1: float,
    dt: float,
    analitik: OrnekFonksiyonu,
) -> dict[str, float]:
    """Sayısal yaklaşımı analitik çözümle karşılaştırır.

    Args:
        x: ``x(t)`` fonksiyonu.
        h: ``h(t)`` fonksiyonu.
        t0, t1, dt: Örnekleme aralığı ve adımı.
        analitik: Aynı zaman ekseninde beklenen ``y(t)`` fonksiyonu.

    Returns:
        ``maksimum_hata`` ve ``ortalama_hata`` anahtarlarını içeren sözlük.
    """
    adim = (t1 - t0) / dt if dt > 0 else 0.0
    if abs(adim - round(adim)) > 1e-6:
        raise GecersizSinyalHatasi(
            "Aralık, örnekleme adımının tam katı olmalı; aksi halde son adım eşit olmaz."
        )
    _, xd = ornekle(x, t0, t1, dt)
    _, hd = ornekle(h, t0, t1, dt)
    tc, y = surekli_konvolusyon(xd, hd, dt, t0=t0)
    beklenen = np.asarray(analitik(tc), dtype=float)
    if beklenen.shape != y.shape:
        raise GecersizSinyalHatasi("Analitik çözüm, çıktıyla aynı boyutta olmalı.")
    fark = np.abs(y - beklenen)
    return {
        "maksimum_hata": float(np.max(fark)),
        "ortalama_hata": float(np.mean(fark)),
    }
