"""Konvolüsyon yöntemlerinin doğruluk ve sınır durumu testleri.

``np.convolve`` yalnızca bu test dosyasında referans olarak kullanılır;
çalışma zamanı kodunda (``konvolusyon/``) bulunmaz.
"""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon import (
    Sinyal,
    dairesel_dolgu_yeterli,
    konvolusyon,
    konvolusyon_dairesel,
    konvolusyon_dogrudan,
    konvolusyon_fft,
)
from konvolusyon.hatalar import GecersizSinyalHatasi, YontemHatasi

YONTEM_ADLARI = ("dogrudan", "vektor", "toeplitz", "dairesel", "fft")


@pytest.mark.parametrize("yontem", YONTEM_ADLARI)
def test_rastgele_referans_200_cift(yontem: str) -> None:
    """Her yöntem, 200 rastgele çiftte ``np.convolve`` ile uyuşmalı."""
    rng = np.random.default_rng(20261128)
    for deneme in range(200):
        n = int(rng.integers(1, 201))
        m = int(rng.integers(1, 201))
        x = rng.normal(size=n)
        h = rng.normal(size=m)
        if deneme % 5 == 0:
            x = x + 1j * rng.normal(size=n)
        if deneme % 7 == 0:
            h = h + 1j * rng.normal(size=m)
        bas_x = int(rng.integers(-20, 21))
        bas_h = int(rng.integers(-20, 21))

        beklenen = np.convolve(x, h)
        sonuc = konvolusyon(Sinyal(x, bas_x), Sinyal(h, bas_h), yontem)

        assert sonuc.uzunluk == n + m - 1
        assert sonuc.baslangic == bas_x + bas_h
        tolerans = {"rtol": 1e-8, "atol": 1e-10} if yontem == "fft" else {
            "rtol": 1e-9,
            "atol": 1e-12,
        }
        np.testing.assert_allclose(
            sonuc.degerler,
            beklenen,
            rtol=float(tolerans["rtol"]),
            atol=float(tolerans["atol"]),
        )


def test_yontemler_kendi_aralarinda_tutarli() -> None:
    rng = np.random.default_rng(7)
    x = Sinyal(rng.normal(size=50), -3)
    h = Sinyal(rng.normal(size=37), 5)
    referans = konvolusyon_dogrudan(x, h)
    for ad in YONTEM_ADLARI[1:]:
        sonuc = konvolusyon(x, h, ad)
        assert sonuc.esit(referans, tolerans=1e-9)


def test_sonuc_uzunlugu_ve_zaman_ekseni() -> None:
    x = Sinyal([1, 2, 3], baslangic=-2)
    h = Sinyal([1, 1], baslangic=4)
    y = konvolusyon(x, h)
    assert y.uzunluk == 4
    assert y.baslangic == 2
    assert y.bitis == 5


def test_tek_elemanli_sinyaller() -> None:
    x = Sinyal([3.0], baslangic=-1)
    h = Sinyal([4.0], baslangic=2)
    for ad in YONTEM_ADLARI:
        y = konvolusyon(x, h, ad)
        assert y.uzunluk == 1
        assert y.baslangic == 1
        assert y.degerler.tolist() == [12.0]


def test_tamamen_sifir_sinyal() -> None:
    x = Sinyal([0.0, 0.0, 0.0])
    h = Sinyal([1.0, 2.0])
    for ad in YONTEM_ADLARI:
        y = konvolusyon(x, h, ad)
        assert y.uzunluk == 4
        assert np.all(y.degerler == 0)


def test_n1_m10000() -> None:
    x = Sinyal([2.0])
    h = Sinyal(np.arange(10000, dtype=float))
    for ad in ("dogrudan", "vektor", "toeplitz", "fft"):
        y = konvolusyon(x, h, ad)
        assert y.uzunluk == 10000
        np.testing.assert_allclose(y.degerler, 2.0 * h.degerler, rtol=1e-12, atol=1e-12)


def test_negatif_ve_karisik_baslangiclar() -> None:
    x = Sinyal([1, 2], baslangic=-5)
    h = Sinyal([1, 1, 1], baslangic=3)
    y = konvolusyon(x, h)
    assert y.baslangic == -2
    assert y.bitis == 1
    assert y.indisler.tolist() == [-2, -1, 0, 1]


def test_dikdortgen_dikdortgen_ucgen() -> None:
    x = Sinyal(np.ones(4))
    h = Sinyal(np.ones(4))
    beklenen = np.array([1, 2, 3, 4, 3, 2, 1], dtype=float)
    for ad in YONTEM_ADLARI:
        y = konvolusyon(x, h, ad)
        np.testing.assert_allclose(y.degerler, beklenen, atol=1e-12)


@pytest.mark.parametrize("a", [0.5, 0.9, -0.5])
def test_ustel_basamak_kapali_form(a: float) -> None:
    n = np.arange(30)
    x = Sinyal(a**n)
    h = Sinyal(np.ones(30))
    y = konvolusyon(x, h, "dogrudan")
    beklenen = (1.0 - a ** (n + 1)) / (1.0 - a)
    np.testing.assert_allclose(y.degerler[:30], beklenen, rtol=1e-12, atol=1e-12)


def test_a_bir_ozel_durumu() -> None:
    x = Sinyal(np.ones(30))
    h = Sinyal(np.ones(30))
    y = konvolusyon(x, h)
    np.testing.assert_allclose(y.degerler[:30], np.arange(1, 31), atol=1e-12)


def test_karmasik_sonuc_turu() -> None:
    x = Sinyal([1 + 1j, 2 - 1j])
    h = Sinyal([1j, 1])
    beklenen = np.convolve(x.degerler, h.degerler)
    for ad in YONTEM_ADLARI:
        y = konvolusyon(x, h, ad)
        assert np.iscomplexobj(y.degerler)
        np.testing.assert_allclose(y.degerler, beklenen, rtol=1e-9, atol=1e-12)


def test_dairesel_yeterli_dolgu_dogrusala_esit() -> None:
    rng = np.random.default_rng(11)
    x = Sinyal(rng.normal(size=6))
    h = Sinyal(rng.normal(size=4))
    dogrusal = konvolusyon_dogrudan(x, h)
    for L in (9, 10, 16):
        assert dairesel_dolgu_yeterli(x, h, L)
        y = konvolusyon_dairesel(x, h, L)
        assert y.uzunluk == L
        np.testing.assert_allclose(y.degerler[:9], dogrusal.degerler, atol=1e-12)
        np.testing.assert_allclose(y.degerler[9:], 0.0, atol=1e-12)


def test_dairesel_yetersiz_dolguda_aliasing() -> None:
    x = Sinyal([1.0, 1.0, 1.0])
    h = Sinyal([1.0, 1.0, 1.0])
    dogrusal = konvolusyon_dogrudan(x, h).degerler
    L = 4
    y = konvolusyon_dairesel(x, h, L)
    beklenen = np.array(
        [dogrusal[0] + dogrusal[4], dogrusal[1], dogrusal[2], dogrusal[3]]
    )
    assert not dairesel_dolgu_yeterli(x, h, L)
    np.testing.assert_allclose(y.degerler, beklenen)


def test_dairesel_gecersiz_L() -> None:
    x, h = Sinyal([1.0]), Sinyal([1.0])
    for L in (0, -1, 2.5, True):
        with pytest.raises(YontemHatasi):
            konvolusyon_dairesel(x, h, L)  # type: ignore[arg-type]


def test_fft_karmasik_ve_rfft_secenekleri() -> None:
    x = Sinyal([1.0, 2.0, 3.0])
    h = Sinyal([0.5, -1.0])
    beklenen = np.convolve(x.degerler, h.degerler)
    np.testing.assert_allclose(
        konvolusyon_fft(x, h, rfft=True).degerler, beklenen, atol=1e-12
    )
    np.testing.assert_allclose(
        konvolusyon_fft(x, h, rfft=False).degerler, beklenen, atol=1e-12
    )


def test_sarmalayici_aliaslar() -> None:
    x, h = Sinyal([1, 2]), Sinyal([1, 1])
    beklenen = [1.0, 3.0, 2.0]
    for ad in ("FFT", "doğrudan", "vektör", "circular", "auto"):
        y = konvolusyon(x, h, ad)
        np.testing.assert_allclose(y.degerler, beklenen, atol=1e-12)


def test_bilinmeyen_yontem() -> None:
    with pytest.raises(YontemHatasi):
        konvolusyon(Sinyal([1]), Sinyal([1]), "sihirli")
    with pytest.raises(YontemHatasi):
        konvolusyon(Sinyal([1]), Sinyal([1]), 5)  # type: ignore[call-overload]


def test_sinyal_olmayan_girdi() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        konvolusyon([1, 2], Sinyal([1]))  # type: ignore[call-overload]
    with pytest.raises(GecersizSinyalHatasi):
        konvolusyon(Sinyal([1]), np.array([1]))  # type: ignore[call-overload]


def test_olcum_doner() -> None:
    x, h = Sinyal(np.ones(20)), Sinyal(np.ones(10))
    y, olcum = konvolusyon(x, h, "vektor", olc=True)
    assert y.uzunluk == 29
    assert olcum.yontem == "vektor"
    assert olcum.n == 20
    assert olcum.m == 10
    assert olcum.sure_ms >= 0.0
    assert olcum.islem_sayisi == 200


def test_otomatik_secim() -> None:
    kucuk = konvolusyon(Sinyal([1, 2]), Sinyal([1]), "otomatik", olc=True)
    assert isinstance(kucuk, tuple)
    assert kucuk[1].yontem == "vektor"
    buyuk = konvolusyon(
        Sinyal(np.ones(100)), Sinyal(np.ones(100)), "otomatik", olc=True
    )
    assert isinstance(buyuk, tuple)
    assert buyuk[1].yontem == "fft"


def test_dairesel_olcum_islem_sayisi() -> None:
    _, olcum = konvolusyon(
        Sinyal([1, 2, 3]), Sinyal([1, 1]), "dairesel", olc=True
    )
    assert olcum.yontem == "dairesel"
    assert olcum.islem_sayisi == 16


def test_tasma_uyarisi_ve_hatasi() -> None:
    x = Sinyal([1e308])
    h = Sinyal([1e308])
    with pytest.warns(RuntimeWarning):
        with pytest.raises(GecersizSinyalHatasi):
            konvolusyon_dogrudan(x, h)


def test_alt_tasma_uyarisi() -> None:
    x = Sinyal([1e-300])
    h = Sinyal([1e-300])
    with pytest.warns(RuntimeWarning):
        y = konvolusyon(x, h, "vektor")
    assert y.degerler.tolist() == [0.0]


def test_uzunluk_kurali_rastgele() -> None:
    rng = np.random.default_rng(5)
    for _ in range(50):
        n, m = int(rng.integers(1, 30)), int(rng.integers(1, 30))
        y = konvolusyon(
            Sinyal(rng.normal(size=n), -2),
            Sinyal(rng.normal(size=m), 3),
            "vektor",
        )
        assert y.uzunluk == n + m - 1
        assert y.baslangic == 1
