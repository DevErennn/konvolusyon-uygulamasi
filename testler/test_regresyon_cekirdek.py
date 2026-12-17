"""Teslim öncesi incelemede bulunan çekirdek hatalarının regresyon testleri."""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pytest

from konvolusyon import Sinyal, konvolusyon
from konvolusyon import sinyaller as sg
from konvolusyon.dogrulama import sayi_listesi_ayristir
from konvolusyon.dosya_io import (
    sinyal_csv_oku,
    sinyal_csv_yaz,
    sinyal_json_oku,
    wav_oku,
)
from konvolusyon.hatalar import (
    DosyaHatasi,
    GecersizIfadeHatasi,
    GecersizSinyalHatasi,
    GirdiAyristirmaHatasi,
)
from konvolusyon.ifade import ifade_degerlendir
from konvolusyon.korelasyon import oz_korelasyon
from konvolusyon.sureklizaman import analitik_yakinlasma
from konvolusyon.yardimci import gunluk_ayarla, sayi_metni

N = np.arange(-2, 6)


# ----------------------------------------------------------------------
# İfadeler: karşılaştırmalar 0/1 sayısı gibi davranmalı
# ----------------------------------------------------------------------
def test_ifade_basamak_farki_dikdortgen_verir() -> None:
    """``u[n] - u[n-4]`` dört örneklik dikdörtgendir."""
    y = ifade_degerlendir("(n >= 0) - (n >= 4)", N)
    assert y.tolist() == [0, 0, 1, 1, 1, 1, 0, 0]


def test_ifade_basamak_toplami_veya_degil() -> None:
    y = ifade_degerlendir("(n >= 0) + (n >= 2)", N)
    assert y.tolist() == [0, 0, 1, 1, 2, 2, 2, 2]


def test_ifade_mantiksal_negatif() -> None:
    assert ifade_degerlendir("-(n >= 4)", N).tolist() == [0, 0, 0, 0, 0, 0, -1, -1]


@pytest.mark.parametrize("ifade", ["j > 1", "n > j", "sin(n, n)", "abs(n, n)", "where(n)"])
def test_ifade_gecersiz_cagrilar_temiz_hata_verir(ifade: str) -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir(ifade, N)


def test_ifade_sapka_isleci_yol_gosterir() -> None:
    with pytest.raises(GecersizIfadeHatasi, match=r"\*\*"):
        ifade_degerlendir("0.5^n", N)


# ----------------------------------------------------------------------
# Üreteçler
# ----------------------------------------------------------------------
@pytest.mark.parametrize("uretec", [sg.kare_dalga, sg.testere_disi])
@pytest.mark.parametrize("periyot", [2, 4, 5, 7, 8, 10, 12, 20, 50])
@pytest.mark.parametrize("baslangic", [0, -13])
def test_dalga_tam_periyodik(uretec, periyot: int, baslangic: int) -> None:
    x = uretec(frekans=1.0 / periyot, baslangic=baslangic, uzunluk=periyot * 20)
    satirlar = x.degerler.reshape(20, periyot)
    np.testing.assert_allclose(satirlar, np.tile(satirlar[0], (20, 1)), atol=1e-9)


def test_kare_dalga_yuzde_elli_doluluk() -> None:
    x = sg.kare_dalga(frekans=0.1, uzunluk=20)
    assert x.degerler.tolist() == ([1.0] * 5 + [-1.0] * 5) * 2


@pytest.mark.parametrize(
    "cagri",
    [
        lambda: sg.sinus(frekans=float("inf")),
        lambda: sg.kosinus(genlik=float("nan")),
        lambda: sg.kare_dalga(faz=float("inf")),
        lambda: sg.testere_disi(frekans=float("nan")),
        lambda: sg.sonumlu_sinus(sonum=-1e300),
        lambda: sg.ucgen(genlik=float("inf")),
        lambda: sg.rampa(egim=float("inf")),
        lambda: sg.sinc(merkez=float("inf")),
        lambda: sg.gauss(ortalama=float("nan")),
        lambda: sg.ustel(1e300),
        lambda: sg.rastgele_uniform(alt=2.0, ust=1.0),
        lambda: sg.rastgele_uniform(ust=float("inf")),
        lambda: sg.rastgele_uniform(tohum=-1),
        lambda: sg.rastgele_gauss(tohum=-1),
        lambda: sg.darbe_katarı(periyot=10**300),
        lambda: sg.dikdortgen(uzunluk=10**9),
        lambda: sg.dikdortgen(baslangic=10**20),
        lambda: Sinyal([1.0], 10**20),
    ],
)
def test_gecersiz_parametre_uyarisiz_temiz_hata(cagri) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(GecersizSinyalHatasi):
            cagri()


# ----------------------------------------------------------------------
# Metin ayrıştırma
# ----------------------------------------------------------------------
@pytest.mark.parametrize("metin", ["1,2,3 ,4", "1,2,3, 4", "1,2,\n3,4", "1 , 2 , 3 , 4"])
def test_virgule_bitisik_bosluk_listeyi_bozmaz(metin: str) -> None:
    assert sayi_listesi_ayristir(metin)[0].tolist() == [1, 2, 3, 4]


def test_orijin_oncesi_bosluk() -> None:
    dizi, bas = sayi_listesi_ayristir("{1,2 ,[3],4}")
    assert (dizi.tolist(), bas) == ([1, 2, 3, 4], -2)


def test_tipografik_eksi() -> None:
    assert sayi_listesi_ayristir("\u22121, \u20132")[0].tolist() == [-1, -2]


@pytest.mark.parametrize(
    ("metin", "ipucu"), [("1,2,3,4 5", "ayırıcı"), ("[1, 2, 3]", "n=0")]
)
def test_belirsiz_girdi_yol_gosterir(metin: str, ipucu: str) -> None:
    with pytest.raises(GirdiAyristirmaHatasi, match=ipucu):
        sayi_listesi_ayristir(metin)


# ----------------------------------------------------------------------
# Dosyalar
# ----------------------------------------------------------------------
@pytest.mark.parametrize("deger", [2.0, 1 / 3, 1234567.5, -1e-300, 1 - 2j, 1 / 3 + 1e-9j])
def test_sayi_metni_kayipsiz(deger: complex) -> None:
    assert complex(sayi_metni(deger)) == deger


def test_csv_gidis_donus_hassasiyet_kaybetmez(tmp_path: Path) -> None:
    x = Sinyal([1 / 3, 1234567.5, np.pi], -1)
    y = sinyal_csv_oku(sinyal_csv_yaz(x, tmp_path / "x.csv"))
    assert (y.degerler.tolist(), y.baslangic) == (x.degerler.tolist(), -1)


def test_csv_bom_ilk_satiri_dusurmez(tmp_path: Path) -> None:
    yol = tmp_path / "excel.csv"
    yol.write_text("0;1,5\n1;2", encoding="utf-8-sig")
    assert sinyal_csv_oku(yol).degerler.tolist() == [1.5, 2.0]


@pytest.mark.parametrize("metin", ["1 2 3 4", "1, 2, 3, 4", "1;2;3;4"])
def test_txt_tek_satir_deger_listesidir(tmp_path: Path, metin: str) -> None:
    yol = tmp_path / "x.txt"
    yol.write_text(metin, encoding="utf-8")
    assert sinyal_csv_oku(yol).degerler.tolist() == [1, 2, 3, 4]


@pytest.mark.parametrize(
    "metin", ["0,1,9\n1,2,9", "0,1\n1.7,2", "0,1\ninf,2", "0,1\n99999999999999,2"]
)
def test_csv_bozuk_indeks_temiz_hata(tmp_path: Path, metin: str) -> None:
    yol = tmp_path / "x.csv"
    yol.write_text(metin, encoding="utf-8")
    with pytest.raises(DosyaHatasi):
        sinyal_csv_oku(yol)


def test_bozuk_json_ve_bos_wav_temiz_hata(tmp_path: Path) -> None:
    kodlama = tmp_path / "a.json"
    kodlama.write_bytes('{"ad": "ğ"}'.encode("cp1254"))
    tasma = tmp_path / "b.json"
    tasma.write_text('{"degerler": [1], "baslangic": 1e999}', encoding="utf-8")
    for yol in (kodlama, tasma):
        with pytest.raises(DosyaHatasi):
            sinyal_json_oku(yol)
    ses = tmp_path / "bos.wav"
    ses.write_bytes(b"")
    with pytest.raises(DosyaHatasi):
        wav_oku(ses)


# ----------------------------------------------------------------------
# Diğer
# ----------------------------------------------------------------------
def test_karmasik_oz_korelasyon_enerjiyi_verir() -> None:
    x = Sinyal([1j, 2.0, 1 - 1j], -1)
    assert oz_korelasyon(x)[0] == pytest.approx(x.enerji)


def test_analitik_yakinlasma_esit_olmayan_adimi_reddeder() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        analitik_yakinlasma(np.ones_like, np.ones_like, 0.0, 1.0, 0.3, np.ones_like)


def test_gunluk_yinelenen_cagrida_cogalmaz(tmp_path: Path) -> None:
    gunluk = gunluk_ayarla(tmp_path / "a.log")
    once = len(gunluk.handlers)
    gunluk = gunluk_ayarla(tmp_path / "a.log")
    try:
        assert len(gunluk.handlers) == once
    finally:
        for islec in list(gunluk.handlers):
            islec.close()
            gunluk.removeHandler(islec)


def test_dikdortgen_ifade_ile_konvolusyon_ucgen_verir() -> None:
    """Ders kitabı örneği uçtan uca: (u[n]-u[n-4]) * (u[n]-u[n-4])."""
    x = sg.ifadeden("(n >= 0) - (n >= 4)", 0, 4)
    assert konvolusyon(x, x).degerler.tolist() == [1, 2, 3, 4, 3, 2, 1]


# ----------------------------------------------------------------------
# 2. parça: arayüzün dayandığı çekirdek düzeltmeleri
# ----------------------------------------------------------------------
def test_grup_gecikmesi_tam_sifirlarda_sahte_tepe_yok() -> None:
    from konvolusyon.lti import dtft, grup_gecikmesi_tam

    h = Sinyal([1.0, 1.0, 1.0])  # ω = ±2π/3'te genliği sıfır
    omega, _ = dtft(h, nokta=1024)
    tau = grup_gecikmesi_tam(h, omega)
    assert np.nanmax(np.abs(tau - 1.0)) < 1e-9


def test_grup_gecikmesi_tam_baslangic_kaymasini_icerir() -> None:
    from konvolusyon.lti import grup_gecikmesi_tam

    tau = grup_gecikmesi_tam(Sinyal([1.0], baslangic=5), np.linspace(-3, 3, 7))
    assert tau.tolist() == pytest.approx([5.0] * 7)


def test_ozellikler_buyuk_genlikte_goreli_tolerans() -> None:
    from konvolusyon.ozellikler import hepsini_dogrula

    uretec = np.random.default_rng(0)
    x = Sinyal(uretec.normal(size=30) * 1e5)
    h = Sinyal(uretec.normal(size=30) * 1e3)
    g = Sinyal(uretec.normal(size=9))
    kalanlar = [ad for ad, sonuc in hepsini_dogrula(x, h, g) if not sonuc.gecti]
    assert kalanlar == []


def test_ozellikler_gercek_farki_yakalamaya_devam_eder() -> None:
    from konvolusyon.ozellikler import _sonuc

    assert not _sonuc(Sinyal([1e6, 0.0]), Sinyal([1e6, 1.0]), 1e-9).gecti


@pytest.mark.parametrize(
    "cagri",
    [
        lambda: __import__("konvolusyon.fark_denklemi", fromlist=["x"]).durtu_yaniti(
            [1.0], [1.0, -0.5], uzunluk=10**9
        ),
        lambda: __import__("konvolusyon.baglanti", fromlist=["x"]).geri_besleme(
            Sinyal([1.0]), Sinyal([0.5]), uzunluk=10**9
        ),
        lambda: __import__("konvolusyon.bloklu", fromlist=["x"]).bloklu_konvolusyon(
            Sinyal([1.0, 2.0]), Sinyal([1.0]), "toplama", 10**9
        ),
    ],
    ids=["durtu_yaniti", "geri_besleme", "bloklu"],
)
def test_asiri_uzunluk_bellek_tuketmeden_reddedilir(cagri) -> None:
    with pytest.raises(GecersizSinyalHatasi, match="en fazla"):
        cagri()


def test_en_uzun_sinyalin_kayipsiz_metni_ayristirilabilir() -> None:
    from konvolusyon.yardimci import MAKS_SINYAL_UZUNLUGU

    degerler = np.random.default_rng(1).normal(size=MAKS_SINYAL_UZUNLUGU) * 1e-7
    metin = ", ".join(sayi_metni(d) for d in degerler.tolist())
    assert np.array_equal(sayi_listesi_ayristir(metin)[0], degerler)
