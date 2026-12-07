"""Performans ölçüm yardımcılarının testleri."""

from __future__ import annotations

import pytest

from konvolusyon.hatalar import GecersizSinyalHatasi, YontemHatasi
from konvolusyon.performans import karsilastir, olc, ortam_bilgisi, tarama


def test_olc_alanlari_ve_tutarlilik() -> None:
    sonuc = olc("vektor", 12, 7, tekrar=3, tohum=5)
    for anahtar in (
        "yontem",
        "n",
        "m",
        "tekrar",
        "medyan_ms",
        "std_ms",
        "min_ms",
        "max_ms",
        "islem_sayisi",
        "sureler_ms",
    ):
        assert anahtar in sonuc
    assert sonuc["yontem"] == "vektor"
    assert sonuc["n"] == 12 and sonuc["m"] == 7
    assert sonuc["tekrar"] == 3
    assert len(sonuc["sureler_ms"]) == 3  # type: ignore[arg-type]
    assert sonuc["min_ms"] <= sonuc["medyan_ms"] <= sonuc["max_ms"]  # type: ignore[operator]
    assert sonuc["medyan_ms"] > 0.0
    assert sonuc["std_ms"] >= 0.0
    assert sonuc["islem_sayisi"] == 84


def test_tek_tekrar_std_sifir() -> None:
    sonuc = olc("fft", 8, 8, tekrar=1)
    assert sonuc["std_ms"] == 0.0
    assert sonuc["min_ms"] == sonuc["max_ms"]


def test_karsilastir_tum_yontemler() -> None:
    satirlar = karsilastir(8, 5, tekrar=1)
    assert len(satirlar) == 5
    assert {s["yontem"] for s in satirlar} == {
        "dogrudan",
        "vektor",
        "toeplitz",
        "dairesel",
        "fft",
    }


def test_tarama_uzunluklari() -> None:
    satirlar = tarama([4, 6, 8], tekrar=1, yontemler=("vektor", "fft"))
    assert len(satirlar) == 6
    assert {s["n"] for s in satirlar} == {4, 6, 8}


def test_ortam_bilgisi_alanlari() -> None:
    bilgi = ortam_bilgisi()
    assert set(bilgi) == {"platform", "python", "numpy", "islemci", "makine"}
    assert all(isinstance(deger, str) and deger for deger in bilgi.values())


@pytest.mark.parametrize(
    ("n", "m", "tekrar"),
    [(0, 5, 1), (5, 0, 1), (5, 5, 0), (-1, 5, 1), (5, 5, -2)],
)
def test_gecersiz_boyutlar(n: int, m: int, tekrar: int) -> None:
    with pytest.raises(GecersizSinyalHatasi):
        olc("vektor", n, m, tekrar=tekrar)


def test_gecersiz_tur() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        olc("vektor", 5.5, 5, tekrar=1)  # type: ignore[arg-type]
    with pytest.raises(GecersizSinyalHatasi):
        olc("vektor", 5, 5, tekrar=1.5)  # type: ignore[arg-type]


def test_bilinmeyen_yontem() -> None:
    with pytest.raises(YontemHatasi):
        olc("sihirli", 5, 5, tekrar=1)


def test_tarama_gecersiz() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        tarama([5], tekrar=0)
    with pytest.raises(GecersizSinyalHatasi):
        tarama([0], tekrar=1)
    with pytest.raises(GecersizSinyalHatasi):
        tarama([5.5], tekrar=1)  # type: ignore[list-item]
