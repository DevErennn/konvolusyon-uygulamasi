"""Güvenli ifade değerlendirici testleri: işlevsel ve güvenlik."""

from __future__ import annotations

import numpy as np
import pytest

from konvolusyon.hatalar import GecersizIfadeHatasi
from konvolusyon.ifade import ifade_degerlendir, ifade_derle

N = np.arange(-2, 5)


def test_sadece_n() -> None:
    np.testing.assert_array_equal(ifade_degerlendir("n", N), N.astype(float))


def test_aritmetik() -> None:
    np.testing.assert_allclose(ifade_degerlendir("2*n + 1", N), 2 * N + 1)


def test_us_ve_karsilastirma() -> None:
    sonuc = ifade_degerlendir("0.5**n * (n >= 0)", N)
    beklenen = np.where(N >= 0, 0.5 ** N.astype(float), 0.0)
    np.testing.assert_allclose(sonuc, beklenen)


def test_trigonometri_ve_sabitler() -> None:
    np.testing.assert_allclose(
        ifade_degerlendir("sin(pi*n/2)", N), np.sin(np.pi * N / 2), atol=1e-12
    )


def test_where_ve_heaviside() -> None:
    np.testing.assert_array_equal(
        ifade_degerlendir("where(n >= 0, n, 0)", N), np.where(N >= 0, N, 0)
    )
    np.testing.assert_allclose(
        ifade_degerlendir("heaviside(n)", N), np.heaviside(N, 0.5)
    )


def test_zincirleme_karsilastirma() -> None:
    np.testing.assert_array_equal(
        ifade_degerlendir("0 <= n < 3", N), (0 <= N) & (N < 3)
    )


def test_karmasik_ustel() -> None:
    sonuc = ifade_degerlendir("exp(j*pi*n)", N)
    np.testing.assert_allclose(sonuc, np.exp(1j * np.pi * N), atol=1e-12)


def test_sabit_yayinlanir() -> None:
    sonuc = ifade_degerlendir("3", N)
    assert sonuc.shape == N.shape
    np.testing.assert_array_equal(sonuc, np.full(N.shape, 3.0))


def test_abs_sign_floor_ceil() -> None:
    np.testing.assert_allclose(ifade_degerlendir("abs(n)", N), np.abs(N))
    np.testing.assert_allclose(ifade_degerlendir("sign(n)", N), np.sign(N))
    np.testing.assert_allclose(ifade_degerlendir("floor(n/2)", N), np.floor(N / 2))
    np.testing.assert_allclose(ifade_degerlendir("ceil(n/2)", N), np.ceil(N / 2))


def test_minimum_maximum() -> None:
    np.testing.assert_allclose(ifade_degerlendir("minimum(n, 2)", N), np.minimum(N, 2))
    np.testing.assert_allclose(ifade_degerlendir("maximum(n, 2)", N), np.maximum(N, 2))


def test_ifade_derle_yeniden_kullanilir() -> None:
    f = ifade_derle("n**2")
    np.testing.assert_allclose(f(np.array([0, 1, 2])), [0.0, 1.0, 4.0])
    np.testing.assert_allclose(f(np.array([3, 4])), [9.0, 16.0])


def test_ifade_derle_gecersiz() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_derle("__import__('os')")


def test_yanlis_n_turu() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("n", [1, 2, 3])  # type: ignore[arg-type]
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("n", np.zeros((2, 2)))


@pytest.mark.parametrize(
    "ifade",
    [
        "__import__('os').system('dir')",
        "open('x', 'w')",
        "n.__class__",
        "(1).__class__.__bases__",
        "lambda n: n",
        "[x for x in range(10)]",
        "{1: 2}",
        "n[0]",
        "n if n > 0 else 0",
        "9**9**9",
        "2**10000",
        "n**10000",
        "exec('x=1')",
        "eval('1')",
        "getattr(n, 'shape')",
        "globals()",
        "__builtins__",
        "n.shape",
        "n.real",
        "sin",
        "sin()",
        "where(n)",
        "n and 1",
        "n or 1",
        "a",
        "1;2",
        "n +",
        "True",
        "None",
        "'abc'",
        "b'abc'",
        "f'{n}'",
        "sqrt(-1)",
        "log(0)",
        "n / 0",
        "0**-1",
        "1 // 0",
    ],
)
def test_saldirilar_reddedilir(ifade: str) -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir(ifade, N)


def test_cok_uzun_ifade_reddedilir() -> None:
    ifade = "n+" * 600 + "n"
    assert len(ifade) > 1000
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir(ifade, N)


def test_derin_ic_ice_ifade_reddedilir() -> None:
    ifade = "abs(" * 45 + "n" + ")" * 45
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir(ifade, N)


def test_bos_ifade() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("   ", N)


def test_metin_olmayan_ifade() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir(5, N)  # type: ignore[arg-type]


def test_buyuk_sabit_sonuc_tasmasi() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("10**1000", N)


def test_1e999_sonsuz_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("1e999", N)


def test_heaviside_iki_arguman() -> None:
    np.testing.assert_allclose(
        ifade_degerlendir("heaviside(n, 1)", N), np.heaviside(N, 1)
    )


def test_anahtar_sozcuk_argumani_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("sin(n=1)", N)


def test_yildizli_arguman_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("where(*n)", N)


def test_karmasik_sabit_yayinlanir() -> None:
    sonuc = ifade_degerlendir("j", N)
    assert np.iscomplexobj(sonuc)
    np.testing.assert_allclose(sonuc, np.full(N.shape, 1j))


def test_i_sabiti() -> None:
    np.testing.assert_allclose(ifade_degerlendir("i**2", N), -1.0)


def test_log_e() -> None:
    np.testing.assert_allclose(ifade_degerlendir("log(e)", N), 1.0)


def test_dizi_ussu_sinirlanmaz() -> None:
    n = np.arange(0, 2000)
    sonuc = ifade_degerlendir("0.5**n", n)
    assert sonuc[0] == 1.0
    assert np.all(np.isfinite(sonuc))


def test_dev_ic_ice_us_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("9**(9**9**9)", N)


def test_gecersiz_aritmetik_tur_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("1j % 2", N)


def test_derlenmis_fonksiyon_yanlis_girdi() -> None:
    f = ifade_derle("n")
    with pytest.raises(GecersizIfadeHatasi):
        f([1, 2])  # type: ignore[arg-type]


def test_karmasik_zaman_indeksi_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("n", np.array([1 + 0j, 2 + 0j]))


def test_dizi_tabanli_tasma_reddedilir() -> None:
    with pytest.raises(GecersizIfadeHatasi):
        ifade_degerlendir("n**n", np.arange(0, 2000))
