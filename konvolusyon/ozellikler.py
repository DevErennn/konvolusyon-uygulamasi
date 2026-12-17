"""Konvolüsyonun cebirsel ve yapısal özelliklerinin doğrulanması.

Her doğrulama fonksiyonu ``(gecti, maksimum_fark, ayrinti)`` üçlüsünü
döndürür. ``ayrinti`` sözlüğü karşılaştırılan iki tarafın başlangıç indeksi,
uzunluğu ve toleransı gibi tanı bilgilerini taşır. Özelliklerin matematiksel
kanıt özetleri :data:`KANITLAR` sözlüğündedir; arayüz ve rapor bu metinleri
doğrudan kullanabilir.

Tüm karşılaştırmalar ``Sinyal`` nesneleri üzerinden yapılır; böylece zaman
ekseni (başlangıç indeksi) de doğrulanmış olur.
"""

from __future__ import annotations

from typing import Any, NamedTuple

import numpy as np

from .cekirdek import konvolusyon
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal

VARSAYILAN_TOLERANS = 1e-9
"""Özellik karşılaştırmalarında kullanılan varsayılan mutlak tolerans."""


class DogrulamaSonucu(NamedTuple):
    """Tek bir özellik doğrulamasının sonucu.

    Attributes:
        gecti: Maksimum fark toleransın altında mı?
        maksimum_fark: İki taraf arasındaki en büyük mutlak fark.
        ayrinti: Karşılaştırma tanı bilgileri (başlangıç, uzunluk, tolerans).
    """

    gecti: bool
    maksimum_fark: float
    ayrinti: dict[str, Any]


KANITLAR: dict[str, str] = {
    "değişme": (
        "y[n] = Σ_k x[k]h[n-k] toplamında m = n-k değişken değişimi yapılırsa "
        "y[n] = Σ_m h[m]x[n-m] elde edilir; toplam sırası sonucu değiştirmez."
    ),
    "birleşme": (
        "(x*h)*g ve x*(h*g) aynı üçlü toplamı Σ_i Σ_j x[i]h[j]g[n-i-j] "
        "olarak yazılabilir; toplama sırası değişebilir."
    ),
    "dağılma": (
        "x*(h1+h2) = Σ_k x[k](h1[n-k]+h2[n-k]) = (x*h1)[n] + (x*h2)[n]; "
        "toplamın doğrusallığından gelir."
    ),
    "birim darbe özdeşliği": (
        "x*δ = Σ_k x[k]δ[n-k] = x[n]; δ yalnızca k=n terimini seçer."
    ),
    "kaydırma": (
        "x*δ[n-k] = x[n-k]; δ[n-k] yalnızca k indisli terimi seçer, "
        "bu da sinyali k kadar geciktirir."
    ),
    "doğrusallık": (
        "Konvolüsyon x'e göre doğrusaldır: (a x1 + b x2)*h = "
        "a(x1*h) + b(x2*h). Toplam ve ölçekleme tanımdan doğrudan çıkar."
    ),
    "zamanla değişmezlik": (
        "x[n-k]*h = y[n-k]. Girişi k kaydırmak, çıkışı aynı miktarda "
        "kaydırır; LTI sisteminin tanımı budur."
    ),
    "toplam kuralı": (
        "Σ_n y[n] = Σ_n Σ_k x[k]h[n-k] = (Σ_k x[k])(Σ_m h[m]); "
        "toplamlar ayrışır."
    ),
    "uzunluk kuralı": (
        "x N, h M örnek uzunluktaysa y'nin desteği N+M-1 örnek içerir; "
        "en erken ve en geç örtüşen terimler sınırı belirler."
    ),
    "destek kayması": (
        "y'nin desteği [a_x+a_h, b_x+b_h] aralığıdır; başlangıç indeksleri "
        "toplanır, bitiş indeksleri toplanır."
    ),
    "enerji (Young) eşitsizliği": (
        "Young eşitsizliği r=2, p=1, q=2 ile ||x*h||_2 ≤ ||x||_1 ||h||_2 "
        "verir; simetrik olarak ||x*h||_2 ≤ ||h||_1 ||x||_2 de geçerlidir."
    ),
}


def _konv(x: Sinyal, h: Sinyal) -> Sinyal:
    """Özellik testleri için uygun yöntemi seçerek konvolüsyon hesaplar."""
    if x.uzunluk * h.uzunluk <= 100_000:
        return konvolusyon(x, h, "vektor")
    return konvolusyon(x, h, "fft")


def maksimum_fark(a: Sinyal, b: Sinyal) -> tuple[float, dict[str, Any]]:
    """İki sinyal arasındaki en büyük mutlak farkı ve tanı bilgisini döndürür.

    Destekler (başlangıç veya uzunluk) uyuşmuyorsa fark ``inf`` kabul edilir.

    Example:
        >>> a = Sinyal([1.0, 2.0])
        >>> b = Sinyal([1.0, 2.5])
        >>> maksimum_fark(a, b)[0]
        0.5
    """
    if not isinstance(a, Sinyal) or not isinstance(b, Sinyal):
        raise GecersizSinyalHatasi("Karşılaştırma iki Sinyal nesnesi gerektirir.")
    ayrinti: dict[str, Any] = {
        "a_baslangic": a.baslangic,
        "b_baslangic": b.baslangic,
        "a_uzunluk": a.uzunluk,
        "b_uzunluk": b.uzunluk,
    }
    if a.baslangic != b.baslangic or a.uzunluk != b.uzunluk:
        ayrinti["neden"] = "destek uyuşmuyor"
        return float("inf"), ayrinti
    fark = float(np.max(np.abs(a.degerler - b.degerler)))
    ayrinti["fark"] = fark
    return fark, ayrinti


def _sonuc(a: Sinyal, b: Sinyal, tolerans: float) -> DogrulamaSonucu:
    """Farkı, sinyal genliğine göre ölçeklenen toleransla değerlendirir.

    Yuvarlama hatası genlikle orantılı büyür; mutlak tolerans, büyük genlikli
    sinyallerde doğru özellikleri yanlışlıkla "kaldı" gösterirdi.
    """
    fark, ayrinti = maksimum_fark(a, b)
    olcek = max(1.0, float(np.max(np.abs(a.degerler))), float(np.max(np.abs(b.degerler))))
    ayrinti["tolerans"] = tolerans * olcek
    return DogrulamaSonucu(bool(fark <= tolerans * olcek), fark, ayrinti)


def degisme(x: Sinyal, h: Sinyal, tolerans: float = VARSAYILAN_TOLERANS) -> DogrulamaSonucu:
    """``x*h == h*x`` (değişme özelliği) doğrular."""
    return _sonuc(_konv(x, h), _konv(h, x), tolerans)


def birlesme(
    x: Sinyal,
    h: Sinyal,
    g: Sinyal,
    tolerans: float = VARSAYILAN_TOLERANS,
) -> DogrulamaSonucu:
    """``(x*h)*g == x*(h*g)`` (birleşme özelliği) doğrular."""
    return _sonuc(_konv(_konv(x, h), g), _konv(x, _konv(h, g)), tolerans)


def dagilma(
    x: Sinyal,
    h1: Sinyal,
    h2: Sinyal,
    tolerans: float = VARSAYILAN_TOLERANS,
) -> DogrulamaSonucu:
    """``x*(h1+h2) == x*h1 + x*h2`` (dağılma özelliği) doğrular."""
    return _sonuc(_konv(x, h1.topla(h2)), _konv(x, h1).topla(_konv(x, h2)), tolerans)


def birim_darbe_ozdesligi(
    x: Sinyal, tolerans: float = VARSAYILAN_TOLERANS
) -> DogrulamaSonucu:
    """``x*δ == x`` özdeşliğini doğrular."""
    return _sonuc(_konv(x, Sinyal(np.array([1.0]), 0, "delta")), x, tolerans)


def kaydirma(
    x: Sinyal,
    k: int,
    tolerans: float = VARSAYILAN_TOLERANS,
) -> DogrulamaSonucu:
    """``x*δ[n-k] == x[n-k]`` kaydırma özelliğini doğrular."""
    return _sonuc(
        _konv(x, Sinyal(np.array([1.0]), k, f"delta[n-{k}]")), x.kaydir(k), tolerans
    )


def dogrusallik(
    x1: Sinyal,
    x2: Sinyal,
    h: Sinyal,
    a: float = 2.0,
    b: float = -0.5,
    tolerans: float = VARSAYILAN_TOLERANS,
) -> DogrulamaSonucu:
    """``(a*x1 + b*x2)*h == a*(x1*h) + b*(x2*h)`` doğrular."""
    sol = _konv(x1.olcekle(a).topla(x2.olcekle(b)), h)
    sag = _konv(x1, h).olcekle(a).topla(_konv(x2, h).olcekle(b))
    return _sonuc(sol, sag, tolerans)


def zamanla_degismezlik(
    x: Sinyal,
    h: Sinyal,
    k: int = 3,
    tolerans: float = VARSAYILAN_TOLERANS,
) -> DogrulamaSonucu:
    """``x[n-k]*h == y[n-k]`` zamanla değişmezliği doğrular."""
    return _sonuc(_konv(x.kaydir(k), h), _konv(x, h).kaydir(k), tolerans)


def toplam_kurali(
    x: Sinyal, h: Sinyal, tolerans: float = VARSAYILAN_TOLERANS
) -> DogrulamaSonucu:
    """``Σy == (Σx)(Σh)`` toplam kuralını doğrular."""
    y = _konv(x, h)
    beklenen = x.toplam * h.toplam
    fark = float(abs(y.toplam - beklenen))
    olcek = max(1.0, abs(beklenen))
    ayrinti: dict[str, Any] = {
        "y_toplam": y.toplam,
        "beklenen": beklenen,
        "bagil_fark": fark / olcek,
        "tolerans": tolerans,
    }
    return DogrulamaSonucu(bool(fark <= tolerans * olcek), fark, ayrinti)


def uzunluk_kurali(x: Sinyal, h: Sinyal) -> DogrulamaSonucu:
    """``len(y) == N + M - 1`` uzunluk kuralını doğrular."""
    y = _konv(x, h)
    beklenen = x.uzunluk + h.uzunluk - 1
    fark = float(abs(y.uzunluk - beklenen))
    ayrinti = {
        "y_uzunluk": y.uzunluk,
        "beklenen": beklenen,
        "n": x.uzunluk,
        "m": h.uzunluk,
    }
    return DogrulamaSonucu(bool(fark == 0.0), fark, ayrinti)


def destek_kaymasi(x: Sinyal, h: Sinyal) -> DogrulamaSonucu:
    """``y`` desteğinin ``[a_x+a_h, b_x+b_h]`` olduğunu doğrular."""
    y = _konv(x, h)
    bas = x.baslangic + h.baslangic
    son = x.bitis + h.bitis
    fark = float(abs(y.baslangic - bas) + abs(y.bitis - son))
    ayrinti = {
        "y_baslangic": y.baslangic,
        "y_bitis": y.bitis,
        "beklenen_baslangic": bas,
        "beklenen_bitis": son,
    }
    return DogrulamaSonucu(bool(fark == 0.0), fark, ayrinti)


def enerji_young(
    x: Sinyal, h: Sinyal, tolerans: float = VARSAYILAN_TOLERANS
) -> DogrulamaSonucu:
    """Young eşitsizliği ile enerji sınırını doğrular.

    ``||y||_2 <= ||x||_1 * ||h||_2`` ve simetriği kontrol edilir. Eşitsizlik
    sağlanıyorsa ``gecti`` doğrudur. ``maksimum_fark`` sınırın aşıldığı
    miktardır (``max(0, ||y||_2 - sınır)``); eşitsizlik sağlanıyorsa 0 olur.
    Sınır değerleri ``ayrinti`` sözlüğünde verilir.
    """
    y = _konv(x, h)
    y_norm = float(np.sqrt(y.enerji))
    x_l1 = float(np.sum(np.abs(x.degerler)))
    h_l1 = float(np.sum(np.abs(h.degerler)))
    x_l2 = float(np.sqrt(x.enerji))
    h_l2 = float(np.sqrt(h.enerji))
    sinir1 = x_l1 * h_l2
    sinir2 = h_l1 * x_l2
    pay = max(0.0, y_norm - min(sinir1, sinir2))
    ayrinti = {
        "y_l2": y_norm,
        "sinir_l1_l2": sinir1,
        "sinir_l1_l2_simetrik": sinir2,
        "asildi": bool(
            y_norm > min(sinir1, sinir2) + tolerans * max(1.0, y_norm)
        ),
    }
    return DogrulamaSonucu(not ayrinti["asildi"], pay, ayrinti)


def hepsini_dogrula(
    x: Sinyal,
    h: Sinyal,
    g: Sinyal | None = None,
    tolerans: float = VARSAYILAN_TOLERANS,
) -> list[tuple[str, DogrulamaSonucu]]:
    """Tüm özellikleri sırayla doğrular ve ``(ad, sonuç)`` listesi döndürür.

    Args:
        x: Birinci sinyal.
        h: İkinci sinyal (dürtü yanıtı).
        g: Birleşme için üçüncü sinyal. ``None`` ise ``x.kaydir(1)`` kullanılır.
        tolerans: Karşılaştırma toleransı.

    Example:
        >>> x, h = Sinyal([1.0, 2.0]), Sinyal([1.0, 1.0])
        >>> adlar = [ad for ad, _ in hepsini_dogrula(x, h)]
        >>> "değişme" in adlar and "uzunluk kuralı" in adlar
        True
    """
    if g is None:
        g = x.kaydir(1)
    return [
        ("değişme", degisme(x, h, tolerans)),
        ("birleşme", birlesme(x, h, g, tolerans)),
        ("dağılma", dagilma(x, h, g, tolerans)),
        ("birim darbe özdeşliği", birim_darbe_ozdesligi(x, tolerans)),
        ("kaydırma", kaydirma(x, 2, tolerans)),
        ("doğrusallık", dogrusallik(x, g, h, tolerans=tolerans)),
        ("zamanla değişmezlik", zamanla_degismezlik(x, h, 3, tolerans)),
        ("toplam kuralı", toplam_kurali(x, h, tolerans)),
        ("uzunluk kuralı", uzunluk_kurali(x, h)),
        ("destek kayması", destek_kaymasi(x, h)),
        ("enerji (Young) eşitsizliği", enerji_young(x, h, tolerans)),
    ]
