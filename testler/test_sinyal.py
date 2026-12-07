"""Sinyal veri modeli testleri."""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon import Sinyal
from konvolusyon.hatalar import GecersizSinyalHatasi


def test_temel_ozellikler() -> None:
    x = Sinyal([1, 2, 3], baslangic=-1, ad="x")
    assert x.uzunluk == 3
    assert x.baslangic == -1
    assert x.bitis == 1
    assert x.indisler.tolist() == [-1, 0, 1]
    assert x.ad == "x"
    assert len(x) == 3
    assert x.degerler.dtype == np.float64


def test_karmasik_tur_korunur() -> None:
    x = Sinyal([1 + 2j, 3 - 1j])
    assert x.degerler.dtype == np.complex128


def test_varsayilan_degerler() -> None:
    x = Sinyal([0, 1])
    assert x.baslangic == 0
    assert x.ad == "sinyal"


@pytest.mark.parametrize(
    "degerler",
    [[], np.array([]), [[1, 2]], np.zeros((2, 2))],
)
def test_gecersiz_boyut(degerler: object) -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal(degerler)  # type: ignore[arg-type]


@pytest.mark.parametrize("deger", [np.nan, np.inf, -np.inf, complex(np.nan, 0)])
def test_nan_ve_sonsuz_reddedilir(deger: complex) -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal([1.0, deger])


def test_metin_reddedilir() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal(["a", "b"])  # type: ignore[list-item]


def test_gecersiz_baslangic() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal([1, 2], baslangic=1.5)  # type: ignore[arg-type]
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal([1, 2], baslangic=True)


def test_gecersiz_ad() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal([1, 2], ad=5)  # type: ignore[arg-type]


def test_degerler_salt_okunur() -> None:
    x = Sinyal([1, 2, 3])
    with pytest.raises(ValueError):
        x.degerler[0] = 99


def test_indeksleme_ve_destek_disi() -> None:
    x = Sinyal([10, 20, 30], baslangic=2)
    assert x[2] == 10
    assert x[4] == 30
    assert x[0] == 0.0
    assert x[100] == 0.0
    assert x[-5] == 0.0


def test_indeksleme_tamsayi_olmali() -> None:
    x = Sinyal([1, 2])
    with pytest.raises(TypeError):
        x[1.0]  # type: ignore[index]
    with pytest.raises(TypeError):
        x[True]  # type: ignore[index]


def test_enerji_toplam_maksimum() -> None:
    x = Sinyal([1, -3, 2], baslangic=0)
    assert x.enerji == pytest.approx(14.0)
    assert x.toplam == pytest.approx(0.0)
    deger, konum = x.maksimum
    assert deger == -3.0
    assert konum == 1


def test_maksimum_karmasik() -> None:
    x = Sinyal([1 + 2j, 3 + 0j, 2 + 5j])
    deger, konum = x.maksimum
    assert deger == 2 + 5j
    assert konum == 2


def test_topla_ortak_eksen() -> None:
    a = Sinyal([1, 2], baslangic=0)
    b = Sinyal([10], baslangic=-1)
    y = a.topla(b)
    assert y.baslangic == -1
    assert y.bitis == 1
    assert y.degerler.tolist() == [10.0, 1.0, 2.0]


def test_topla_karmasik() -> None:
    a = Sinyal([1 + 1j, 2])
    b = Sinyal([1j], baslangic=1)
    y = a.topla(b)
    assert y.degerler.tolist() == [1 + 1j, 2 + 1j]


def test_cikar() -> None:
    a = Sinyal([5, 5], baslangic=0)
    b = Sinyal([2, 3], baslangic=1)
    y = a.cikar(b)
    assert y.baslangic == 0
    assert y.degerler.tolist() == [5.0, 3.0, -3.0]


def test_olcekle() -> None:
    x = Sinyal([1, -2], baslangic=3)
    y = x.olcekle(2.5)
    assert y.degerler.tolist() == [2.5, -5.0]
    assert y.baslangic == 3
    assert "2.5" in y.ad


def test_olcekle_gecersiz() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal([1]).olcekle("2")  # type: ignore[arg-type]


def test_kaydir_pozitif_negatif() -> None:
    x = Sinyal([1, 2, 3], baslangic=0)
    assert x.kaydir(2).baslangic == 2
    assert x.kaydir(2).degerler.tolist() == [1.0, 2.0, 3.0]
    assert x.kaydir(-3).baslangic == -3
    with pytest.raises(GecersizSinyalHatasi):
        x.kaydir(1.2)  # type: ignore[arg-type]


def test_ters_cevir() -> None:
    x = Sinyal([1, 2, 3], baslangic=-1)
    y = x.ters_cevir()
    assert y.baslangic == -1
    assert y.bitis == 1
    assert y.degerler.tolist() == [3.0, 2.0, 1.0]
    assert y[-1] == 3.0
    assert y[1] == 1.0


def test_sifir_dolgu() -> None:
    x = Sinyal([1, 2], baslangic=0)
    y = x.sifir_dolgu(-2, 3)
    assert y.baslangic == -2
    assert y.bitis == 3
    assert y.degerler.tolist() == [0.0, 0.0, 1.0, 2.0, 0.0, 0.0]


def test_sifir_dolgu_destek_disi_reddedilir() -> None:
    x = Sinyal([1, 2], baslangic=0)
    with pytest.raises(GecersizSinyalHatasi):
        x.sifir_dolgu(1, 3)
    with pytest.raises(GecersizSinyalHatasi):
        x.sifir_dolgu(-1, 0)


def test_kirp() -> None:
    x = Sinyal([0.0, 0.0, 1.0, 2.0, 0.0], baslangic=-2)
    y = x.kirp()
    assert y.baslangic == 0
    assert y.degerler.tolist() == [1.0, 2.0]


def test_kirp_tamamen_sifir() -> None:
    x = Sinyal([0.0, 0.0], baslangic=5)
    y = x.kirp()
    assert y.uzunluk == 1
    assert y.baslangic == 5
    assert y.degerler.tolist() == [0.0]


def test_kirp_negatif_tolerans() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        Sinyal([1.0]).kirp(-1e-9)


def test_esit() -> None:
    a = Sinyal([1, 2, 3], baslangic=-1)
    b = Sinyal([1, 2, 3], baslangic=-1)
    c = Sinyal([1, 2, 3], baslangic=0)
    assert a.esit(b)
    assert not a.esit(c)
    assert not a.esit("x")  # type: ignore[arg-type]


def test_esit_tolerans() -> None:
    a = Sinyal([1.0])
    b = Sinyal([1.0 + 1e-12])
    assert a.esit(b)
    assert not a.esit(b, tolerans=1e-15)


def test_islem_yanlis_tur() -> None:
    x = Sinyal([1.0])
    with pytest.raises(GecersizSinyalHatasi):
        x.topla("x")  # type: ignore[arg-type]
    with pytest.raises(GecersizSinyalHatasi):
        x.cikar(5)  # type: ignore[arg-type]


def test_sifir_dolgu_gecersiz_tur() -> None:
    x = Sinyal([1.0])
    with pytest.raises(GecersizSinyalHatasi):
        x.sifir_dolgu("0", 1)  # type: ignore[arg-type]
    with pytest.raises(GecersizSinyalHatasi):
        x.sifir_dolgu(0, "1")  # type: ignore[arg-type]


def test_temsil() -> None:
    x = Sinyal([1, 2], baslangic=3, ad="h")
    metin = repr(x)
    assert "baslangic=3" in metin
    assert "uzunluk=2" in metin
    assert "h" in metin
