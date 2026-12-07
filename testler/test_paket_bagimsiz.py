"""Paket bağımsızlığı ve genel API testleri."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

import konvolusyon

KOK = Path(__file__).resolve().parents[1] / "konvolusyon"
YASAKLI_KOK_MODULLER = {"tkinter", "matplotlib", "scipy"}


def _ice_aktarimlar(dosya: Path) -> set[str]:
    agac = ast.parse(dosya.read_text(encoding="utf-8"))
    moduller: set[str] = set()
    for dugum in ast.walk(agac):
        if isinstance(dugum, ast.Import):
            for takma in dugum.names:
                moduller.add(takma.name.split(".")[0])
        elif isinstance(dugum, ast.ImportFrom) and dugum.module:
            moduller.add(dugum.module.split(".")[0])
    return moduller


@pytest.mark.parametrize(
    "dosya",
    sorted(KOK.glob("*.py")),
    ids=lambda p: p.name,
)
def test_hesaplama_katmani_arayuzden_bagimsiz(dosya: Path) -> None:
    assert not (_ice_aktarimlar(dosya) & YASAKLI_KOK_MODULLER)


def test_calisma_zamaninda_np_convolve_yok() -> None:
    for dosya in KOK.glob("*.py"):
        agac = ast.parse(dosya.read_text(encoding="utf-8"))
        for dugum in ast.walk(agac):
            if isinstance(dugum, ast.Attribute) and dugum.attr == "convolve":
                kok = dugum.value
                ad = kok.id if isinstance(kok, ast.Name) else None
                assert ad not in {"np", "numpy"}, f"{dosya.name}: {ad}.convolve"
            if isinstance(dugum, ast.ImportFrom) and dugum.module:
                assert not dugum.module.startswith("scipy"), dosya.name


def test_genel_api() -> None:
    for ad in (
        "Sinyal",
        "konvolusyon",
        "konvolusyon_dogrudan",
        "konvolusyon_vektor",
        "konvolusyon_toeplitz",
        "konvolusyon_dairesel",
        "konvolusyon_fft",
        "metinden_sinyal",
        "ifade_degerlendir",
        "hepsini_dogrula",
        "lti_analizi",
        "dtft",
        "olc",
        "tarama",
        "lti",
        "ozellikler",
        "performans",
        "dosya_io",
        "sinyal_oku",
        "oturum_json_yaz",
    ):
        assert hasattr(konvolusyon, ad)
    assert konvolusyon.__version__ == "0.5.0"
