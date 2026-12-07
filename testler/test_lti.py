"""LTI analizi testleri: nedensellik, kararlılık, yanıtlar ve DTFT."""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon import Sinyal
from konvolusyon.hatalar import GecersizSinyalHatasi
from konvolusyon.lti import (
    basamak_yaniti,
    basamak_yaniti_konvolusyonla,
    belleksiz_mi,
    bibo_kararli_mi,
    dc_kazanci,
    dtft,
    faz_acilmis,
    filtre_turu,
    fir_mi,
    genlik_db,
    grup_gecikmesi,
    kesme_uyarisi,
    lti_analizi,
    nedensel_mi,
    nyquist_kazanci,
    rampa_yaniti,
    sifirlar,
    siniflandir,
)


@pytest.mark.parametrize(
    ("degerler", "baslangic", "beklenen"),
    [
        ([1.0, 2.0], 0, True),
        ([1.0, 2.0], -1, False),
        ([0.0, 0.0, 1.0], -2, True),
        ([0.0, 1.0], 1, True),
    ],
)
def test_nedensel_mi(degerler: list[float], baslangic: int, beklenen: bool) -> None:
    assert nedensel_mi(Sinyal(degerler, baslangic)) is beklenen


def test_belleksiz_mi() -> None:
    assert belleksiz_mi(Sinyal([2.0], 0))
    assert belleksiz_mi(Sinyal([1.0, 0.0, 0.0], 0))
    assert not belleksiz_mi(Sinyal([1.0, 1.0], 0))
    assert not belleksiz_mi(Sinyal([0.0, 1.0], 1))


def test_bibo_kararli_mi() -> None:
    kararli, toplam = bibo_kararli_mi(Sinyal([1.0, -2.0, 3.0]))
    assert kararli
    assert toplam == pytest.approx(6.0)


def test_fir_ve_siniflandirma() -> None:
    assert fir_mi(Sinyal([1.0, 2.0]))
    assert siniflandir(Sinyal([1.0, 0.0, 0.0])) == "FIR"
    assert siniflandir(Sinyal([1.0, 0.5, 0.25])) == "FIR"
    assert (
        siniflandir(Sinyal([1.0, 0.5, 0.25]), ifade_kaynakli=True)
        == "IIR yaklaşığı (kesilmiş)"
    )


def test_kesme_uyarisi() -> None:
    assert kesme_uyarisi(Sinyal([1.0, 0.0, 0.0])) is None
    assert kesme_uyarisi(Sinyal([0.0, 0.0])) is None
    assert kesme_uyarisi(Sinyal([1.0, 0.5, 0.25])) is None
    uyari = kesme_uyarisi(Sinyal([1.0, 0.5, 0.25]), ifade_kaynakli=True)
    assert uyari is not None
    assert "kesilmiş" in uyari


@pytest.mark.parametrize("baslangic", [-2, 0, 2])
def test_basamak_yaniti_kumulatif(baslangic: int) -> None:
    h = Sinyal([1.0, 2.0, 3.0], baslangic)
    s = basamak_yaniti(h)
    assert s.baslangic == baslangic
    assert s.degerler.tolist() == [1.0, 3.0, 6.0]


@pytest.mark.parametrize("baslangic", [-2, 0, 2])
def test_basamak_yaniti_konvolusyonla_ayni(baslangic: int) -> None:
    h = Sinyal([1.0, 2.0, 3.0], baslangic)
    a = basamak_yaniti(h)
    b = basamak_yaniti_konvolusyonla(h)
    assert a.baslangic == b.baslangic
    np.testing.assert_allclose(a.degerler, b.degerler, atol=1e-12)


def test_rampa_yaniti() -> None:
    h = Sinyal([1.0, 1.0, 1.0])
    assert rampa_yaniti(h).degerler.tolist() == [0.0, 1.0, 3.0]


def test_dtft_sabit_sinyal() -> None:
    omega, H = dtft(Sinyal([1.0]), nokta=9)
    assert omega[0] == pytest.approx(-np.pi)
    assert omega[-1] == pytest.approx(np.pi)
    np.testing.assert_allclose(H, 1.0 + 0.0j, atol=1e-12)


def test_dtft_dikdortgen_dirichlet() -> None:
    L = 4
    omega, H = dtft(Sinyal(np.ones(L)), nokta=512)
    maske = np.abs(omega) > 1e-6
    beklenen = np.exp(-1j * omega * (L - 1) / 2) * (
        np.sin(omega * L / 2) / np.sin(omega / 2)
    )
    np.testing.assert_allclose(H[maske], beklenen[maske], atol=1e-10)


def test_dtft_gecersiz_nokta() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        dtft(Sinyal([1.0]), nokta=1)
    with pytest.raises(GecersizSinyalHatasi):
        dtft(Sinyal([1.0]), nokta=2.5)  # type: ignore[arg-type]


def test_genlik_db_ve_faz() -> None:
    H = np.array([1.0, 10.0, 0.0])
    db = genlik_db(H)
    assert db[0] == pytest.approx(0.0)
    assert db[1] == pytest.approx(20.0)
    assert db[2] < -200.0
    faz = faz_acilmis(np.exp(-1j * np.linspace(-3, 3, 9)))
    np.testing.assert_allclose(faz, -np.linspace(-3, 3, 9), atol=1e-12)


def test_grup_gecikmesi_gecikme_sistemi() -> None:
    h = Sinyal([0.0, 0.0, 1.0], 0)  # 2 örnek gecikme
    omega, H = dtft(h, nokta=512)
    gd = grup_gecikmesi(omega, H)
    assert np.nanmedian(gd[10:-10]) == pytest.approx(2.0, abs=1e-6)


def test_grup_gecikmesi_gecersiz() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        grup_gecikmesi(np.array([1.0]), np.array([1.0]))
    with pytest.raises(GecersizSinyalHatasi):
        grup_gecikmesi(np.array([0.0, 1.0]), np.array([1.0]))


def test_dc_ve_nyquist_kazanci() -> None:
    h = Sinyal([1.0, -2.0, 3.0])
    assert dc_kazanci(h) == pytest.approx(2.0 + 0.0j)
    assert nyquist_kazanci(h) == pytest.approx(1.0 + 2.0 + 3.0)


@pytest.mark.parametrize(
    ("degerler", "beklenen"),
    [
        ([1.0 / 3, 1.0 / 3, 1.0 / 3], "alçak geçiren"),
        ([1.0, -1.0], "yüksek geçiren"),
        ([1.0, 0.0, -1.0], "bant geçiren"),
        ([1.0, 0.0, 1.0], "bant durduran"),
        ([1.0], "tüm geçiren benzeri (genlik düz)"),
        ([0.0, 0.0], "sıfır sistem"),
    ],
)
def test_filtre_turu(degerler: list[float], beklenen: str) -> None:
    assert filtre_turu(Sinyal(degerler)) == beklenen


def test_sifirlar() -> None:
    np.testing.assert_allclose(np.sort(sifirlar(Sinyal([1.0, -1.0])).real), [1.0])
    kokler = np.sort(sifirlar(Sinyal([1.0, 0.0, -1.0])).real)
    np.testing.assert_allclose(kokler, [-1.0, 1.0], atol=1e-12)
    assert sifirlar(Sinyal([2.0])).size == 0


def test_lti_analizi_ozet() -> None:
    ozet = lti_analizi(Sinyal([0.5, 0.5]))
    assert ozet["nedensel"] is True
    assert ozet["kararli"] is True
    assert ozet["belleksiz"] is False
    assert ozet["fir"] is True
    assert ozet["sinif"] == "FIR"
    assert ozet["filtre_turu"] == "alçak geçiren"
    assert ozet["dc_kazanci"] == pytest.approx(1.0 + 0.0j)


def test_nedensel_olmayan_sistem() -> None:
    h = Sinyal([1.0, 2.0], -1)
    assert nedensel_mi(h) is False
    assert lti_analizi(h)["nedensel"] is False


def test_yanlis_tur_reddedilir() -> None:
    for islev in (nedensel_mi, bibo_kararli_mi, belleksiz_mi, fir_mi, basamak_yaniti):
        with pytest.raises(GecersizSinyalHatasi):
            islev([1.0, 2.0])  # type: ignore[arg-type]
