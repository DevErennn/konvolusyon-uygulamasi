"""Hazır ayrık zamanlı sinyal üreteçleri.

Tüm üreteçler :class:`~konvolusyon.sinyal.Sinyal` döndürür ve ``baslangic``
ile ``uzunluk`` parametreleriyle zaman desteği ayarlanabilir.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from .hatalar import GecersizSinyalHatasi
from .ifade import ifade_degerlendir
from .sinyal import MAKS_BASLANGIC, Sinyal
from .yardimci import MAKS_SINYAL_UZUNLUGU

_FAZ_TOLERANSI = 1e-9
"""Periyodik sinyallerde kayan nokta yuvarlamasını yutan çevrim toleransı."""


def _sonlu(**degerler: float) -> None:
    """Üreteç parametrelerinin sonlu olduğunu denetler."""
    for ad, deger in degerler.items():
        if not np.isfinite(deger):
            raise GecersizSinyalHatasi(f"'{ad}' parametresi sonlu bir sayı olmalı.")


def _cevrim_kesri(cevrim: np.ndarray) -> np.ndarray:
    """Çevrim sayısının ``[0, 1)`` aralığındaki kesrini döndürür.

    ``0.1 * 10`` gibi çarpımlar tamsayının çok az altına düşebilir; tolerans,
    bu örneklerin yanlışlıkla önceki periyodun sonuna sayılmasını önler.
    """
    return np.asarray(np.maximum(cevrim - np.floor(cevrim + _FAZ_TOLERANSI), 0.0))


def _uretec(tohum: int | None) -> np.random.Generator:
    if tohum is not None and int(tohum) < 0:
        raise GecersizSinyalHatasi("Rastgele tohum negatif olamaz.")
    return np.random.default_rng(tohum)


def _zaman(baslangic: int, uzunluk: int) -> np.ndarray:
    if isinstance(baslangic, bool) or not isinstance(baslangic, (int, np.integer)):
        raise GecersizSinyalHatasi("Başlangıç indeksi tamsayı olmalı.")
    if isinstance(uzunluk, bool) or not isinstance(uzunluk, (int, np.integer)):
        raise GecersizSinyalHatasi("Uzunluk tamsayı olmalı.")
    if int(uzunluk) < 1:
        raise GecersizSinyalHatasi("Uzunluk en az 1 olmalı.")
    if int(uzunluk) > MAKS_SINYAL_UZUNLUGU:
        raise GecersizSinyalHatasi(
            f"Uzunluk en fazla {MAKS_SINYAL_UZUNLUGU} olabilir."
        )
    if abs(int(baslangic)) > MAKS_BASLANGIC:
        raise GecersizSinyalHatasi(
            f"Başlangıç indeksi çok büyük (|n| > {MAKS_BASLANGIC})."
        )
    return np.arange(int(baslangic), int(baslangic) + int(uzunluk), dtype=int)


def birim_darbe(
    k: int = 0,
    baslangic: int = 0,
    uzunluk: int | None = None,
    genlik: float = 1.0,
) -> Sinyal:
    """``genlik * delta[n-k]`` birim darbe sinyali.

    ``uzunluk`` verilmezse darbe tek örnek olarak döndürülür. ``k`` destek
    aralığı dışındaysa sinyal tamamen sıfır olur.
    """
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
        raise GecersizSinyalHatasi("Darbe konumu tamsayı olmalı.")
    k = int(k)
    if uzunluk is None:
        if k < baslangic:
            baslangic = k
        uzunluk = k - baslangic + 1
    n = _zaman(baslangic, uzunluk)
    degerler = np.where(n == k, genlik, 0.0)
    return Sinyal(degerler, baslangic, f"{genlik:g}*delta[n-({k})]")


def birim_basamak(
    k: int = 0,
    baslangic: int = 0,
    uzunluk: int = 20,
    genlik: float = 1.0,
) -> Sinyal:
    """``genlik * u[n-k]`` birim basamak sinyali."""
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
        raise GecersizSinyalHatasi("Basamak konumu tamsayı olmalı.")
    n = _zaman(baslangic, uzunluk)
    return Sinyal(
        np.where(n >= int(k), genlik, 0.0),
        baslangic,
        f"{genlik:g}*u[n-({int(k)})]",
    )


def dikdortgen(
    baslangic: int = 0,
    uzunluk: int = 10,
    genlik: float = 1.0,
) -> Sinyal:
    """Sabit genlikli dikdörtgen (pencere) sinyali."""
    n = _zaman(baslangic, uzunluk)
    return Sinyal(np.full(n.size, genlik, dtype=float), baslangic, "dikdortgen")


def ucgen(
    baslangic: int = 0,
    uzunluk: int = 11,
    genlik: float = 1.0,
) -> Sinyal:
    """Tepesi ortada olan üçgen sinyali."""
    n = _zaman(baslangic, uzunluk)
    if uzunluk == 1:
        degerler = np.array([genlik], dtype=float)
    else:
        _sonlu(genlik=genlik)
        merkez = (uzunluk - 1) / 2.0
        degerler = genlik * (1.0 - np.abs(n - baslangic - merkez) / merkez)
    return Sinyal(degerler, baslangic, "ucgen")


def rampa(
    baslangic: int = 0,
    uzunluk: int = 10,
    egim: float = 1.0,
) -> Sinyal:
    """``egim * (n - baslangic)`` doğrusal rampa sinyali."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(egim=egim)
    return Sinyal(egim * (n - baslangic).astype(float), baslangic, "rampa")


def parcali_dogrusal(
    noktalar: Sequence[tuple[int, float]],
    baslangic: int | None = None,
    uzunluk: int | None = None,
    ad: str = "parcali_dogrusal",
) -> Sinyal:
    """Verilen ``(n, değer)`` noktalarından geçen parçalı doğrusal sinyal.

    Destek dışında kalan bölgelerde değer 0'dır. En az iki nokta gerekir.
    """
    if len(noktalar) < 2:
        raise GecersizSinyalHatasi("Parçalı doğrusal sinyal için en az iki nokta gerekli.")
    sirali = sorted((int(nokta), float(deger)) for nokta, deger in noktalar)
    if baslangic is None:
        baslangic = sirali[0][0]
    if uzunluk is None:
        uzunluk = sirali[-1][0] - baslangic + 1
    n = _zaman(baslangic, uzunluk)
    x = np.array([p[0] for p in sirali], dtype=float)
    y = np.array([p[1] for p in sirali], dtype=float)
    degerler = np.interp(n, x, y, left=0.0, right=0.0)
    return Sinyal(degerler, baslangic, ad)


def ustel(
    a: float | complex,
    baslangic: int = 0,
    uzunluk: int = 20,
) -> Sinyal:
    """``a**n`` üstel sinyali (``a`` gerçek veya karmaşık olabilir)."""
    n = _zaman(baslangic, uzunluk)
    try:
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            degerler = np.power(a, n)
    except (ValueError, ZeroDivisionError) as exc:
        raise GecersizSinyalHatasi(
            "Üstel sinyal bu taban ve indekslerle hesaplanamadı."
        ) from exc
    return Sinyal(degerler, baslangic, f"{a:g}^n")


def karmasik_ustel(
    omega: float = np.pi / 4,
    baslangic: int = 0,
    uzunluk: int = 20,
) -> Sinyal:
    """``exp(j*omega*n)`` karmaşık üstel sinyali."""
    n = _zaman(baslangic, uzunluk)
    return Sinyal(np.exp(1j * omega * n), baslangic, "exp(j*w*n)")


def sinus(
    genlik: float = 1.0,
    frekans: float = 0.1,
    faz: float = 0.0,
    baslangic: int = 0,
    uzunluk: int = 40,
) -> Sinyal:
    """``genlik * sin(2*pi*frekans*n + faz)`` sinyali (frekans: çevrim/örnek)."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(genlik=genlik, frekans=frekans, faz=faz)
    return Sinyal(
        genlik * np.sin(2.0 * np.pi * frekans * n + faz),
        baslangic,
        "sinus",
    )


def kosinus(
    genlik: float = 1.0,
    frekans: float = 0.1,
    faz: float = 0.0,
    baslangic: int = 0,
    uzunluk: int = 40,
) -> Sinyal:
    """``genlik * cos(2*pi*frekans*n + faz)`` sinyali."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(genlik=genlik, frekans=frekans, faz=faz)
    return Sinyal(
        genlik * np.cos(2.0 * np.pi * frekans * n + faz),
        baslangic,
        "kosinus",
    )


def sonumlu_sinus(
    genlik: float = 1.0,
    frekans: float = 0.1,
    sonum: float = 0.05,
    faz: float = 0.0,
    baslangic: int = 0,
    uzunluk: int = 40,
) -> Sinyal:
    """``genlik * exp(-sonum*(n-baslangic)) * sin(...)`` sönümlü sinüs."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(genlik=genlik, frekans=frekans, sonum=sonum, faz=faz)
    with np.errstate(over="ignore"):
        zarf = np.exp(-sonum * (n - baslangic))
    if not np.all(np.isfinite(zarf)):
        raise GecersizSinyalHatasi("Sönüm katsayısı bu uzunlukta taşmaya yol açıyor.")
    return Sinyal(
        genlik * zarf * np.sin(2.0 * np.pi * frekans * n + faz),
        baslangic,
        "sonumlu_sinus",
    )


def kare_dalga(
    genlik: float = 1.0,
    frekans: float = 0.1,
    faz: float = 0.0,
    baslangic: int = 0,
    uzunluk: int = 40,
) -> Sinyal:
    """Yüzde 50 doluluklu kare dalga: ilk yarı periyot ``+``, ikinci yarı ``-``.

    İşaret, ``sin`` değerinden değil çevrim kesrinden belirlenir; böylece
    ``sin(π)`` ve ``sin(2π)`` noktalarındaki yuvarlama işareti bozmaz ve
    sinyal tam periyodik kalır.

    Example:
        >>> kare_dalga(frekans=0.25, uzunluk=8).degerler.tolist()
        [1.0, 1.0, -1.0, -1.0, 1.0, 1.0, -1.0, -1.0]
    """
    n = _zaman(baslangic, uzunluk)
    _sonlu(genlik=genlik, frekans=frekans, faz=faz)
    kesir = _cevrim_kesri(frekans * n + faz / (2.0 * np.pi))
    pozitif = kesir < 0.5 - _FAZ_TOLERANSI
    return Sinyal(np.where(pozitif, genlik, -genlik), baslangic, "kare_dalga")


def testere_disi(
    genlik: float = 1.0,
    frekans: float = 0.1,
    faz: float = 0.0,
    baslangic: int = 0,
    uzunluk: int = 40,
) -> Sinyal:
    """``[-genlik, genlik)`` aralığında, ``n = baslangic``'ta başlayan testere dişi."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(genlik=genlik, frekans=frekans, faz=faz)
    faz_cevrim = faz / (2.0 * np.pi)
    degerler = 2.0 * _cevrim_kesri(frekans * (n - baslangic) + faz_cevrim) - 1.0
    return Sinyal(genlik * degerler, baslangic, "testere_disi")


def darbe_katarı(
    periyot: int = 5,
    baslangic: int = 0,
    uzunluk: int = 20,
    genlik: float = 1.0,
) -> Sinyal:
    """Her ``periyot`` örnekte bir darbe içeren darbe katarı."""
    if isinstance(periyot, bool) or not isinstance(periyot, (int, np.integer)):
        raise GecersizSinyalHatasi("Periyot tamsayı olmalı.")
    if int(periyot) < 1:
        raise GecersizSinyalHatasi("Periyot en az 1 olmalı.")
    if int(periyot) > MAKS_BASLANGIC:
        raise GecersizSinyalHatasi(f"Periyot çok büyük (> {MAKS_BASLANGIC}).")
    n = _zaman(baslangic, uzunluk)
    return Sinyal(
        np.where((n - baslangic) % int(periyot) == 0, genlik, 0.0),
        baslangic,
        "darbe_katarı",
    )


def gauss(
    ortalama: float = 0.0,
    standart_sapma: float = 1.0,
    baslangic: int = -10,
    uzunluk: int = 21,
) -> Sinyal:
    """Gauss (çan) eğrisi biçiminde sinyal."""
    _sonlu(ortalama=ortalama, standart_sapma=standart_sapma)
    if standart_sapma <= 0:
        raise GecersizSinyalHatasi("Standart sapma pozitif olmalı.")
    n = _zaman(baslangic, uzunluk)
    with np.errstate(over="ignore"):
        degerler = np.exp(-0.5 * ((n - ortalama) / standart_sapma) ** 2)
    return Sinyal(degerler, baslangic, "gauss")


def sinc(
    kesim: float = 1.0,
    merkez: float = 0.0,
    baslangic: int = -10,
    uzunluk: int = 21,
) -> Sinyal:
    """Normalize edilmiş sinc: ``kesim * sinc(kesim*(n-merkez))``."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(kesim=kesim, merkez=merkez)
    return Sinyal(kesim * np.sinc(kesim * (n - merkez)), baslangic, "sinc")


def hamming(baslangic: int = 0, uzunluk: int = 21) -> Sinyal:
    """Hamming penceresi."""
    _zaman(baslangic, uzunluk)
    return Sinyal(np.hamming(uzunluk), baslangic, "hamming")


def hanning(baslangic: int = 0, uzunluk: int = 21) -> Sinyal:
    """Hanning (Hann) penceresi."""
    _zaman(baslangic, uzunluk)
    return Sinyal(np.hanning(uzunluk), baslangic, "hanning")


def blackman(baslangic: int = 0, uzunluk: int = 21) -> Sinyal:
    """Blackman penceresi."""
    _zaman(baslangic, uzunluk)
    return Sinyal(np.blackman(uzunluk), baslangic, "blackman")


def rastgele_uniform(
    baslangic: int = 0,
    uzunluk: int = 20,
    alt: float = -1.0,
    ust: float = 1.0,
    tohum: int | None = None,
) -> Sinyal:
    """Düzgün dağılımlı rastgele sinyal (tohum ayarlanabilir)."""
    n = _zaman(baslangic, uzunluk)
    _sonlu(alt=alt, ust=ust)
    if ust < alt or not np.isfinite(ust - alt):
        raise GecersizSinyalHatasi("Üst sınır alt sınırdan küçük olamaz.")
    rng = _uretec(tohum)
    return Sinyal(rng.uniform(alt, ust, n.size), baslangic, "rastgele_uniform")


def rastgele_gauss(
    baslangic: int = 0,
    uzunluk: int = 20,
    ortalama: float = 0.0,
    standart_sapma: float = 1.0,
    tohum: int | None = None,
) -> Sinyal:
    """Gauss dağılımlı rastgele sinyal (tohum ayarlanabilir)."""
    _sonlu(ortalama=ortalama, standart_sapma=standart_sapma)
    if standart_sapma < 0:
        raise GecersizSinyalHatasi("Standart sapma negatif olamaz.")
    n = _zaman(baslangic, uzunluk)
    rng = _uretec(tohum)
    return Sinyal(
        rng.normal(ortalama, standart_sapma, n.size),
        baslangic,
        "rastgele_gauss",
    )


def kullanici_tanimli(
    degerler: Sequence[float] | np.ndarray,
    baslangic: int = 0,
    ad: str = "kullanici",
) -> Sinyal:
    """Kullanıcının verdiği diziden sinyal oluşturur."""
    return Sinyal(np.asarray(degerler), baslangic, ad)


def ifadeden(
    ifade: str,
    baslangic: int = 0,
    uzunluk: int = 40,
    ad: str = "ifade",
) -> Sinyal:
    """Güvenli ifade değerlendiricisiyle sinyal üretir.

    Example:
        >>> ifadeden("0.5**n * (n >= 0)", baslangic=0, uzunluk=4).degerler.tolist()
        [1.0, 0.5, 0.25, 0.125]
    """
    n = _zaman(baslangic, uzunluk)
    return Sinyal(ifade_degerlendir(ifade, n), baslangic, ad)
