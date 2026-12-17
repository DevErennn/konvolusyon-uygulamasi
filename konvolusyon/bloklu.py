"""Uzun sinyaller için bloklu konvolüsyon (bindirme-toplama / bindirme-saklama).

Bloklu yöntemler, uzun bir ``x`` sinyalini küçük parçalara böler; her parçayı
kısa ``h`` ile konvolve edip sonuçları uygun konumlarda birleştirir. Böylece
bellek kullanımı sınırlanır ve gerçek zamanlı işlemeye yaklaşılır.

Her iki yöntem de doğrusal konvolüsyonla **birebir aynı** sonucu verir;
fark yalnızca ara bellek ve blok sayısıdır. Modül Tkinter/Matplotlib'den
bağımsızdır.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from .cekirdek import konvolusyon
from .hatalar import GecersizSinyalHatasi, YontemHatasi
from .sinyal import Sinyal
from .yardimci import MAKS_SINYAL_UZUNLUGU

VARSAYILAN_BLOK_BOYUTU = 128
"""Blok boyutu belirtilmediğinde kullanılan örnek sayısı."""

BlokYontemi = Literal["toplama", "saklama"]

_YONTEM_ALIASLARI = {
    "toplama": "toplama",
    "bindirme-toplama": "toplama",
    "overlap-add": "toplama",
    "ola": "toplama",
    "saklama": "saklama",
    "bindirme-saklama": "saklama",
    "overlap-save": "saklama",
    "ols": "saklama",
}


@dataclass(frozen=True)
class BlokSonucu:
    """Bloklu konvolüsyonun sonucu ve çalışma bilgisi.

    Attributes:
        sinyal: Doğrusal konvolüsyonla aynı ``Sinyal``.
        blok_boyutu: Kullanılan blok uzunluğu (örnek).
        blok_sayisi: İşlenen blok sayısı.
        yontem: Kanonik yöntem adı (``"toplama"`` veya ``"saklama"``).
        islem_sayisi: Kaba çarpma/toplama tahmini.
    """

    sinyal: Sinyal
    blok_boyutu: int
    blok_sayisi: int
    yontem: str
    islem_sayisi: int


def _blok_boyutu_dogrula(blok_boyutu: int) -> int:
    if isinstance(blok_boyutu, bool) or not isinstance(
        blok_boyutu, (int, np.integer)
    ):
        raise GecersizSinyalHatasi("Blok boyutu tamsayı olmalı.")
    if int(blok_boyutu) < 1:
        raise GecersizSinyalHatasi("Blok boyutu en az 1 olmalı.")
    if int(blok_boyutu) > MAKS_SINYAL_UZUNLUGU:
        raise GecersizSinyalHatasi(
            f"Blok boyutu en fazla {MAKS_SINYAL_UZUNLUGU} olabilir."
        )
    return int(blok_boyutu)


def _yontem_dogrula(yontem: str) -> str:
    anahtar = _YONTEM_ALIASLARI.get(str(yontem).strip().lower())
    if anahtar is None:
        raise YontemHatasi(
            f"Bilinmeyen bloklu konvolüsyon yöntemi: {yontem!r}. "
            "Geçerli değerler: toplama, saklama."
        )
    return anahtar


def _girdi_kontrol(x: Sinyal, h: Sinyal) -> None:
    if not isinstance(x, Sinyal) or not isinstance(h, Sinyal):
        raise GecersizSinyalHatasi("Bloklu konvolüsyon girdileri Sinyal olmalı.")


def bindirme_toplama(
    x: Sinyal, h: Sinyal, blok_boyutu: int = VARSAYILAN_BLOK_BOYUTU
) -> BlokSonucu:
    """Bindirme-toplama (overlap-add) yöntemiyle konvolüsyon.

    ``x`` sinyali ``blok_boyutu`` uzunluğunda parçalara ayrılır; her parçanın
    ``h`` ile konvolüsyonu, tam sonuçtaki konumuna eklenir. Parçaların
    kuyrukları birbirine bindirilerek toplanır.

    Args:
        x: Uzun giriş sinyali.
        h: Kısa dürtü yanıtı.
        blok_boyutu: Parça uzunluğu (en az 1).

    Returns:
        Sonucu ve blok istatistiklerini içeren :class:`BlokSonucu`.

    Example:
        >>> x = Sinyal([1, 2, 3, 4], 0)
        >>> h = Sinyal([1, 1], 0)
        >>> bindirme_toplama(x, h, blok_boyutu=2).sinyal.degerler.tolist()
        [1.0, 3.0, 5.0, 7.0, 4.0]
    """
    _girdi_kontrol(x, h)
    blok = _blok_boyutu_dogrula(blok_boyutu)
    n, m = x.uzunluk, h.uzunluk
    tur = np.result_type(x.degerler.dtype, h.degerler.dtype)
    toplam = np.zeros(n + m - 1, dtype=tur)

    blok_sayisi = 0
    for bas in range(0, n, blok):
        parca = Sinyal(x.degerler[bas : bas + blok], 0, "x_blok")
        katki = konvolusyon(parca, h, "vektor").degerler
        toplam[bas : bas + katki.size] += katki
        blok_sayisi += 1

    y = Sinyal(toplam, x.baslangic + h.baslangic, f"{x.ad}*{h.ad}")
    return BlokSonucu(y, blok, blok_sayisi, "toplama", blok_sayisi * blok * m)


def bindirme_saklama(
    x: Sinyal, h: Sinyal, blok_boyutu: int = VARSAYILAN_BLOK_BOYUTU
) -> BlokSonucu:
    """Bindirme-saklama (overlap-save) yöntemiyle konvolüsyon.

    Her blok, önceki bloktan ``M-1`` örnek taşınarak doldurulur; tam
    konvolüsyonun yalnızca geçerli (örtüşmeyen) kısmı alınır. Sonuçların
    kuyruğunu boşaltmak için girişin sonuna sıfır blokları eklenir.

    Args:
        x: Uzun giriş sinyali.
        h: Kısa dürtü yanıtı.
        blok_boyutu: Her bloğun yeni örnek sayısı (en az 1).

    Returns:
        Sonucu ve blok istatistiklerini içeren :class:`BlokSonucu`.

    Example:
        >>> x = Sinyal([1, 2, 3, 4], 0)
        >>> h = Sinyal([1, 1], 0)
        >>> bindirme_saklama(x, h, blok_boyutu=2).sinyal.degerler.tolist()
        [1.0, 3.0, 5.0, 7.0, 4.0]
    """
    _girdi_kontrol(x, h)
    blok = _blok_boyutu_dogrula(blok_boyutu)
    n, m = x.uzunluk, h.uzunluk
    toplam_uzunluk = n + m - 1
    tur = np.result_type(x.degerler.dtype, h.degerler.dtype)
    toplam = np.zeros(toplam_uzunluk, dtype=tur)

    blok_sayisi = 0
    # Son M-1 örneği boşaltmak için toplam uzunluğu kaplayacak kadar blok işle.
    for bas in range(0, toplam_uzunluk, blok):
        blok_veri = np.zeros(blok + m - 1, dtype=tur)
        # Her blok, önceki bloktan M-1 örnek taşır (ilk blokta bunlar sıfırdır).
        for konum in range(blok + m - 1):
            indeks = bas - (m - 1) + konum
            if 0 <= indeks < n:
                blok_veri[konum] = x.degerler[indeks]
        katki = konvolusyon(Sinyal(blok_veri, 0, "x_blok"), h, "vektor").degerler
        gecerli = katki[m - 1 : m - 1 + blok]
        son = min(bas + blok, toplam_uzunluk)
        toplam[bas:son] += gecerli[: son - bas]
        blok_sayisi += 1

    y = Sinyal(toplam, x.baslangic + h.baslangic, f"{x.ad}*{h.ad}")
    return BlokSonucu(y, blok, blok_sayisi, "saklama", blok_sayisi * blok * m)


def bloklu_konvolusyon(
    x: Sinyal,
    h: Sinyal,
    yontem: str = "toplama",
    blok_boyutu: int = VARSAYILAN_BLOK_BOYUTU,
) -> BlokSonucu:
    """Bloklu konvolüsyonu seçilen yöntemle çalıştırır.

    Args:
        x: Giriş sinyali.
        h: Dürtü yanıtı.
        yontem: ``"toplama"``/``"overlap-add"`` veya
            ``"saklama"``/``"overlap-save"``.
        blok_boyutu: Blok uzunluğu.

    Returns:
        :class:`BlokSonucu`; ``sinyal`` alanı doğrusal konvolüsyonla aynıdır.

    Raises:
        YontemHatasi: Yöntem adı tanınmıyorsa.

    Example:
        >>> x, h = Sinyal([1, 2, 3], 0), Sinyal([1, 1], 0)
        >>> bloklu_konvolusyon(x, h, "overlap-add", 2).sinyal.degerler.tolist()
        [1.0, 3.0, 5.0, 3.0]
    """
    anahtar = _yontem_dogrula(yontem)
    if anahtar == "saklama":
        return bindirme_saklama(x, h, blok_boyutu)
    return bindirme_toplama(x, h, blok_boyutu)
