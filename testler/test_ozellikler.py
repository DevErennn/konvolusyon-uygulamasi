"""Konvolüsyon özelliklerinin doğrulama testleri."""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon import Sinyal
from konvolusyon.hatalar import GecersizSinyalHatasi
from konvolusyon.ozellikler import (
    KANITLAR,
    birim_darbe_ozdesligi,
    birlesme,
    dagilma,
    degisme,
    destek_kaymasi,
    dogrusallik,
    enerji_young,
    hepsini_dogrula,
    kaydirma,
    maksimum_fark,
    toplam_kurali,
    uzunluk_kurali,
    zamanla_degismezlik,
)


def _rastgele(tohum: int, n: int = 12, m: int = 9, bas: int = -3) -> tuple[Sinyal, Sinyal]:
    rng = np.random.default_rng(tohum)
    return (
        Sinyal(rng.normal(size=n), bas, "x"),
        Sinyal(rng.normal(size=m), bas + 1, "h"),
    )


@pytest.mark.parametrize("tohum", [0, 1, 7, 42, 2026])
def test_degisme(tohum: int) -> None:
    x, h = _rastgele(tohum)
    sonuc = degisme(x, h)
    assert sonuc.gecti
    assert sonuc.maksimum_fark <= 1e-9
    assert "a_baslangic" in sonuc.ayrinti


@pytest.mark.parametrize("tohum", [3, 11])
def test_birlesme(tohum: int) -> None:
    x, h = _rastgele(tohum)
    g = x.kaydir(1).olcekle(0.5)
    assert birlesme(x, h, g).gecti


def test_dagilma() -> None:
    x, h = _rastgele(5)
    h2 = h.ters_cevir().olcekle(2.0)
    assert dagilma(x, h, h2).gecti


@pytest.mark.parametrize("baslangic", [-4, 0, 3])
def test_birim_darbe_ozdesligi(baslangic: int) -> None:
    x = Sinyal([1.0, -2.0, 3.5], baslangic)
    sonuc = birim_darbe_ozdesligi(x)
    assert sonuc.gecti
    assert sonuc.maksimum_fark == 0.0


@pytest.mark.parametrize("k", [-3, 0, 1, 4])
def test_kaydirma(k: int) -> None:
    x = Sinyal([1.0, 2.0, 3.0], -1)
    sonuc = kaydirma(x, k)
    assert sonuc.gecti
    assert sonuc.ayrinti["a_baslangic"] == -1 + k


def test_dogrusallik() -> None:
    x1, h = _rastgele(9)
    x2 = x1.ters_cevir().olcekle(0.25)
    assert dogrusallik(x1, x2, h, a=2.0, b=-0.5).gecti


def test_zamanla_degismezlik() -> None:
    x, h = _rastgele(13)
    assert zamanla_degismezlik(x, h, k=3).gecti


def test_toplam_kurali() -> None:
    x, h = _rastgele(17)
    sonuc = toplam_kurali(x, h)
    assert sonuc.gecti
    assert sonuc.ayrinti["bagil_fark"] <= 1e-12


def test_uzunluk_ve_destek_kurali() -> None:
    x = Sinyal([1.0, 2.0], -5)
    h = Sinyal([1.0, 1.0, 1.0], 3)
    uzunluk = uzunluk_kurali(x, h)
    destek = destek_kaymasi(x, h)
    assert uzunluk.gecti and uzunluk.maksimum_fark == 0.0
    assert destek.gecti
    assert destek.ayrinti["y_baslangic"] == -2
    assert destek.ayrinti["y_bitis"] == 1


def test_enerji_young() -> None:
    x, h = _rastgele(21)
    sonuc = enerji_young(x, h)
    assert sonuc.gecti
    assert not sonuc.ayrinti["asildi"]


def test_sonuc_uclu_olarak_ayristirilir() -> None:
    x, h = _rastgele(2)
    gecti, fark, ayrinti = degisme(x, h)
    assert isinstance(gecti, bool)
    assert isinstance(fark, float)
    assert isinstance(ayrinti, dict)


def test_hepsini_dogrula_tumu_gecer() -> None:
    x, h = _rastgele(99)
    sonuclar = hepsini_dogrula(x, h)
    assert [ad for ad, _ in sonuclar] == list(KANITLAR)
    assert all(sonuc.gecti for _, sonuc in sonuclar)


def test_kanitlar_dolu_ve_turkce() -> None:
    assert set(KANITLAR) == {
        "değişme",
        "birleşme",
        "dağılma",
        "birim darbe özdeşliği",
        "kaydırma",
        "doğrusallık",
        "zamanla değişmezlik",
        "toplam kuralı",
        "uzunluk kuralı",
        "destek kayması",
        "enerji (Young) eşitsizliği",
    }
    assert all(len(metin) > 20 for metin in KANITLAR.values())


def test_maksimum_fark_destek_uyusmaz() -> None:
    a = Sinyal([1.0, 2.0], 0)
    b = Sinyal([1.0, 2.0], 1)
    fark, ayrinti = maksimum_fark(a, b)
    assert fark == float("inf")
    assert ayrinti["neden"] == "destek uyuşmuyor"


def test_maksimum_fark_yanlis_tur() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        maksimum_fark(Sinyal([1.0]), "x")  # type: ignore[arg-type]


def test_karmasik_sinyallerde_ozellikler() -> None:
    rng = np.random.default_rng(4)
    x = Sinyal(rng.normal(size=6) + 1j * rng.normal(size=6), -1)
    h = Sinyal(rng.normal(size=5) + 1j * rng.normal(size=5), 2)
    assert degisme(x, h).gecti
    assert uzunluk_kurali(x, h).gecti
    assert destek_kaymasi(x, h).gecti


def test_buyuk_sinyallerde_fft_yolu() -> None:
    rng = np.random.default_rng(8)
    x = Sinyal(rng.normal(size=400), 0)
    h = Sinyal(rng.normal(size=400), 0)
    sonuc = degisme(x, h)
    assert sonuc.gecti
    assert sonuc.maksimum_fark < 1e-9
