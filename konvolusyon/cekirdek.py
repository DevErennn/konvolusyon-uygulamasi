"""Beş farklı ayrık zamanlı konvolüsyon yöntemi.

Tüm yöntemler aynı sözleşmeyi paylaşır:

* Girdi: iki :class:`~konvolusyon.sinyal.Sinyal` nesnesi.
* Çıktı: ``N + M - 1`` uzunluğunda yeni bir ``Sinyal``.
* Sonuç başlangıç indeksi: ``x.baslangic + h.baslangic``.

NumPy'nin hazır ``convolve`` işlevi ve SciPy bu modülde **kullanılmaz**;
yalnızca testlerde referans karşılaştırması amacıyla çağrılır.
"""

from __future__ import annotations

import time
import warnings
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal, overload

import numpy as np

from .hatalar import GecersizSinyalHatasi, YontemHatasi
from .sinyal import Sinyal

# Otomatik yöntem seçiminde N*M bu eşiği aşarsa FFT tercih edilir.
OTOMATIK_ESIK = 4096

YONTEMLER = ("dogrudan", "vektor", "toeplitz", "dairesel", "fft")

_YONTEM_ALIASLARI = {
    "dogrudan": "dogrudan",
    "doğrudan": "dogrudan",
    "direct": "dogrudan",
    "vektor": "vektor",
    "vektör": "vektor",
    "vektorel": "vektor",
    "vektörel": "vektor",
    "vector": "vektor",
    "toeplitz": "toeplitz",
    "dairesel": "dairesel",
    "circular": "dairesel",
    "fft": "fft",
    "otomatik": "otomatik",
    "auto": "otomatik",
}


@dataclass(frozen=True)
class Olcum:
    """Bir konvolüsyon çalışmasının ölçüm sonucu.

    Attributes:
        yontem: Kullanılan yöntemin kanonik adı.
        sure_ms: Duvarsaati süresi (milisaniye).
        islem_sayisi: Kaba çarpma/toplama işlem sayısı tahmini.
        n: İlk sinyalin uzunluğu.
        m: İkinci sinyalin uzunluğu.
    """

    yontem: str
    sure_ms: float
    islem_sayisi: int
    n: int
    m: int


def _girdi_kontrol(x: Sinyal, h: Sinyal) -> None:
    if not isinstance(x, Sinyal) or not isinstance(h, Sinyal):
        raise GecersizSinyalHatasi("Konvolüsyon girdileri Sinyal nesnesi olmalı.")


def _sonuc(y: np.ndarray, baslangic: int, ad: str) -> Sinyal:
    """Sayısal taşmayı denetleyip sonucu ``Sinyal`` olarak paketler."""
    if not np.all(np.isfinite(y)):
        warnings.warn(
            "Konvolüsyon sonucunda taşma oluştu; değerler sonsuza ulaştı.",
            RuntimeWarning,
            stacklevel=3,
        )
        raise GecersizSinyalHatasi(
            "Konvolüsyon sonucu sayısal olarak taştı. Giriş genliklerini küçültün."
        )
    return Sinyal(y, baslangic, ad)


def konvolusyon_dogrudan(x: Sinyal, h: Sinyal) -> Sinyal:
    """Konvolüsyonu iç içe iki döngüyle, tanımdan doğrudan hesaplar.

    Her çıkış indeksi ``n`` için ``h[n-k]``'nin tanımlı olduğu ``k`` aralığı
    ``max(0, n-M+1) ≤ k ≤ min(n, N-1)`` bulunur ve ``y[n] = sum_k x[k] * h[n-k]``
    toplamı açıkça biriktirilir (dizi indeksleri 0'dan başlar; gerçek zaman
    ekseni sonuçta ``a_x + a_h`` ile kaydırılır). Eğitim amaçlı en yalın
    sürümdür; karmaşık değerli sinyalleri destekler.

    Example:
        >>> konvolusyon_dogrudan(Sinyal([1, 2]), Sinyal([1, 1])).degerler.tolist()
        [1.0, 3.0, 2.0]
    """
    _girdi_kontrol(x, h)
    xd, hd = x.degerler, h.degerler
    n, m = xd.size, hd.size
    tur = np.result_type(xd.dtype, hd.dtype)
    y = np.zeros(n + m - 1, dtype=tur)

    for indis in range(n + m - 1):
        k_alt = max(0, indis - m + 1)
        k_ust = min(indis, n - 1)
        toplam = y[indis]
        for k in range(k_alt, k_ust + 1):
            toplam += xd[k] * hd[indis - k]
        y[indis] = toplam

    return _sonuc(y, x.baslangic + h.baslangic, f"{x.ad}*{h.ad}")


def konvolusyon_vektor(x: Sinyal, h: Sinyal) -> Sinyal:
    """Vektörleştirilmiş konvolüsyon: her ``h[j]`` için kaydırılmış ``x`` toplar.

    Python döngüsü yalnızca ``h`` uzunluğu kadardır; içteki işlem NumPy
    vektörleriyle yapılır. Karmaşık değerli sinyalleri destekler.

    Example:
        >>> konvolusyon_vektor(Sinyal([1, 2]), Sinyal([1, 1])).degerler.tolist()
        [1.0, 3.0, 2.0]
    """
    _girdi_kontrol(x, h)
    xd, hd = x.degerler, h.degerler
    n, m = xd.size, hd.size
    tur = np.result_type(xd.dtype, hd.dtype)
    y = np.zeros(n + m - 1, dtype=tur)

    for j in range(m):
        hj = hd[j]
        if hj == 0:
            continue
        y[j : j + n] += xd * hj

    return _sonuc(y, x.baslangic + h.baslangic, f"{x.ad}*{h.ad}")


def _toeplitz_kur(hd: np.ndarray, n: int, tur: np.dtype) -> np.ndarray:
    """``h`` dizisinden ``(N+M-1) x N`` Toeplitz matrisini kurar.

    ``T[i, j] = h[i-j]`` (indeks destek dışındaysa 0). Böylece ``T @ x``
    doğrusal konvolüsyonu verir.
    """
    m = hd.size
    T = np.zeros((n + m - 1, n), dtype=tur)
    for j in range(n):
        T[j : j + m, j] = hd
    return T


def konvolusyon_toeplitz(x: Sinyal, h: Sinyal) -> Sinyal:
    """Konvolüsyonu Toeplitz matris-vektör çarpımı olarak hesaplar.

    Matris ``np.lib.stride_tricks`` kullanılmadan, köşegenlerin açıkça
    doldurulmasıyla kurulur. Karmaşık değerli sinyalleri destekler.

    Example:
        >>> konvolusyon_toeplitz(Sinyal([1, 2]), Sinyal([1, 1])).degerler.tolist()
        [1.0, 3.0, 2.0]
    """
    _girdi_kontrol(x, h)
    xd, hd = x.degerler, h.degerler
    tur = np.result_type(xd.dtype, hd.dtype)
    T = _toeplitz_kur(hd, xd.size, tur)
    y = T @ xd
    return _sonuc(y, x.baslangic + h.baslangic, f"{x.ad}*{h.ad}")


def konvolusyon_dairesel(x: Sinyal, h: Sinyal, L: int | None = None) -> Sinyal:
    """``L`` noktalı çevrimsel (dairesel) konvolüsyonu hesaplar.

    Girişler ``L`` noktaya sıfır dolgulanır (``L``'den uzunsa kırpılır) ve
    ``y[t] = sum_k x[k] * h[(t-k) mod L]`` uygulanır.

    ``L >= N + M - 1`` seçildiğinde sonuç doğrusal konvolüsyonla birebir
    aynıdır. ``L < N + M - 1`` seçildiğinde zamanda örtüşme (aliasing)
    gözlenir; bu, dairesel konvolüsyonun doğal sonucudur.

    Args:
        x: İlk sinyal.
        h: İkinci sinyal.
        L: Çevrim uzunluğu. ``None`` ise ``N + M - 1``.

    Example:
        >>> konvolusyon_dairesel(Sinyal([1, 2]), Sinyal([1, 1])).degerler.tolist()
        [1.0, 3.0, 2.0]
    """
    _girdi_kontrol(x, h)
    xd, hd = x.degerler, h.degerler
    n, m = xd.size, hd.size
    if L is None:
        L = n + m - 1
    if isinstance(L, bool) or not isinstance(L, (int, np.integer)) or int(L) < 1:
        raise YontemHatasi("Çevrim uzunluğu L pozitif tamsayı olmalı.")
    L = int(L)

    tur = np.result_type(xd.dtype, hd.dtype)
    xp = np.zeros(L, dtype=tur)
    hp = np.zeros(L, dtype=tur)
    kx = min(n, L)
    kh = min(m, L)
    xp[:kx] = xd[:kx]
    hp[:kh] = hd[:kh]

    y = np.zeros(L, dtype=tur)
    for k in range(L):
        if xp[k] == 0:
            continue
        # np.roll(hp, k)[t] = hp[(t-k) mod L]
        y += xp[k] * np.roll(hp, k)

    return _sonuc(y, x.baslangic + h.baslangic, f"{x.ad}*{h.ad} (dairesel L={L})")


def konvolusyon_fft(x: Sinyal, h: Sinyal, rfft: bool = True) -> Sinyal:
    """Konvolüsyonu sıfır dolgulu FFT çarpımıyla hesaplar.

    Doğrusal konvolüsyon için FFT uzunluğu ``N + M - 1`` seçilir; bu sayede
    dairesel örtüşme oluşmaz. Gerçek girişlerde varsayılan olarak ``rfft``
    kullanılır. Sonuç, kayan nokta yuvarlama hatası nedeniyle referanstan
    ~1e-12 mertebesinde sapabilir.

    Args:
        x: İlk sinyal.
        h: İkinci sinyal.
        rfft: Gerçek girişlerde gerçek FFT kullanılsın mı?

    Example:
        >>> konvolusyon_fft(Sinyal([1, 2]), Sinyal([1, 1])).degerler.tolist()
        [1.0, 3.0, 2.0]
    """
    _girdi_kontrol(x, h)
    xd, hd = x.degerler, h.degerler
    n, m = xd.size, hd.size
    L = n + m - 1
    karmasik = np.iscomplexobj(xd) or np.iscomplexobj(hd)

    if rfft and not karmasik:
        y = np.fft.irfft(np.fft.rfft(xd, L) * np.fft.rfft(hd, L), L)
    else:
        y = np.fft.ifft(np.fft.fft(xd, L) * np.fft.fft(hd, L))
        if not karmasik:
            y = y.real

    return _sonuc(np.asarray(y), x.baslangic + h.baslangic, f"{x.ad}*{h.ad}")


def _yontem_anahtari(yontem: str) -> str:
    if not isinstance(yontem, str):
        raise YontemHatasi("Yöntem adı metin olmalı.")
    anahtar = _YONTEM_ALIASLARI.get(yontem.strip().lower())
    if anahtar is None:
        raise YontemHatasi(
            f"Bilinmeyen yöntem: {yontem!r}. Geçerli yöntemler: "
            + ", ".join((*YONTEMLER, "otomatik"))
        )
    return anahtar


def _otomatik_sec(x: Sinyal, h: Sinyal) -> str:
    """Küçük girişlerde vektörleştirilmiş, büyük girişlerde FFT yöntemini seçer."""
    return "vektor" if x.uzunluk * h.uzunluk <= OTOMATIK_ESIK else "fft"


def _islem_sayisi(yontem: str, n: int, m: int) -> int:
    if yontem in {"dogrudan", "vektor", "toeplitz"}:
        return n * m
    if yontem == "dairesel":
        L = n + m - 1
        return L * L
    # FFT: üç dönüşüm + bir çarpma; kaba üst sınır.
    L = n + m - 1
    return 3 * L * int(np.ceil(np.log2(max(L, 2))))


@overload
def konvolusyon(
    x: Sinyal,
    h: Sinyal,
    yontem: str = "dogrudan",
    olc: Literal[False] = False,
) -> Sinyal: ...


@overload
def konvolusyon(
    x: Sinyal,
    h: Sinyal,
    yontem: str = "dogrudan",
    *,
    olc: Literal[True],
) -> tuple[Sinyal, Olcum]: ...


@overload
def konvolusyon(
    x: Sinyal,
    h: Sinyal,
    yontem: str,
    olc: bool,
) -> Sinyal | tuple[Sinyal, Olcum]: ...


def konvolusyon(
    x: Sinyal,
    h: Sinyal,
    yontem: str = "dogrudan",
    olc: bool = False,
) -> Sinyal | tuple[Sinyal, Olcum]:
    """Seçilen yöntemle ayrık zamanlı konvolüsyonu hesaplar.

    Args:
        x: İlk sinyal.
        h: İkinci sinyal (dürtü yanıtı).
        yontem: ``dogrudan``, ``vektor``, ``toeplitz``, ``dairesel``, ``fft``
            veya ``otomatik``.
        olc: ``True`` ise sonuçla birlikte süre ve işlem sayısı ölçümü döner.

    Returns:
        ``Sinyal`` ya da ``(Sinyal, Olcum)``.

    Raises:
        YontemHatasi: Yöntem adı geçersizse.
        GecersizSinyalHatasi: Girdiler ``Sinyal`` değilse veya sonuç taşarsa.

    Example:
        >>> y = konvolusyon(Sinyal([1, 2]), Sinyal([1, 1]), "fft")
        >>> y.degerler.tolist()
        [1.0, 3.0, 2.0]
        >>> y, olcum = konvolusyon(Sinyal([1]), Sinyal([1]), "vektor", olc=True)
        >>> olcum.yontem
        'vektor'
    """
    _girdi_kontrol(x, h)
    anahtar = _yontem_anahtari(yontem)
    if anahtar == "otomatik":
        anahtar = _otomatik_sec(x, h)

    islevler: dict[str, Callable[[Sinyal, Sinyal], Sinyal]] = {
        "dogrudan": konvolusyon_dogrudan,
        "vektor": konvolusyon_vektor,
        "toeplitz": konvolusyon_toeplitz,
        "dairesel": konvolusyon_dairesel,
        "fft": konvolusyon_fft,
    }

    basla = time.perf_counter()
    y = islevler[anahtar](x, h)
    sure_ms = (time.perf_counter() - basla) * 1000.0

    # Alt taşma: iki girişte de sıfır olmayan değer varken sonuç tamamen
    # sıfırsa kullanıcıyı bilgilendir (sayısal duyarlılık uyarısı).
    if (
        np.any(x.degerler != 0)
        and np.any(h.degerler != 0)
        and np.all(y.degerler == 0)
    ):
        warnings.warn(
            "Konvolüsyon sonucu tamamen sıfır; olası alt taşma (underflow).",
            RuntimeWarning,
            stacklevel=2,
        )

    if olc:
        return y, Olcum(
            yontem=anahtar,
            sure_ms=sure_ms,
            islem_sayisi=_islem_sayisi(anahtar, x.uzunluk, h.uzunluk),
            n=x.uzunluk,
            m=h.uzunluk,
        )
    return y


def dairesel_dolgu_yeterli(x: Sinyal, h: Sinyal, L: int) -> bool:
    """``L`` noktalı dairesel konvolüsyon doğrusal sonuca eşit mi?

    ``L >= N + M - 1`` ise eşittir; aksi halde zamanda örtüşme (aliasing) beklenir.
    """
    return int(L) >= x.uzunluk + h.uzunluk - 1
