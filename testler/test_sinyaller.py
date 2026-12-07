"""Hazır sinyal üreteçleri testleri."""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon import Sinyal
from konvolusyon import sinyaller as sg
from konvolusyon.hatalar import GecersizSinyalHatasi


def test_birim_darbe_varsayilan() -> None:
    x = sg.birim_darbe()
    assert x.uzunluk == 1
    assert x.baslangic == 0
    assert x.degerler.tolist() == [1.0]


def test_birim_darbe_konumlu() -> None:
    x = sg.birim_darbe(k=3, baslangic=0, uzunluk=6, genlik=2.0)
    assert x.uzunluk == 6
    assert x[3] == 2.0
    assert x.toplam == 2.0


def test_birim_darbe_destek_disi() -> None:
    x = sg.birim_darbe(k=10, baslangic=0, uzunluk=3)
    assert np.all(x.degerler == 0)


def test_birim_basamak() -> None:
    x = sg.birim_basamak(k=2, baslangic=0, uzunluk=5)
    assert x.degerler.tolist() == [0.0, 0.0, 1.0, 1.0, 1.0]


def test_birim_basamak_negatif_baslangic() -> None:
    x = sg.birim_basamak(k=0, baslangic=-2, uzunluk=4)
    assert x.degerler.tolist() == [0.0, 0.0, 1.0, 1.0]


def test_dikdortgen() -> None:
    x = sg.dikdortgen(baslangic=-1, uzunluk=4, genlik=3.0)
    assert x.baslangic == -1
    assert x.degerler.tolist() == [3.0, 3.0, 3.0, 3.0]


def test_ucgen() -> None:
    x = sg.ucgen(0, 5)
    assert x.degerler.tolist() == [0.0, 0.5, 1.0, 0.5, 0.0]


def test_ucgen_tek_ornek() -> None:
    x = sg.ucgen(0, 1, genlik=2.0)
    assert x.degerler.tolist() == [2.0]


def test_rampa() -> None:
    x = sg.rampa(baslangic=2, uzunluk=3, egim=2.0)
    assert x.degerler.tolist() == [0.0, 2.0, 4.0]


def test_parcali_dogrusal() -> None:
    x = sg.parcali_dogrusal([(0, 0.0), (2, 2.0), (4, 0.0)])
    assert x.baslangic == 0
    assert x.uzunluk == 5
    assert x.degerler.tolist() == [0.0, 1.0, 2.0, 1.0, 0.0]


def test_parcali_dogrusal_destek_disi_sifir() -> None:
    x = sg.parcali_dogrusal([(0, 1.0), (2, 1.0)], baslangic=-1, uzunluk=5)
    assert x.degerler.tolist() == [0.0, 1.0, 1.0, 1.0, 0.0]


def test_parcali_dogrusal_az_nokta() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.parcali_dogrusal([(0, 1.0)])


def test_ustel() -> None:
    x = sg.ustel(0.5, 0, 4)
    assert x.degerler.tolist() == [1.0, 0.5, 0.25, 0.125]


def test_ustel_negatif_taban() -> None:
    x = sg.ustel(-0.5, 0, 4)
    assert x.degerler.tolist() == [1.0, -0.5, 0.25, -0.125]


def test_karmasik_ustel_birim_genlik() -> None:
    x = sg.karmasik_ustel(np.pi / 3, 0, 7)
    assert np.iscomplexobj(x.degerler)
    np.testing.assert_allclose(np.abs(x.degerler), 1.0, atol=1e-12)


def test_sinus_kosinus() -> None:
    x = sg.sinus(genlik=2.0, frekans=0.25, baslangic=0, uzunluk=5)
    beklenen = 2.0 * np.sin(2 * np.pi * 0.25 * np.arange(5))
    np.testing.assert_allclose(x.degerler, beklenen, atol=1e-12)
    c = sg.kosinus(genlik=2.0, frekans=0.25, baslangic=0, uzunluk=5)
    np.testing.assert_allclose(
        c.degerler, 2.0 * np.cos(2 * np.pi * 0.25 * np.arange(5)), atol=1e-12
    )


def test_sonumlu_sinus_zarf() -> None:
    x = sg.sonumlu_sinus(genlik=1.0, frekans=0.1, sonum=0.1, baslangic=0, uzunluk=20)
    tepe = np.max(np.abs(x.degerler))
    assert tepe <= 1.0 + 1e-12
    assert abs(x[0]) < 1e-12


def test_kare_dalga() -> None:
    x = sg.kare_dalga(genlik=2.0, frekans=0.25, baslangic=0, uzunluk=8)
    assert set(np.unique(x.degerler)) <= {-2.0, 2.0}


def test_testere_disi_araligi() -> None:
    x = sg.testere_disi(genlik=3.0, frekans=0.1, baslangic=0, uzunluk=20)
    assert np.all(x.degerler >= -3.0 - 1e-12)
    assert np.all(x.degerler <= 3.0 + 1e-12)


def test_darbe_katarı() -> None:
    x = sg.darbe_katarı(periyot=3, baslangic=0, uzunluk=7, genlik=2.0)
    assert x.degerler.tolist() == [2.0, 0.0, 0.0, 2.0, 0.0, 0.0, 2.0]


def test_darbe_katarı_gecersiz_periyot() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.darbe_katarı(periyot=0)


def test_gauss() -> None:
    x = sg.gauss(ortalama=0.0, standart_sapma=1.0, baslangic=-5, uzunluk=11)
    assert x[0] == pytest.approx(1.0)
    assert np.argmax(x.degerler) == 5


def test_gauss_gecersiz_std() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.gauss(standart_sapma=0.0)


def test_sinc() -> None:
    x = sg.sinc(kesim=1.0, baslangic=-3, uzunluk=7)
    assert x[0] == pytest.approx(1.0)
    assert abs(x[1]) < 1e-12


@pytest.mark.parametrize("uretici", [sg.hamming, sg.hanning, sg.blackman])
def test_pencereler(uretici: object) -> None:
    x = uretici(0, 21)  # type: ignore[operator]
    assert x.uzunluk == 21
    assert x.degerler[0] == pytest.approx(x.degerler[-1])
    assert np.max(x.degerler) <= 1.0 + 1e-12


def test_rastgele_uniform_tohumlu() -> None:
    a = sg.rastgele_uniform(0, 10, tohum=42)
    b = sg.rastgele_uniform(0, 10, tohum=42)
    c = sg.rastgele_uniform(0, 10, tohum=43)
    np.testing.assert_array_equal(a.degerler, b.degerler)
    assert not np.array_equal(a.degerler, c.degerler)
    assert np.all(a.degerler >= -1.0)
    assert np.all(a.degerler <= 1.0)


def test_rastgele_gauss_tohumlu() -> None:
    a = sg.rastgele_gauss(0, 100, ortalama=5.0, standart_sapma=2.0, tohum=1)
    b = sg.rastgele_gauss(0, 100, ortalama=5.0, standart_sapma=2.0, tohum=1)
    np.testing.assert_array_equal(a.degerler, b.degerler)
    assert abs(np.mean(a.degerler) - 5.0) < 1.0


def test_rastgele_gauss_gecersiz_std() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.rastgele_gauss(standart_sapma=-1.0)


def test_kullanici_tanimli() -> None:
    x = sg.kullanici_tanimli([1, 2, 3], baslangic=-2, ad="elle")
    assert isinstance(x, Sinyal)
    assert x.baslangic == -2
    assert x.ad == "elle"


def test_ifadeden() -> None:
    x = sg.ifadeden("0.5**n * (n >= 0)", baslangic=0, uzunluk=5)
    np.testing.assert_allclose(x.degerler, [1.0, 0.5, 0.25, 0.125, 0.0625])


def test_gecersiz_uzunluk() -> None:
    for uretici in (sg.dikdortgen, sg.rampa, sg.sinus):
        with pytest.raises(GecersizSinyalHatasi):
            uretici(uzunluk=0)


def test_zaman_parametreleri_gecersiz_tur() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.dikdortgen(baslangic=1.5)  # type: ignore[arg-type]
    with pytest.raises(GecersizSinyalHatasi):
        sg.dikdortgen(uzunluk="3")  # type: ignore[arg-type]


def test_birim_darbe_negatif_k_varsayilan_destek() -> None:
    x = sg.birim_darbe(k=-5)
    assert x.baslangic == -5
    assert x.degerler.tolist() == [1.0]


def test_birim_darbe_ve_basamak_gecersiz_konum() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.birim_darbe(k=1.5)  # type: ignore[arg-type]
    with pytest.raises(GecersizSinyalHatasi):
        sg.birim_basamak(k=True)


def test_darbe_katarı_gecersiz_tur() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        sg.darbe_katarı(periyot=2.5)  # type: ignore[arg-type]
