"""Rapor için algoritma akış diyagramları.

Diyagramlar Matplotlib ile çizilir; her kutu gerçek bir algoritma adımını
temsil eder. Çıktılar ``ornek_ciktilar/rapor`` altına yazılır.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "ornek_ciktilar" / "rapor"


def _kutu(eksen, x: float, y: float, metin: str, genislik: float = 3.2, yukseklik: float = 0.62) -> None:
    kutu = FancyBboxPatch(
        (x - genislik / 2, y - yukseklik / 2),
        genislik,
        yukseklik,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        linewidth=1.1,
        edgecolor="#333333",
        facecolor="#EAF2F8",
    )
    eksen.add_patch(kutu)
    eksen.text(x, y, metin, ha="center", va="center", fontsize=8.4, color="#111111")


def _ok(eksen, x1: float, y1: float, x2: float, y2: float) -> None:
    eksen.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=1.0,
            color="#444444",
        )
    )


def _dikey_akis(ad: str, baslik: str, adimlar: list[str], karar: int | None = None) -> Path:
    yukseklik = 0.95 * len(adimlar) + 0.8
    fig, eksen = plt.subplots(figsize=(6.4, min(yukseklik, 10.0)), constrained_layout=True)
    eksen.set_xlim(0, 10)
    eksen.set_ylim(0, yukseklik)
    eksen.axis("off")
    eksen.set_title(baslik, fontsize=10.5)
    y = yukseklik - 0.6
    onceki: tuple[float, float] | None = None
    for i, metin in enumerate(adimlar):
        _kutu(eksen, 5.0, y, metin, genislik=7.4, yukseklik=0.58)
        if onceki is not None:
            _ok(eksen, onceki[0], onceki[1] - 0.29, 5.0, y + 0.29)
        if karar is not None and i == karar:
            eksen.text(8.9, y, "koşul", fontsize=7.2, color="#666666", ha="left", va="center")
        onceki = (5.0, y)
        y -= 0.95
    CIKTI.mkdir(parents=True, exist_ok=True)
    yol = CIKTI / ad
    fig.savefig(yol, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return yol


def uret() -> dict[str, Path]:
    """Dört algoritma akış diyagramını üretir."""
    return {
        "dogrudan": _dikey_akis(
            "sekil_akis_dogrudan.png",
            "Doğrudan toplam algoritması",
            [
                "Girdi: x (N), h (M), başlangıçlar ax, ah",
                "y ← N+M−1 uzunluğunda sıfır dizisi",
                "Her n = 0 … N+M−2 için (dizi indeksi)",
                "  k = max(0, n−M+1) … min(n, N−1) için",
                "    y[n] ← y[n] + x[k]·h[n−k]",
                "Sinyal(y, ax+ah) döndür",
            ],
            karar=2,
        ),
        "toeplitz": _dikey_akis(
            "sekil_akis_toeplitz.png",
            "Toeplitz matris yöntemi",
            [
                "Girdi: x (N), h (M)",
                "T ← (N+M−1)×N boyutunda sıfır matrisi",
                "Her sütun j için h'yi j satır kaydırarak yaz",
                "y ← T · x  (matris-vektör çarpımı)",
                "Sinyal(y, ax+ah) döndür",
            ],
        ),
        "fft": _dikey_akis(
            "sekil_akis_fft.png",
            "FFT tabanlı konvolüsyon",
            [
                "Girdi: x (N), h (M)",
                "L ← N+M−1  (dairesel örtüşmeyi önleyen en küçük uzunluk)",
                "X ← rfft(x, L),  H ← rfft(h, L)",
                "Y ← X · H  (noktasal çarpım)",
                "y ← irfft(Y, L)[0:N+M−1]",
                "Sinyal(y, ax+ah) döndür",
            ],
        ),
        "bloklu": _dikey_akis(
            "sekil_akis_bloklu.png",
            "Bindirme-toplama (overlap-add)",
            [
                "Girdi: uzun x, kısa h, blok boyutu B",
                "Her blok x_b için y_b = x_b * h",
                "y_b'yi B örnek kaydırarak çıkışa ekle",
                "Son M−1 örnek bir sonraki bloğa taşar",
                "Tüm bloklar bitince y döndür",
            ],
        ),
    }


def main() -> int:
    """Betik giriş noktası."""
    for ad, yol in uret().items():
        print(f"{ad}: {yol.relative_to(KOK)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
