"""Girdi ayrıştırma testleri."""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon import Sinyal, metinden_sinyal, sayi_listesi_ayristir
from konvolusyon.hatalar import GirdiAyristirmaHatasi


def test_virgul_ayirici() -> None:
    dizi, bas = sayi_listesi_ayristir("1, 2, 3")
    np.testing.assert_array_equal(dizi, [1, 2, 3])
    assert bas == 0


def test_noktali_virgul_ve_bosluk() -> None:
    np.testing.assert_array_equal(sayi_listesi_ayristir("1;2;3")[0], [1, 2, 3])
    np.testing.assert_array_equal(sayi_listesi_ayristir("1 2\t3")[0], [1, 2, 3])
    np.testing.assert_array_equal(sayi_listesi_ayristir("1\n2\n3")[0], [1, 2, 3])


def test_ondalik_nokta() -> None:
    dizi, _ = sayi_listesi_ayristir("1.5, -2.25, .5")
    np.testing.assert_array_equal(dizi, [1.5, -2.25, 0.5])


def test_ondalik_virgul_noktali_virgulla() -> None:
    dizi, _ = sayi_listesi_ayristir("1,5; 2,5; -0,25")
    np.testing.assert_array_equal(dizi, [1.5, 2.5, -0.25])


def test_ondalik_virgul_boslukla() -> None:
    dizi, _ = sayi_listesi_ayristir("1,5 2,5")
    np.testing.assert_array_equal(dizi, [1.5, 2.5])


def test_ondalik_virgul_satir_sonuyla() -> None:
    dizi, _ = sayi_listesi_ayristir("1,5\n2,5")
    np.testing.assert_array_equal(dizi, [1.5, 2.5])


def test_tek_virgul_belirsizligi_liste_kabul_edilir() -> None:
    dizi, _ = sayi_listesi_ayristir("1,5")
    np.testing.assert_array_equal(dizi, [1.0, 5.0])


def test_virgulden_sonra_bosluk_liste() -> None:
    dizi, _ = sayi_listesi_ayristir("1, 2, 3")
    np.testing.assert_array_equal(dizi, [1.0, 2.0, 3.0])


def test_orijin_isareti() -> None:
    dizi, bas = sayi_listesi_ayristir("{1, 2, [3], 2, 1}")
    np.testing.assert_array_equal(dizi, [1, 2, 3, 2, 1])
    assert bas == -2


def test_orijin_basta_ve_sonda() -> None:
    dizi, bas = sayi_listesi_ayristir("[3]")
    np.testing.assert_array_equal(dizi, [3])
    assert bas == 0
    _, bas2 = sayi_listesi_ayristir("{1, 2, 3, [4]}")
    assert bas2 == -3


def test_orijin_negatif_deger() -> None:
    dizi, bas = sayi_listesi_ayristir("[-1] 2")
    np.testing.assert_array_equal(dizi, [-1, 2])
    assert bas == 0


def test_suslu_parantezler() -> None:
    dizi, _ = sayi_listesi_ayristir("{1, 2, 3}")
    np.testing.assert_array_equal(dizi, [1, 2, 3])


def test_kesirler() -> None:
    dizi, _ = sayi_listesi_ayristir("1/3, -1/4, 2/2")
    np.testing.assert_allclose(dizi, [1 / 3, -0.25, 1.0])


def test_bilimsel_gosterim() -> None:
    dizi, _ = sayi_listesi_ayristir("1e-3, 2E2, -1.5e+1")
    np.testing.assert_allclose(dizi, [0.001, 200.0, -15.0])


def test_karmasik_sayilar() -> None:
    dizi, _ = sayi_listesi_ayristir("1+2j, 3-4j, 2j")
    assert np.iscomplexobj(dizi)
    np.testing.assert_allclose(dizi, [1 + 2j, 3 - 4j, 2j])


def test_baslangic_parametresi() -> None:
    dizi, bas = sayi_listesi_ayristir("1, 2", baslangic=-5)
    np.testing.assert_array_equal(dizi, [1, 2])
    assert bas == -5


def test_orijin_baslangici_ezer() -> None:
    _, bas = sayi_listesi_ayristir("{1, [2], 3}", baslangic=10)
    assert bas == -1


@pytest.mark.parametrize(
    "metin",
    [
        "",
        "   ",
        "abc",
        "1, abc",
        "1/0",
        "1/2/3",
        "nan",
        "inf",
        "-inf",
        "{1, 2",
        "1, 2}",
        "{}",
        "[]",
        "[1][2]",
        "[1",
        "1]",
        "1..2",
        "1e",
        "--1",
        "1,,abc",
    ],
)
def test_gecersiz_girdiler(metin: str) -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir(metin)


def test_hata_mesaji_konum_ve_neden_icerir() -> None:
    with pytest.raises(GirdiAyristirmaHatasi, match="2\\. değer 'abc'"):
        sayi_listesi_ayristir("1, abc")


def test_uzunluk_siniri() -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir("1, 2, 3", maks_uzunluk=2)


def test_metin_olmali() -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir(123)  # type: ignore[arg-type]


def test_gecersiz_baslangic_ve_maks() -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir("1", baslangic=1.5)  # type: ignore[arg-type]
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir("1", maks_uzunluk=0)


def test_metinden_sinyal() -> None:
    x = metinden_sinyal("1, 2, 3", baslangic=-1, ad="x")
    assert isinstance(x, Sinyal)
    assert x.baslangic == -1
    assert x.ad == "x"
    assert x.degerler.tolist() == [1.0, 2.0, 3.0]


def test_metinden_sinyal_orijin() -> None:
    x = metinden_sinyal("{1, 2, [3], 4}")
    assert x.baslangic == -2
    assert x.indisler.tolist() == [-2, -1, 0, 1]


def test_virgul_ondalik_karisik_belirsizlik() -> None:
    dizi, _ = sayi_listesi_ayristir("1,5, 2")
    np.testing.assert_array_equal(dizi, [1.0, 5.0, 2.0])


def test_gecersiz_karmasik_belirtec() -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir("1+2jj")


def test_sonsuz_karmasik_reddedilir() -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir("1e999j")


def test_orijin_icinde_ayirici_reddedilir() -> None:
    with pytest.raises(GirdiAyristirmaHatasi):
        sayi_listesi_ayristir("[1, 2]")


def test_orijin_ondalik_virgul() -> None:
    dizi, bas = sayi_listesi_ayristir("{1,5; [2,5]; 3,5}")
    np.testing.assert_allclose(dizi, [1.5, 2.5, 3.5])
    assert bas == -1
