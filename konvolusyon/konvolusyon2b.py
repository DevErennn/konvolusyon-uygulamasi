"""İki boyutlu (görüntü) konvolüsyon ve ayrılabilir çekirdekler.

Modül, küçük gri tonlamalı diziler üzerinde doğrudan 2B konvolüsyonu ve
ayrılabilir çekirdeklerde iki ardışık 1B konvolüsyonla eşdeğerliği gösterir.
Pillow zorunlu değildir; NumPy dizileriyle çalışır. Tkinter/Matplotlib
bağımlılığı yoktur.
"""

from __future__ import annotations

import numpy as np

from .cekirdek import konvolusyon_vektor
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal

BULANIKLASTIRMA = np.array(
    [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]], dtype=float
) / 9.0
"""3x3 ortalama (bulanıklaştırma) çekirdeği."""

KESKINLESTIRME = np.array(
    [[0.0, -1.0, 0.0], [-1.0, 5.0, -1.0], [0.0, -1.0, 0.0]], dtype=float
)
"""3x3 keskinleştirme çekirdeği."""

SOBEL_DIKEY = np.array([[-1.0, 0.0, 1.0], [-2.0, 0.0, 2.0], [-1.0, 0.0, 1.0]])
"""Dikey kenarları vurgulayan Sobel çekirdeği."""

SOBEL_YATAY = np.array([[-1.0, -2.0, -1.0], [0.0, 0.0, 0.0], [1.0, 2.0, 1.0]])
"""Yatay kenarları vurgulayan Sobel çekirdeği."""


def _dizi_dogrula(dizi: np.ndarray, ad: str) -> np.ndarray:
    try:
        d = np.asarray(dizi, dtype=float)
    except Exception as exc:  # pragma: no cover
        raise GecersizSinyalHatasi(f"'{ad}' sayısal diziye çevrilemedi.") from exc
    if d.ndim != 2 or d.size == 0:
        raise GecersizSinyalHatasi(f"'{ad}' boş olmayan 2B dizi olmalı.")
    if not np.all(np.isfinite(d)):
        raise GecersizSinyalHatasi(f"'{ad}' NaN/sonsuz içeremez.")
    return d


def konvolusyon2b(girdi: np.ndarray, cekirdek: np.ndarray) -> np.ndarray:
    """İki boyutlu tam (full) konvolüsyonu doğrudan hesaplar.

    ``y[i, j] = Σ_{p,q} x[i-p, j-q] cekirdek[p, q]``

    Args:
        girdi: 2B görüntü/veri.
        cekirdek: 2B konvolüsyon çekirdeği.

    Returns:
        ``(H + Kh - 1, W + Kw - 1)`` boyutunda sonuç dizisi.

    Example:
        >>> konvolusyon2b(np.array([[1.0, 2.0], [3.0, 4.0]]), np.ones((2, 2))).tolist()
        [[1.0, 3.0, 2.0], [4.0, 10.0, 6.0], [3.0, 7.0, 4.0]]
    """
    g = _dizi_dogrula(girdi, "girdi")
    c = _dizi_dogrula(cekirdek, "çekirdek")
    h, w = g.shape
    kh, kw = c.shape
    y = np.zeros((h + kh - 1, w + kw - 1), dtype=float)
    for i in range(h):
        for j in range(w):
            deger = g[i, j]
            if deger == 0.0:
                continue
            y[i : i + kh, j : j + kw] += deger * c
    return y


def ayrilabilir_mi(cekirdek: np.ndarray, tolerans: float = 1e-9) -> bool:
    """Çekirdeğin tek bir dış çarpıma ayrışıp ayrışmadığını sınar.

    Example:
        >>> ayrilabilir_mi(np.array([[1.0, 2.0], [2.0, 4.0]]))
        True
        >>> ayrilabilir_mi(np.array([[1.0, 0.0], [0.0, 1.0]]))
        False
    """
    c = _dizi_dogrula(cekirdek, "çekirdek")
    if c.shape[0] == 1 or c.shape[1] == 1:
        return True
    tekil = np.linalg.svd(c, compute_uv=False)
    return bool(tekil[1] <= tolerans * max(1.0, tekil[0]))


def ayir(cekirdek: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Ayrılabilir çekirdeği dikey ve yatay 1B çekirdeklere ayırır.

    Raises:
        GecersizSinyalHatasi: Çekirdek ayrılabilir değilse.
    """
    c = _dizi_dogrula(cekirdek, "çekirdek")
    if not ayrilabilir_mi(c):
        raise GecersizSinyalHatasi("Çekirdek ayrılabilir değil.")
    u, s, vh = np.linalg.svd(c)
    dikey = u[:, 0] * np.sqrt(s[0])
    yatay = vh[0, :] * np.sqrt(s[0])
    return dikey, yatay


def ayrilabilir_konvolusyon2b(
    girdi: np.ndarray, dikey: np.ndarray, yatay: np.ndarray
) -> np.ndarray:
    """Ayrılabilir çekirdeği iki ardışık 1B konvolüsyonla uygular.

    Example:
        >>> g = np.array([[1.0, 2.0], [3.0, 4.0]])
        >>> ayrilabilir_konvolusyon2b(g, np.array([1.0, 1.0]), np.array([1.0, 1.0])).tolist()
        [[1.0, 3.0, 2.0], [4.0, 10.0, 6.0], [3.0, 7.0, 4.0]]
    """
    g = _dizi_dogrula(girdi, "girdi")
    dv = _dizi_dogrula(dikey.reshape(1, -1), "dikey").ravel()
    yt = _dizi_dogrula(yatay.reshape(1, -1), "yatay").ravel()
    # Satırlar boyunca yatay çekirdek, sonra sütunlar boyunca dikey çekirdek.
    satir = np.vstack(
        [konvolusyon_vektor(Sinyal(sira, 0), Sinyal(yt, 0)).degerler for sira in g]
    )
    sonuc = np.column_stack(
        [
            konvolusyon_vektor(Sinyal(satir[:, j], 0), Sinyal(dv, 0)).degerler
            for j in range(satir.shape[1])
        ]
    )
    return sonuc
