"""LTI sistem analizi: nedensellik, kararlılık, yanıtlar ve DTFT.

Modül, bir dürtü yanıtı ``h[n]`` verildiğinde sistemin temel özelliklerini
hesaplar. Tüm fonksiyonlar :class:`~konvolusyon.sinyal.Sinyal` kabul eder ve
Tkinter/Matplotlib'e bağımlı değildir.

Sonlu destekli her ``h`` bir FIR sistemidir. Ifadeden üretilen ve kesilen
sonsuz diziler IIR sistemlerin yaklaşıklarıdır; bu durum
:func:`kesme_uyarisi` ile raporlanabilir.
"""

from __future__ import annotations

import numpy as np

from .cekirdek import konvolusyon
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal

VARSAYILAN_DTFT_NOKTASI = 1024
"""DTFT için varsayılan frekans noktası sayısı."""

_SIFIR_TOLERANSI = 1e-12


def nedensel_mi(h: Sinyal, tolerans: float = _SIFIR_TOLERANSI) -> bool:
    """Sistem nedensel mi? ``h[n] = 0`` (``n < 0``) koşulunu denetler.

    Example:
        >>> nedensel_mi(Sinyal([1.0, 2.0], 0))
        True
        >>> nedensel_mi(Sinyal([1.0, 2.0], -1))
        False
    """
    _sinyal_kontrol(h)
    if h.baslangic >= 0:
        return True
    negatif = h.degerler[: -h.baslangic]
    return bool(np.all(np.abs(negatif) <= tolerans))


def bibo_kararli_mi(h: Sinyal, tolerans: float = _SIFIR_TOLERANSI) -> tuple[bool, float]:
    """BIBO kararlılığını ``Σ|h[n]| < ∞`` koşuluyla denetler.

    Returns:
        ``(kararli, toplam_mutlak)`` çifti. Sonlu destekli sinyallerde toplam
        her zaman sonludur; bu nedenle sonuç genellikle ``(True, ...)`` olur.
    """
    _sinyal_kontrol(h)
    toplam = float(np.sum(np.abs(h.degerler)))
    return bool(np.isfinite(toplam)), toplam


def belleksiz_mi(h: Sinyal, tolerans: float = _SIFIR_TOLERANSI) -> bool:
    """Sistem belleksiz mi? Yalnızca ``h[0]`` sıfırdan farklı olmalıdır."""
    _sinyal_kontrol(h)
    maske = h.indisler != 0
    return bool(np.all(np.abs(h.degerler[maske]) <= tolerans))


def fir_mi(h: Sinyal) -> bool:
    """Sonlu destekli dürtü yanıtı FIR sistemini gösterir.

    ``Sinyal`` modeli sonlu olduğundan bu fonksiyon her zaman ``True`` döner;
    IIR yaklaşıkları için :func:`kesme_uyarisi` kullanılmalıdır.
    """
    _sinyal_kontrol(h)
    return True


def siniflandir(h: Sinyal, ifade_kaynakli: bool = False) -> str:
    """Sistemi ``FIR`` veya (kesilmiş) ``IIR yaklaşığı`` olarak sınıflandırır.

    Sonlu destekli her ``h`` FIR'dır. ``ifade_kaynakli`` yalnızca dürtü
    yanıtının sonsuz bir ifadeden kesildiği bilindiğinde ``True`` verilmelidir.
    """
    uyari = kesme_uyarisi(h, ifade_kaynakli=ifade_kaynakli)
    return "IIR yaklaşığı (kesilmiş)" if uyari else "FIR"


def kesme_uyarisi(
    h: Sinyal,
    ifade_kaynakli: bool = False,
    esik: float = 1e-3,
) -> str | None:
    """Kesilmiş sonsuz dürtü yanıtı için uyarı metni döndürür.

    Yalnızca ``ifade_kaynakli=True`` iken ve son örnek hâlâ anlamlıysa uyarı
    üretilir. Sonlu bir FIR sinyalinin son örneğinin sıfırdan farklı olması
    tek başına kesme göstergesi değildir.
    """
    _sinyal_kontrol(h)
    if not ifade_kaynakli:
        return None
    tepe = float(np.max(np.abs(h.degerler)))
    if tepe == 0.0:
        return None
    if abs(h.degerler[-1]) > esik * tepe:
        return (
            "Dürtü yanıtının son örneği hâlâ anlamlı; sonsuz (IIR) bir "
            "sistemin kesilmiş yaklaşığı olabilir. Uzunluğu artırmayı deneyin."
        )
    return None


def basamak_yaniti(h: Sinyal) -> Sinyal:
    """Basamak yanıtı ``s[n] = Σ_{k≤n} h[k]`` (kümülatif toplam).

    Example:
        >>> basamak_yaniti(Sinyal([1.0, 1.0, 1.0])).degerler.tolist()
        [1.0, 2.0, 3.0]
    """
    _sinyal_kontrol(h)
    return Sinyal(np.cumsum(h.degerler), h.baslangic, f"s[{h.ad}]")


def basamak_yaniti_konvolusyonla(h: Sinyal) -> Sinyal:
    """Basamak yanıtını ``h * u`` konvolüsyonuyla hesaplar (çapraz kontrol).

    ``u`` yalnızca ``n >= 0`` için 1'dir; destek negatif başlasa bile doğru
    sonuç verecek biçimde yeterli aralıkta kurulur.
    """
    _sinyal_kontrol(h)
    m = h.uzunluk
    if m > 100_000:  # pragma: no cover - savunma amaçlı
        raise GecersizSinyalHatasi("Çapraz kontrol için sinyal çok uzun.")
    bas_u = -(m - 1)
    son_u = m - 1
    indis = np.arange(bas_u, son_u + 1)
    u = Sinyal(np.where(indis >= 0, 1.0, 0.0), bas_u, "u")
    y = konvolusyon(h, u, "vektor")
    konum = h.baslangic - y.baslangic
    return Sinyal(y.degerler[konum : konum + m], h.baslangic, f"s[{h.ad}]")


def rampa_yaniti(h: Sinyal) -> Sinyal:
    """Rampa yanıtı ``r[n] = Σ_{k≤n} (n-k) h[k]``.

    Çift kümülatif toplamdan tek kümülatif toplam çıkarılarak elde edilir.
    """
    _sinyal_kontrol(h)
    tek = np.cumsum(h.degerler)
    cift = np.cumsum(tek)
    return Sinyal(cift - tek, h.baslangic, f"r[{h.ad}]")


def dtft(h: Sinyal, nokta: int = VARSAYILAN_DTFT_NOKTASI) -> tuple[np.ndarray, np.ndarray]:
    """DTFT'yi ``ω ∈ [-π, π]`` aralığında hesaplar.

    ``H(e^{jω}) = Σ_n h[n] e^{-jωn}``. Büyük sinyallerde bellek tüketimini
    sınırlamak için hesap parçalara bölünür.

    Args:
        h: Dürtü yanıtı.
        nokta: Frekans noktası sayısı (en az 2).

    Returns:
        ``(omega, H)`` çifti; ``omega`` gerçek, ``H`` karmaşık dizidir.

    Example:
        >>> w, H = dtft(Sinyal([1.0]), nokta=5)
        >>> np.allclose(H, 1.0)
        True
    """
    _sinyal_kontrol(h)
    if isinstance(nokta, bool) or not isinstance(nokta, (int, np.integer)):
        raise GecersizSinyalHatasi("DTFT nokta sayısı tamsayı olmalı.")
    if int(nokta) < 2:
        raise GecersizSinyalHatasi("DTFT için en az 2 frekans noktası gerekli.")

    omega = np.linspace(-np.pi, np.pi, int(nokta))
    H = np.zeros(omega.size, dtype=complex)
    adim = 512
    for bas in range(0, h.uzunluk, adim):
        parca = h.degerler[bas : bas + adim]
        indis = h.indisler[bas : bas + adim]
        H += np.exp(-1j * np.outer(omega, indis)) @ parca
    return omega, H


def genlik_db(H: np.ndarray, taban: float = 1e-12) -> np.ndarray:
    """Genliği desibel cinsinden döndürür: ``20 log10(|H|)``.

    Sıfıra çok yakın genlikler ``taban`` ile sınırlandırılır.
    """
    genlik = np.maximum(np.abs(np.asarray(H)), taban)
    return 20.0 * np.log10(genlik)


def faz_acilmis(H: np.ndarray) -> np.ndarray:
    """Fazı süreksizliklerden arındırarak (unwrap) döndürür."""
    return np.unwrap(np.angle(np.asarray(H)))


def grup_gecikmesi(omega: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Grup gecikmesi ``τ(ω) = -dφ/dω``; sıfır genlikte ``NaN``."""
    omega = np.asarray(omega, dtype=float)
    H = np.asarray(H)
    if omega.ndim != 1 or H.ndim != 1 or omega.size != H.size:
        raise GecersizSinyalHatasi("Grup gecikmesi için eşit uzunlukta 1B diziler gerekli.")
    if omega.size < 2:
        raise GecersizSinyalHatasi("Grup gecikmesi için en az 2 nokta gerekli.")
    faz = np.unwrap(np.angle(H))
    gecikme = -np.gradient(faz, omega)
    return np.where(np.abs(H) > _SIFIR_TOLERANSI, gecikme, np.nan)


def grup_gecikmesi_tam(h: Sinyal, omega: np.ndarray) -> np.ndarray:
    """Grup gecikmesini türev almadan, dürtü yanıtından hesaplar.

    ``τ(ω) = Re{ DTFT(n·h[n]) / DTFT(h[n]) }`` özdeşliği kullanılır. Sayısal
    türevin aksine, genliğin sıfırlandığı frekanslardaki ``π`` faz sıçramaları
    sahte tepeler üretmez; bu frekanslarda gecikme tanımsızdır (``NaN``).

    Example:
        >>> w = np.array([0.0, 0.5, 1.0])
        >>> grup_gecikmesi_tam(Sinyal([1.0, 1.0, 1.0]), w).round(9).tolist()
        [1.0, 1.0, 1.0]
    """
    _sinyal_kontrol(h)
    omega = np.asarray(omega, dtype=float)
    if omega.ndim != 1 or omega.size == 0:
        raise GecersizSinyalHatasi("Grup gecikmesi için boş olmayan 1B frekans dizisi gerekli.")
    H = np.zeros(omega.size, dtype=complex)
    turev = np.zeros(omega.size, dtype=complex)
    adim = 512
    for bas in range(0, h.uzunluk, adim):
        parca = h.degerler[bas : bas + adim]
        indis = h.indisler[bas : bas + adim]
        cekirdek = np.exp(-1j * np.outer(omega, indis))
        H += cekirdek @ parca
        turev += cekirdek @ (parca * indis)
    genlik = np.abs(H)
    gecerli = genlik > 1e-9 * max(float(np.max(genlik)), _SIFIR_TOLERANSI)
    sonuc = np.full(omega.size, np.nan)
    sonuc[gecerli] = np.real(turev[gecerli] / H[gecerli])
    return sonuc


def dc_kazanci(h: Sinyal) -> complex:
    """DC kazancı ``H(1) = Σ h[n]``."""
    _sinyal_kontrol(h)
    return complex(h.toplam)


def nyquist_kazanci(h: Sinyal) -> complex:
    """Nyquist kazancı ``H(-1) = Σ (-1)^n h[n]``."""
    _sinyal_kontrol(h)
    isaret = np.where(h.indisler % 2 == 0, 1.0, -1.0)
    return complex(np.sum(h.degerler * isaret))


def filtre_turu(h: Sinyal, nokta: int = 2049) -> str:
    """Genlik yanıtına bakarak basit bir filtre türü sezgisi üretir.

    Returns:
        ``"alçak geçiren"``, ``"yüksek geçiren"``, ``"bant geçiren"``,
        ``"bant durduran"``, ``"tüm geçiren benzeri (genlik düz)"``,
        ``"genel"`` veya ``"sıfır sistem"``.
    """
    _sinyal_kontrol(h)
    omega, H = dtft(h, nokta)
    genlik = np.abs(H)
    tepe = float(np.max(genlik))
    if tepe <= _SIFIR_TOLERANSI:
        return "sıfır sistem"
    if float(np.max(genlik) - np.min(genlik)) <= 0.1 * tepe:
        return "tüm geçiren benzeri (genlik düz)"

    orta = omega.size // 2
    g0 = float(genlik[orta])
    gpi = float(genlik[-1])
    maske_orta = (np.abs(omega) >= np.pi / 3) & (np.abs(omega) <= 2 * np.pi / 3)
    gmid = float(np.max(genlik[maske_orta])) if np.any(maske_orta) else 0.0

    if g0 >= 1.5 * gpi and g0 >= 0.5 * tepe:
        return "alçak geçiren"
    if gpi >= 1.5 * g0 and gpi >= 0.5 * tepe:
        return "yüksek geçiren"
    if g0 <= 0.5 * gmid and gpi <= 0.5 * gmid:
        return "bant geçiren"
    if g0 >= 0.5 * tepe and gpi >= 0.5 * tepe and gmid <= 0.5 * min(g0, gpi):
        return "bant durduran"
    return "genel"


def sifirlar(h: Sinyal) -> np.ndarray:
    """FIR dürtü yanıtının ``z`` düzlemindeki sıfırlarını döndürür.

    ``H(z) = Σ h[n] z^{-n}`` için ``z^{M-1} H(z)`` polinomunun kökleri
    ``np.roots(h)`` ile bulunur. Tek örnekli sinyalde boş dizi döner.
    """
    _sinyal_kontrol(h)
    if h.uzunluk < 2:
        return np.array([], dtype=complex)
    return np.roots(h.degerler)


def lti_analizi(h: Sinyal, ifade_kaynakli: bool = False) -> dict[str, object]:
    """Sistemin tüm özet özelliklerini tek sözlükte toplar.

    Args:
        h: Dürtü yanıtı.
        ifade_kaynakli: Dürtü yanıtı sonsuz bir ifadeden kesildiyse ``True``;
            bu durumda kesme uyarısı ve IIR sınıflandırması etkinleşir.

    Example:
        >>> ozet = lti_analizi(Sinyal([0.5, 0.5]))
        >>> ozet["nedensel"], ozet["belleksiz"]
        (True, False)
    """
    _sinyal_kontrol(h)
    kararli, toplam_abs = bibo_kararli_mi(h)
    return {
        "uzunluk": h.uzunluk,
        "baslangic": h.baslangic,
        "bitis": h.bitis,
        "nedensel": nedensel_mi(h),
        "kararli": kararli,
        "sum_abs_h": toplam_abs,
        "belleksiz": belleksiz_mi(h),
        "fir": fir_mi(h),
        "sinif": siniflandir(h, ifade_kaynakli),
        "kesme_uyarisi": kesme_uyarisi(h, ifade_kaynakli=ifade_kaynakli),
        "dc_kazanci": dc_kazanci(h),
        "nyquist_kazanci": nyquist_kazanci(h),
        "filtre_turu": filtre_turu(h),
    }


def _sinyal_kontrol(h: Sinyal) -> None:
    if not isinstance(h, Sinyal):
        raise GecersizSinyalHatasi("LTI analizi için Sinyal nesnesi gerekli.")
