"""Ayrık zamanlı sinyal veri modeli.

Bir ayrık zamanlı sinyal, ``n = baslangic, ..., bitis`` aralığında tanımlı
sonlu bir değer dizisidir. Sinyal dışındaki tüm indekslerde değer sıfır kabul
edilir (sonlu destek varsayımı).

Sınıf değişmezdir (immutable): oluşturulduktan sonra ``degerler`` dizisi
yalnızca okunabilir. Böylece aynı sinyal nesnesi farklı hesaplamalarda
güvenle paylaşılabilir.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, cast

import numpy as np

from .hatalar import GecersizSinyalHatasi

Sayi = float | complex

MAKS_BASLANGIC = 10**12
"""İzin verilen en büyük ``|baslangic|``; 64 bit indeks taşmasını önler."""
Tolerans = float


def _dogrula_ve_donustur(degerler: Any) -> np.ndarray:
    """Ham veriyi doğrulanmış, salt okunur 1B NumPy dizisine dönüştürür.

    Args:
        degerler: Liste, demet, skaler veya NumPy dizisi.

    Returns:
        ``float64`` veya ``complex128`` türünde, yazılamaz 1B dizi.

    Raises:
        GecersizSinyalHatasi: Boyut 1 değilse, dizi boşsa, sayısal olmayan
            tür içeriyorsa ya da NaN/sonsuz değer varsa.
    """
    try:
        dizi: np.ndarray = np.asarray(degerler)
    except Exception as exc:  # pragma: no cover - NumPy'nin kendi hatası
        raise GecersizSinyalHatasi("Sinyal değerleri diziye dönüştürülemedi.") from exc

    if dizi.ndim != 1:
        raise GecersizSinyalHatasi(
            f"Sinyal tek boyutlu olmalı; verilen dizinin boyutu {dizi.ndim}."
        )
    if dizi.size == 0:
        raise GecersizSinyalHatasi("Sinyal boş olamaz; en az bir değer gerekli.")
    if not np.issubdtype(dizi.dtype, np.number):
        raise GecersizSinyalHatasi(
            f"Sinyal sayısal olmalı; verilen tür: {dizi.dtype}."
        )

    if np.iscomplexobj(dizi):
        dizi = dizi.astype(np.complex128)
    else:
        dizi = dizi.astype(np.float64)

    if not np.all(np.isfinite(dizi)):
        raise GecersizSinyalHatasi("Sinyal NaN veya sonsuz değer içeriyor.")

    dizi = dizi.copy()
    dizi.setflags(write=False)
    return dizi


@dataclass(frozen=True, eq=False, init=False)
class Sinyal:
    """Sonlu destekli ayrık zamanlı sinyal.

    Args:
        degerler: Sinyal örnekleri (1B, sayısal, boş olmayan). Liste, demet,
            skaler veya NumPy dizisi olabilir; oluşturucu bunu salt okunur
            ``float64``/``complex128`` dizisine dönüştürür.
        baslangic: İlk örneğin zaman indeksi ``n``.
        ad: Grafiklerde ve raporlarda kullanılacak kısa ad.

    Example:
        >>> x = Sinyal([1, 2, 3], baslangic=-1, ad="x")
        >>> x.uzunluk
        3
        >>> x.indisler.tolist()
        [-1, 0, 1]
        >>> x[0]
        2.0
        >>> x[10]
        0.0
    """

    degerler: np.ndarray
    baslangic: int = 0
    ad: str = "sinyal"

    def __init__(self, degerler: Any, baslangic: int = 0, ad: str = "sinyal") -> None:
        object.__setattr__(self, "degerler", _dogrula_ve_donustur(degerler))

        if isinstance(baslangic, bool) or not isinstance(baslangic, (int, np.integer)):
            raise GecersizSinyalHatasi("Başlangıç indeksi tamsayı olmalı.")
        if abs(int(baslangic)) > MAKS_BASLANGIC:
            raise GecersizSinyalHatasi(
                f"Başlangıç indeksi çok büyük (|n| > {MAKS_BASLANGIC})."
            )
        object.__setattr__(self, "baslangic", int(baslangic))

        if not isinstance(ad, str):
            raise GecersizSinyalHatasi("Sinyal adı metin olmalı.")
        object.__setattr__(self, "ad", ad)

    # ------------------------------------------------------------------
    # Temel özellikler
    # ------------------------------------------------------------------
    @property
    def uzunluk(self) -> int:
        """Sinyaldeki örnek sayısı."""
        return int(self.degerler.size)

    @property
    def bitis(self) -> int:
        """Son örneğin zaman indeksi (dahil)."""
        return self.baslangic + self.uzunluk - 1

    @property
    def indisler(self) -> np.ndarray:
        """``baslangic`` ile ``bitis`` arasındaki tamsayı zaman indeksleri."""
        return np.arange(self.baslangic, self.bitis + 1, dtype=int)

    @property
    def enerji(self) -> float:
        """Sinyal enerjisi: ``sum |x[n]|^2``."""
        return float(np.sum(np.abs(self.degerler) ** 2))

    @property
    def toplam(self) -> Sayi:
        """Tüm örneklerin toplamı: ``sum x[n]``."""
        return self.degerler.sum().item()

    @property
    def maksimum(self) -> tuple[Sayi, int]:
        """Genliği en büyük örneğin ``(değer, zaman indeksi)`` çifti.

        Eşitlik durumunda ilk örnek döndürülür.
        """
        konum = int(np.argmax(np.abs(self.degerler)))
        return self.degerler[konum].item(), int(self.indisler[konum])

    # ------------------------------------------------------------------
    # Dizi benzeri erişim
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return self.uzunluk

    def __getitem__(self, n: int) -> Sayi:
        """``x[n]`` değerini döndürür; destek dışında 0.

        Args:
            n: Tamsayı zaman indeksi.

        Raises:
            TypeError: İndeks tamsayı değilse.
        """
        if isinstance(n, bool) or not isinstance(n, (int, np.integer)):
            raise TypeError("Sinyal indeksi tamsayı olmalı.")
        konum = int(n) - self.baslangic
        if konum < 0 or konum >= self.uzunluk:
            return 0.0
        return cast(Sayi, self.degerler[konum].item())

    # ------------------------------------------------------------------
    # İşlemler
    # ------------------------------------------------------------------
    def _hizala(self, diger: Sinyal) -> tuple[np.ndarray, np.ndarray, int]:
        """İki sinyali ortak zaman eksenine sıfır dolgusuyla hizalar."""
        if not isinstance(diger, Sinyal):
            raise GecersizSinyalHatasi("İşlem yalnızca başka bir Sinyal ile yapılabilir.")
        bas = min(self.baslangic, diger.baslangic)
        son = max(self.bitis, diger.bitis)
        tur = np.result_type(self.degerler.dtype, diger.degerler.dtype)
        sol = np.zeros(son - bas + 1, dtype=tur)
        sag = np.zeros(son - bas + 1, dtype=tur)
        sol[self.baslangic - bas : self.baslangic - bas + self.uzunluk] = self.degerler
        sag[diger.baslangic - bas : diger.baslangic - bas + diger.uzunluk] = diger.degerler
        return sol, sag, bas

    def topla(self, diger: Sinyal) -> Sinyal:
        """İki sinyali ortak zaman ekseninde toplar.

        Example:
            >>> Sinyal([1, 2], 0).topla(Sinyal([10], -1)).degerler.tolist()
            [10.0, 1.0, 2.0]
        """
        sol, sag, bas = self._hizala(diger)
        return Sinyal(sol + sag, bas, f"{self.ad}+{diger.ad}")

    def cikar(self, diger: Sinyal) -> Sinyal:
        """``self - diger`` sinyalini ortak zaman ekseninde hesaplar."""
        sol, sag, bas = self._hizala(diger)
        return Sinyal(sol - sag, bas, f"{self.ad}-{diger.ad}")

    def olcekle(self, katsayi: Sayi) -> Sinyal:
        """Sinyali bir skalerle çarpar."""
        if isinstance(katsayi, bool) or not isinstance(
            katsayi, (int, float, complex, np.number)
        ):
            raise GecersizSinyalHatasi("Ölçek katsayısı sayı olmalı.")
        return Sinyal(
            self.degerler * katsayi,
            self.baslangic,
            f"{katsayi}*{self.ad}",
        )

    def kaydir(self, k: int) -> Sinyal:
        """``x[n-k]`` sinyalini döndürür (pozitif ``k`` gecikmedir).

        Example:
            >>> x = Sinyal([1, 2, 3], 0)
            >>> x.kaydir(2).baslangic
            2
            >>> x.kaydir(-1).baslangic
            -1
        """
        if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
            raise GecersizSinyalHatasi("Kaydırma miktarı tamsayı olmalı.")
        return Sinyal(self.degerler, self.baslangic + int(k), f"{self.ad}[n-({k})]")

    def ters_cevir(self) -> Sinyal:
        """``x[-n]`` sinyalini döndürür."""
        return Sinyal(
            self.degerler[::-1],
            -self.bitis,
            f"{self.ad}[-n]",
        )

    def sifir_dolgu(self, baslangic: int, bitis: int) -> Sinyal:
        """Sinyali ``[baslangic, bitis]`` aralığına sıfırlarla genişletir.

        Yeni aralık mevcut desteği kapsamalıdır.
        """
        if isinstance(baslangic, bool) or not isinstance(baslangic, (int, np.integer)):
            raise GecersizSinyalHatasi("Yeni başlangıç indeksi tamsayı olmalı.")
        if isinstance(bitis, bool) or not isinstance(bitis, (int, np.integer)):
            raise GecersizSinyalHatasi("Yeni bitiş indeksi tamsayı olmalı.")
        baslangic, bitis = int(baslangic), int(bitis)
        if baslangic > self.baslangic or bitis < self.bitis:
            raise GecersizSinyalHatasi(
                "Yeni aralık mevcut sinyalin desteğini kapsamıyor."
            )
        dizi = np.zeros(bitis - baslangic + 1, dtype=self.degerler.dtype)
        konum = self.baslangic - baslangic
        dizi[konum : konum + self.uzunluk] = self.degerler
        return Sinyal(dizi, baslangic, self.ad)

    def kirp(self, tolerans: Tolerans = 1e-12) -> Sinyal:
        """Baştaki ve sondaki (mutlak değeri ``tolerans`` altındaki) sıfırları atar.

        Tamamı sıfır olan sinyalde tek bir sıfır örneği korunur.
        """
        if tolerans < 0:
            raise GecersizSinyalHatasi("Kırpma toleransı negatif olamaz.")
        mask = np.abs(self.degerler) > tolerans
        if not np.any(mask):
            return Sinyal(np.array([0.0], dtype=float), self.baslangic, self.ad)
        ilk, son = np.flatnonzero(mask)[[0, -1]]
        return Sinyal(
            self.degerler[ilk : son + 1],
            self.baslangic + int(ilk),
            self.ad,
        )

    def esit(self, diger: Sinyal, tolerans: Tolerans = 1e-9) -> bool:
        """İki sinyal aynı destek ve (tolerans içinde) aynı değerlere sahip mi?"""
        if not isinstance(diger, Sinyal):
            return False
        if self.baslangic != diger.baslangic or self.uzunluk != diger.uzunluk:
            return False
        return bool(
            np.allclose(self.degerler, diger.degerler, rtol=0.0, atol=tolerans)
        )

    def __repr__(self) -> str:
        return (
            f"Sinyal(ad={self.ad!r}, baslangic={self.baslangic}, "
            f"uzunluk={self.uzunluk})"
        )
