"""Dosya G/Ç modülünün testleri."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from konvolusyon.dosya_io import (
    oturum_json_oku,
    oturum_json_yaz,
    sinyal_csv_oku,
    sinyal_csv_yaz,
    sinyal_json_oku,
    sinyal_json_yaz,
    sinyal_oku,
)
from konvolusyon.hatalar import DosyaHatasi
from konvolusyon.sinyal import Sinyal


def test_csv_gidis_donus_gercek(tmp_path: Path) -> None:
    x = Sinyal([1.0, -2.5, 3.25], -1, "x")
    yol = tmp_path / "x.csv"
    sinyal_csv_yaz(x, yol)
    okunan = sinyal_csv_oku(yol)
    assert okunan.baslangic == -1
    assert okunan.uzunluk == 3
    np.testing.assert_allclose(okunan.degerler, x.degerler)
    assert okunan.ad == "x"


def test_csv_tek_sutun_baslangic(tmp_path: Path) -> None:
    yol = tmp_path / "tek.csv"
    yol.write_text("1\n2\n3\n", encoding="utf-8")
    okunan = sinyal_csv_oku(yol, baslangic=4)
    assert okunan.baslangic == 4
    assert okunan.degerler.tolist() == [1.0, 2.0, 3.0]


def test_csv_baslik_ve_bosluk(tmp_path: Path) -> None:
    yol = tmp_path / "baslik.csv"
    yol.write_text("# yorum\nn,deger\n0 1\n1 2\n", encoding="utf-8")
    okunan = sinyal_csv_oku(yol)
    assert okunan.degerler.tolist() == [1.0, 2.0]


def test_csv_noktali_virgul_ondalik_virgul(tmp_path: Path) -> None:
    yol = tmp_path / "ondalik.csv"
    yol.write_text("0;1,5\n1;2,5\n", encoding="utf-8")
    okunan = sinyal_csv_oku(yol)
    assert okunan.degerler.tolist() == [1.5, 2.5]


def test_csv_karmasik(tmp_path: Path) -> None:
    x = Sinyal(np.array([1 + 2j, 3 - 4j]), 0)
    yol = tmp_path / "karmasik.csv"
    sinyal_csv_yaz(x, yol)
    okunan = sinyal_csv_oku(yol)
    np.testing.assert_allclose(okunan.degerler, x.degerler)


def test_csv_ardisik_olmayan_indeks_sifirla_doldurulur(tmp_path: Path) -> None:
    yol = tmp_path / "bosluk.csv"
    yol.write_text("0,1\n2,3\n", encoding="utf-8")
    okunan = sinyal_csv_oku(yol)
    assert okunan.baslangic == 0
    assert okunan.degerler.tolist() == [1.0, 0.0, 3.0]


def test_csv_yinelenen_indeks_hata(tmp_path: Path) -> None:
    yol = tmp_path / "tekrar.csv"
    yol.write_text("0,1\n0,2\n", encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_csv_oku(yol)


def test_csv_sayisal_olmayan_deger_hata(tmp_path: Path) -> None:
    yol = tmp_path / "bozuk.csv"
    yol.write_text("0,abc\n", encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_csv_oku(yol)


def test_csv_bos_dosya_hata(tmp_path: Path) -> None:
    yol = tmp_path / "bos.csv"
    yol.write_text("", encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_csv_oku(yol)


def test_csv_yalniz_baslik_hata(tmp_path: Path) -> None:
    yol = tmp_path / "basliksiz.csv"
    yol.write_text("n,deger\n", encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_csv_oku(yol)


def test_csv_olmayan_dosya_hata(tmp_path: Path) -> None:
    with pytest.raises(DosyaHatasi):
        sinyal_csv_oku(tmp_path / "yok.csv")


def test_json_gidis_donus(tmp_path: Path) -> None:
    x = Sinyal([0.5, 1.5, -2.0], 3, "x")
    yol = tmp_path / "x.json"
    sinyal_json_yaz(x, yol)
    okunan = sinyal_json_oku(yol)
    assert okunan.baslangic == 3
    np.testing.assert_allclose(okunan.degerler, x.degerler)
    assert okunan.ad == "x"


def test_json_karmasik_gidis_donus(tmp_path: Path) -> None:
    x = Sinyal(np.array([1 + 2j, -3j]), -2, "x")
    yol = tmp_path / "karmasik.json"
    sinyal_json_yaz(x, yol)
    okunan = sinyal_json_oku(yol)
    np.testing.assert_allclose(okunan.degerler, x.degerler)


def test_json_bozuk_hata(tmp_path: Path) -> None:
    yol = tmp_path / "bozuk.json"
    yol.write_text("{bozuk", encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_json_oku(yol)


def test_json_degerler_yok_hata(tmp_path: Path) -> None:
    yol = tmp_path / "eksik.json"
    yol.write_text(json.dumps({"baslangic": 0}), encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_json_oku(yol)


def test_json_gecersiz_veri_hata(tmp_path: Path) -> None:
    yol = tmp_path / "gecersiz.json"
    yol.write_text(json.dumps({"degerler": [1, "abc"]}), encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_json_oku(yol)


def test_json_nan_hata(tmp_path: Path) -> None:
    yol = tmp_path / "nan.json"
    yol.write_text(json.dumps({"degerler": [1, None]}), encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_json_oku(yol)


def test_oturum_gidis_donus(tmp_path: Path) -> None:
    x = Sinyal([1.0, 2.0], 0, "x")
    h = Sinyal([1.0, -1.0], 1, "h")
    y = Sinyal([1.0, 1.0, -2.0], 1, "y")
    yol = tmp_path / "oturum.json"
    oturum_json_yaz(x, h, y, yol)
    veri = oturum_json_oku(yol)
    assert set(veri) == {"x", "h", "y"}
    np.testing.assert_allclose(veri["y"].degerler, y.degerler)


def test_oturum_ysiz(tmp_path: Path) -> None:
    yol = tmp_path / "oturum2.json"
    oturum_json_yaz(Sinyal([1.0]), Sinyal([2.0]), None, yol)
    veri = oturum_json_oku(yol)
    assert set(veri) == {"x", "h"}


def test_oturum_eksik_sinyal_hata(tmp_path: Path) -> None:
    yol = tmp_path / "eksik_oturum.json"
    yol.write_text(json.dumps({"x": {"degerler": [1]}}), encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        oturum_json_oku(yol)


def test_sinyal_oku_uzantiya_gore(tmp_path: Path) -> None:
    x = Sinyal([1.0, 2.0], 0)
    csv_yol = tmp_path / "a.csv"
    json_yol = tmp_path / "a.json"
    sinyal_csv_yaz(x, csv_yol)
    sinyal_json_yaz(x, json_yol)
    np.testing.assert_allclose(sinyal_oku(csv_yol).degerler, x.degerler)
    np.testing.assert_allclose(sinyal_oku(json_yol).degerler, x.degerler)


def test_txt_tab_ayirici(tmp_path: Path) -> None:
    x = Sinyal([1.0, 2.0], 2)
    yol = tmp_path / "x.txt"
    sinyal_csv_yaz(x, yol, ayirici="\t")
    okunan = sinyal_csv_oku(yol)
    assert okunan.baslangic == 2
    np.testing.assert_allclose(okunan.degerler, x.degerler)
