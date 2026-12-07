"""Katman C (ek modüller) testleri.

Bloklu konvolüsyon, fark denklemi, sistem bağlantıları, dekonvolüsyon,
korelasyon, sürekli zaman yaklaşımı, 2B konvolüsyon ve WAV/ses yardımcıları
burada sınanır.
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pytest

from konvolusyon.baglanti import geri_besleme, paralel_baglanti, seri_baglanti
from konvolusyon.bloklu import (
    bindirme_saklama,
    bindirme_toplama,
    bloklu_konvolusyon,
)
from konvolusyon.cekirdek import konvolusyon
from konvolusyon.dekonvolusyon import dekonvolusyon
from konvolusyon.dogrulama import metinden_sinyal
from konvolusyon.dosya_io import wav_oku, wav_yaz
from konvolusyon.fark_denklemi import durtu_yaniti, fark_denklemi_coz
from konvolusyon.hatalar import GecersizSinyalHatasi, YontemHatasi
from konvolusyon.konvolusyon2b import (
    BULANIKLASTIRMA,
    SOBEL_DIKEY,
    ayir,
    ayrilabilir_konvolusyon2b,
    ayrilabilir_mi,
    konvolusyon2b,
)
from konvolusyon.korelasyon import (
    capraz_korelasyon,
    normalize_korelasyon,
    oz_korelasyon,
)
from konvolusyon.ses import (
    fir_filtrele,
    hareketli_ortalama_cekirdegi,
    wav_filtrele,
    yanki_cekirdegi,
)
from konvolusyon.sinyal import Sinyal
from konvolusyon.sureklizaman import (
    analitik_yakinlasma,
    ornekle,
    surekli_konvolusyon,
)


def _rastgele(uzunluk: int, tohum: int, karmasik: bool = False) -> Sinyal:
    rng = np.random.default_rng(tohum)
    dizi = rng.normal(size=uzunluk)
    if karmasik:
        dizi = dizi + 1j * rng.normal(size=uzunluk)
    return Sinyal(dizi, int(rng.integers(-3, 4)), "x")


# ----------------------------------------------------------------------
# Bloklu konvolüsyon
# ----------------------------------------------------------------------
@pytest.mark.parametrize("blok", [1, 2, 3, 5, 7, 16, 100])
@pytest.mark.parametrize("n,m", [(1, 1), (2, 5), (10, 3), (17, 9), (40, 40)])
def test_bloklu_yontemler_dogrudan_ile_ayni(blok: int, n: int, m: int) -> None:
    x = _rastgele(n, 10 + n)
    h = _rastgele(m, 20 + m)
    beklenen = konvolusyon(x, h, "vektor")
    for sonuc in (
        bindirme_toplama(x, h, blok),
        bindirme_saklama(x, h, blok),
    ):
        assert sonuc.sinyal.esit(beklenen, 1e-12)
        assert sonuc.sinyal.baslangic == x.baslangic + h.baslangic


def test_bloklu_karmasik_sinyal() -> None:
    x = _rastgele(23, 1, karmasik=True)
    h = _rastgele(7, 2, karmasik=True)
    beklenen = konvolusyon(x, h, "dogrudan")
    assert bindirme_toplama(x, h, 4).sinyal.esit(beklenen, 1e-12)
    assert bindirme_saklama(x, h, 4).sinyal.esit(beklenen, 1e-12)


def test_bloklu_sonuc_bilgisi() -> None:
    x, h = Sinyal([1.0, 2.0, 3.0, 4.0], 0), Sinyal([1.0, 1.0], 0)
    sonuc = bloklu_konvolusyon(x, h, "overlap-add", 2)
    assert sonuc.yontem == "toplama"
    assert sonuc.blok_boyutu == 2
    assert sonuc.blok_sayisi == 2
    assert sonuc.islem_sayisi > 0
    assert sonuc.sinyal.degerler.tolist() == [1.0, 3.0, 5.0, 7.0, 4.0]


@pytest.mark.parametrize("yontem", ["toplama", "saklama", "overlap-add", "ols"])
def test_bloklu_yontem_aliaslari(yontem: str) -> None:
    x, h = Sinyal([1.0, 2.0, 3.0], 0), Sinyal([1.0], 0)
    assert bloklu_konvolusyon(x, h, yontem, 2).sinyal.esit(x, 1e-12)


@pytest.mark.parametrize("blok", [0, -1, 2.5, True])
def test_bloklu_gecersiz_blok(blok: object) -> None:
    x, h = Sinyal([1.0]), Sinyal([1.0])
    with pytest.raises(GecersizSinyalHatasi):
        bindirme_toplama(x, h, blok)  # type: ignore[arg-type]


def test_bloklu_gecersiz_yontem() -> None:
    with pytest.raises(YontemHatasi):
        bloklu_konvolusyon(Sinyal([1.0]), Sinyal([1.0]), "bilinmeyen")


# ----------------------------------------------------------------------
# Fark denklemi
# ----------------------------------------------------------------------
def test_fark_denklemi_birinci_derece_kapali_form() -> None:
    a = 0.5
    x = Sinyal(np.ones(8), 0)
    y = fark_denklemi_coz([1.0], [1.0, -a], x)
    beklenen = np.array([sum(a**k for k in range(n + 1)) for n in range(8)])
    assert y.degerler == pytest.approx(beklenen, abs=1e-12)


def test_fark_denklemi_pay_katsayisi() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0])
    y = fark_denklemi_coz([0.5, 0.5], [1.0], x)
    assert y.degerler == pytest.approx([0.5, 1.5, 2.5, 3.5])


def test_fark_denklemi_sifir_giris() -> None:
    y = fark_denklemi_coz([1.0], [1.0, -0.9], np.zeros(5))
    assert np.allclose(y.degerler, 0.0)


def test_fark_denklemi_baslangic_korunur() -> None:
    x = Sinyal([1.0, 0.0, 0.0], -2)
    y = fark_denklemi_coz([1.0], [1.0, -0.5], x)
    assert y.baslangic == -2
    assert y.uzunluk == 3


def test_fark_denklemi_karmasik() -> None:
    x = np.array([1 + 1j, 0.5 - 0.5j])
    y = fark_denklemi_coz([1.0], [1.0, -0.5j], x)
    assert y.degerler[0] == pytest.approx(1 + 1j)
    assert y.degerler[1] == pytest.approx(0.5 - 0.5j + 0.5j * (1 + 1j))


def test_fark_denklemi_lfilter_ile_ayni() -> None:
    scipy_signal = pytest.importorskip("scipy.signal")
    rng = np.random.default_rng(3)
    x = rng.normal(size=40)
    b, a = [0.2, 0.3, 0.1], [1.0, -0.4, 0.2]
    y = fark_denklemi_coz(b, a, x)
    beklenen = scipy_signal.lfilter(b, a, x)
    assert y.degerler == pytest.approx(beklenen, abs=1e-10)


def test_fark_denklemi_a0_sifir() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        fark_denklemi_coz([1.0], [0.0, 1.0], [1.0])


@pytest.mark.parametrize("b,a", [([], [1.0]), ([1.0], []), ([1.0], [1.0, np.nan])])
def test_fark_denklemi_gecersiz_katsayi(b: list[float], a: list[float]) -> None:
    with pytest.raises(GecersizSinyalHatasi):
        fark_denklemi_coz(b, a, [1.0])


def test_fark_denklemi_bos_giris() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        fark_denklemi_coz([1.0], [1.0], [])


def test_durtu_yaniti_uzunluk_ve_ilk_deger() -> None:
    h = durtu_yaniti([2.0], [2.0, -1.0], uzunluk=5)
    assert h.degerler[0] == pytest.approx(1.0)
    assert h.uzunluk == 5
    with pytest.raises(GecersizSinyalHatasi):
        durtu_yaniti([1.0], [1.0], uzunluk=0)


def test_durtu_yaniti_konvolusyonla_ayni() -> None:
    b, a = [1.0, 0.5], [1.0, -0.7, 0.1]
    h = durtu_yaniti(b, a, 20)
    x = Sinyal([1.0, 2.0, 3.0], 0)
    y = fark_denklemi_coz(b, a, x)
    assert y.degerler == pytest.approx(
        konvolusyon(x, h, "vektor").degerler[: y.uzunluk], abs=1e-12
    )


# ----------------------------------------------------------------------
# Bağlantılar
# ----------------------------------------------------------------------
def test_seri_baglanti_konvolusyon() -> None:
    h1, h2 = _rastgele(5, 31), _rastgele(4, 32)
    assert seri_baglanti(h1, h2).esit(konvolusyon(h1, h2, "vektor"), 1e-12)


def test_paralel_baglanti_hizalama() -> None:
    h1, h2 = Sinyal([1.0], -1), Sinyal([2.0], 1)
    sonuc = paralel_baglanti(h1, h2)
    assert sonuc.baslangic == -1
    assert sonuc.degerler.tolist() == [1.0, 0.0, 2.0]


def test_geri_besleme_geometrik_seri() -> None:
    sonuc = geri_besleme(Sinyal([1.0]), Sinyal([0.5]), uzunluk=6, terim_sayisi=6)
    assert sonuc.degerler == pytest.approx([1.0, -0.5, 0.25, -0.125, 0.0625, -0.03125])


def test_geri_besleme_seri_sinirinda_dogru() -> None:
    h1, h2 = Sinyal([1.0, 0.5]), Sinyal([0.5])
    sonuc = geri_besleme(h1, h2, uzunluk=8, terim_sayisi=100)
    # H = H1 / (1 + H1 H2) = (1 + 0.5 z^-1) / (1 + 0.5 z^-1 + 0.25 z^-2)
    beklenen = fark_denklemi_coz(
        [1.0, 0.5], [1.0, 0.5, 0.25], durtu_yaniti([1.0], [1.0], 8)
    )
    assert sonuc.degerler == pytest.approx(beklenen.degerler, abs=1e-10)


def test_geri_besleme_nedensel_olmali() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        geri_besleme(Sinyal([1.0], -1), Sinyal([1.0]))


@pytest.mark.parametrize("uzunluk,terim", [(0, 1), (1, 0)])
def test_geri_besleme_gecersiz_uzunluk(uzunluk: int, terim: int) -> None:
    with pytest.raises(GecersizSinyalHatasi):
        geri_besleme(Sinyal([1.0]), Sinyal([1.0]), uzunluk, terim)


# ----------------------------------------------------------------------
# Dekonvolüsyon
# ----------------------------------------------------------------------
@pytest.mark.parametrize("tohum", range(10))
def test_dekonvolusyon_gurultusuz_geri_bulur(tohum: int) -> None:
    x = _rastgele(12 + tohum, 100 + tohum)
    h = Sinyal(np.array([1.0, 0.5, -0.25]), 0)
    y = konvolusyon(x, h, "vektor")
    tahmin = dekonvolusyon(y, h)
    assert tahmin.degerler == pytest.approx(x.degerler, abs=1e-9)
    assert tahmin.baslangic == x.baslangic


def test_dekonvolusyon_gurultulu_uyari() -> None:
    x = Sinyal([1.0, 2.0, 3.0], 0)
    h = Sinyal([1.0, 1.0], 0)
    y = konvolusyon(x, h, "vektor")
    gurultulu = Sinyal(y.degerler + np.array([0.2, 0.0, 0.0, 0.0]), 0)
    with warnings.catch_warnings(record=True) as kayit:
        warnings.simplefilter("always")
        dekonvolusyon(gurultulu, h)
    assert any("artığı yüksek" in str(kayit_uyari.message) for kayit_uyari in kayit)


def test_dekonvolusyon_h0_sifir() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        dekonvolusyon(Sinyal([1.0, 2.0]), Sinyal([0.0, 1.0]))


def test_dekonvolusyon_kisa_cikti() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        dekonvolusyon(Sinyal([1.0]), Sinyal([1.0, 2.0]))


def test_dekonvolusyon_yontem_girdisi() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        dekonvolusyon([1.0], Sinyal([1.0]))  # type: ignore[arg-type]


# ----------------------------------------------------------------------
# Korelasyon
# ----------------------------------------------------------------------
def test_capraz_korelasyon_bilinen() -> None:
    x = Sinyal([1.0, 2.0, 3.0], 0)
    r = capraz_korelasyon(x, x)
    assert r.degerler.tolist() == [3.0, 8.0, 14.0, 8.0, 3.0]
    assert r.baslangic == -2


def test_oz_korelasyon_enerji() -> None:
    x = Sinyal([1.0, -2.0, 2.0], 3)
    r = oz_korelasyon(x)
    sifir = int(np.flatnonzero(r.indisler == 0)[0])
    assert r.degerler[sifir] == pytest.approx(x.enerji)


def test_normalize_korelasyon_tepe_degeri() -> None:
    r = oz_korelasyon(Sinyal([1.0, 2.0, 1.0], 0))
    n = normalize_korelasyon(r)
    assert np.max(np.abs(n.degerler)) == pytest.approx(1.0)
    sifir = Sinyal([0.0, 0.0], 0)
    assert normalize_korelasyon(sifir).esit(sifir)


def test_korelasyon_gecersiz() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        capraz_korelasyon(Sinyal([1.0]), [1.0])  # type: ignore[arg-type]


# ----------------------------------------------------------------------
# Sürekli zaman yaklaşımı
# ----------------------------------------------------------------------
def test_ornekle_uclari_dahil() -> None:
    t, v = ornekle(lambda z: z**2, 0.0, 2.0, 0.5)
    assert t[0] == 0.0
    assert t[-1] == pytest.approx(2.0)
    assert v.tolist() == pytest.approx((t**2).tolist())


@pytest.mark.parametrize("dt", [0.5, 0.1, 0.02])
def test_dikdortgen_dikdortgen_ucgen_yakinsar(dt: float) -> None:
    def x(t: np.ndarray) -> np.ndarray:
        return np.where((t >= 0) & (t <= 1), 1.0, 0.0)

    t, y = ornekle(x, 0.0, 1.0, dt)
    tc, yc = surekli_konvolusyon(y, y, dt)
    beklenen = np.where(
        tc <= 1.0, tc, np.where(tc <= 2.0, 2.0 - tc, 0.0)
    )
    assert np.max(np.abs(yc - beklenen)) < 2.5 * dt + 1e-9


def test_analitik_yakinlasma_raporu() -> None:
    def x(t: np.ndarray) -> np.ndarray:
        return np.where((t >= 0) & (t <= 1), 1.0, 0.0)

    def analitik(t: np.ndarray) -> np.ndarray:
        return np.where(t <= 1.0, t, np.where(t <= 2.0, 2.0 - t, 0.0))

    sonuc = analitik_yakinlasma(x, x, 0.0, 1.0, 0.05, analitik)
    assert sonuc["maksimum_hata"] < 0.2
    assert 0.0 <= sonuc["ortalama_hata"] <= sonuc["maksimum_hata"]


def test_ucgen_analitik_formulu_dogru() -> None:
    """Raporun kullandığı kapalı form üçgenle birebir eşleşmeli.

    Regresyon: eski ``clip`` tabanlı ifade t>2 için yanlışlıkla negatif
    değer üretiyordu ve maksimum hata Δt'den bağımsız 1 çıkıyordu.
    """
    from rapor_uretici.grafik_uret import _ucgen

    t = np.linspace(0.0, 3.0, 301)
    beklenen = np.where(t <= 1.0, t, np.where(t <= 2.0, 2.0 - t, 0.0))
    assert np.allclose(_ucgen(t), beklenen, atol=1e-12)


def test_surekli_tablo_hatasi_azalir() -> None:
    """Örnekleme adımı küçüldükçe rapor tablosundaki hata azalmalı."""
    from rapor_uretici.rapor_olustur import _surekli_tablo

    tablo = _surekli_tablo()
    hatalar = [hata for _, hata in tablo]
    assert hatalar == sorted(hatalar, reverse=True)
    assert hatalar[-1] < hatalar[0]
    assert hatalar[-1] < 0.05


def test_basamak_yaniti_kumulatif_toplama_esit() -> None:
    """``h * u``'nun ilk N değeri ``cumsum(h)`` ile aynı olmalı.

    Regresyon: rapor tablosunda birim basamak yerine tek örnekli δ
    kullanıldığında fark 0,1,2 çıkıyordu.
    """
    from konvolusyon import Sinyal
    from rapor_uretici.rapor_olustur import _basamak_yaniti_karsilastir

    h = Sinyal([1.0, 2.0, -1.0, 0.5], 0, "h")
    s_konv, s_kum = _basamak_yaniti_karsilastir(h)
    assert np.allclose(s_konv.degerler[: h.uzunluk], s_kum, atol=1e-12)


@pytest.mark.parametrize(
    "t0,t1,dt", [(0.0, 0.0, 0.1), (1.0, 0.0, 0.1), (0.0, 1.0, 0.0), (0.0, 1.0, -1.0)]
)
def test_surekli_gecersiz_aralik(t0: float, t1: float, dt: float) -> None:
    with pytest.raises(GecersizSinyalHatasi):
        ornekle(lambda z: z, t0, t1, dt)


def test_surekli_konvolusyon_boyut() -> None:
    _, y = surekli_konvolusyon(np.ones(4), np.ones(3), 0.5)
    assert y.size == 6
    assert y == pytest.approx([0.5, 1.0, 1.5, 1.5, 1.0, 0.5])


def test_surekli_konvolusyon_gecersiz_dizi() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        surekli_konvolusyon(np.array([]), np.ones(2), 0.1)


# ----------------------------------------------------------------------
# 2B konvolüsyon
# ----------------------------------------------------------------------
def test_konvolusyon2b_bilinen() -> None:
    g = np.array([[1.0, 2.0], [3.0, 4.0]])
    sonuc = konvolusyon2b(g, np.ones((2, 2)))
    assert sonuc.tolist() == [
        [1.0, 3.0, 2.0],
        [4.0, 10.0, 6.0],
        [3.0, 7.0, 4.0],
    ]


def test_konvolusyon2b_impuls_ozdesligi() -> None:
    g = np.arange(9.0).reshape(3, 3)
    d = np.zeros((3, 3))
    d[1, 1] = 1.0
    tam = konvolusyon2b(g, d)
    assert np.allclose(tam[1:4, 1:4], g)
    assert np.allclose(np.delete(np.delete(tam, [1, 2, 3], 0), [1, 2, 3], 1), 0.0)


@pytest.mark.parametrize("cekirdek", [BULANIKLASTIRMA, SOBEL_DIKEY])
def test_ayrilabilir_cekirdek_ayni_sonuc(cekirdek: np.ndarray) -> None:
    rng = np.random.default_rng(5)
    g = rng.normal(size=(6, 7))
    dikey, yatay = ayir(cekirdek)
    assert np.allclose(ayrilabilir_konvolusyon2b(g, dikey, yatay), konvolusyon2b(g, cekirdek))


def test_ayrilabilir_mi_ve_ayir() -> None:
    assert ayrilabilir_mi(np.outer([1.0, 2.0], [3.0, 4.0, 5.0]))
    ayrilamaz = np.array([[1.0, 0.0], [0.0, 1.0]])
    assert not ayrilabilir_mi(ayrilamaz)
    with pytest.raises(GecersizSinyalHatasi):
        ayir(ayrilamaz)


def test_konvolusyon2b_gecersiz() -> None:
    with pytest.raises(GecersizSinyalHatasi):
        konvolusyon2b(np.ones(3), np.ones((2, 2)))
    with pytest.raises(GecersizSinyalHatasi):
        konvolusyon2b(np.ones((2, 2)), np.ones((0, 2)))


# ----------------------------------------------------------------------
# Ses / WAV
# ----------------------------------------------------------------------
def test_hareketli_ortalama_cekirdegi() -> None:
    h = hareketli_ortalama_cekirdegi(4)
    assert h.degerler.tolist() == [0.25, 0.25, 0.25, 0.25]
    assert np.isclose(h.toplam, 1.0)
    with pytest.raises(GecersizSinyalHatasi):
        hareketli_ortalama_cekirdegi(0)


def test_yanki_cekirdegi() -> None:
    h = yanki_cekirdegi(3, 0.5)
    assert h.degerler.tolist() == [1.0, 0.0, 0.0, 0.5]
    with pytest.raises(GecersizSinyalHatasi):
        yanki_cekirdegi(-1)


def test_fir_filtrele_konvolusyon() -> None:
    ornekler = np.array([1.0, 2.0, 3.0])
    h = Sinyal([1.0, 1.0], 0)
    y = fir_filtrele(ornekler, h)
    assert y.degerler.tolist() == [1.0, 3.0, 5.0, 3.0]


def test_wav_gidis_donus(tmp_path: Path) -> None:
    yol = tmp_path / "test.wav"
    wav_yaz(yol, [0.0, 0.5, -0.5, 1.0, -1.0], 8000)
    dizi, hiz = wav_oku(yol)
    assert hiz == 8000
    assert dizi == pytest.approx([0.0, 0.5, -0.5, 1.0, -1.0], abs=1e-4)


def test_wav_filtrele_dosyasi(tmp_path: Path) -> None:
    girdi = tmp_path / "giris.wav"
    cikti = tmp_path / "cikti.wav"
    wav_yaz(girdi, np.ones(20) * 0.25, 8000)
    n, m = wav_filtrele(girdi, cikti, hareketli_ortalama_cekirdegi(3))
    assert n == 20
    assert m == 22
    dizi, _ = wav_oku(cikti)
    assert dizi.size == 22
    assert np.max(np.abs(dizi)) <= 0.26


def test_wav_gecersiz_dosya(tmp_path: Path) -> None:
    from konvolusyon.hatalar import DosyaHatasi

    with pytest.raises(DosyaHatasi):
        wav_oku(tmp_path / "yok.wav")
    with pytest.raises(DosyaHatasi):
        wav_yaz(tmp_path / "bos.wav", [], 8000)


def test_metinden_sinyal_ile_entegrasyon() -> None:
    x = metinden_sinyal("{1, [2], 3}")
    h = Sinyal([1.0, 1.0], 0)
    y = konvolusyon(x, h, "otomatik")
    assert y.baslangic == -1
    assert y.uzunluk == 4
