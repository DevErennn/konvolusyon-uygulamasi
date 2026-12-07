"""Arayüz duman testleri: pencere açılır, örnek hesaplanır, kapanır.

Tk/Matplotlib aynı süreçte çok kez kök pencere oluşturup yok edince bazı
Windows kurulumlarında Tcl kitaplık dosyaları aralıklı olarak okunamıyor
(``clamTheme.tcl`` yarışı). Bu nedenle testler tek bir kök pencereyi modül
boyunca yeniden kullanır; kurulum yine de başarısız olursa kısa aralıklarla
yeniden denenir, olmazsa testler atlanır.

Görüntü ortamı yoksa (başsız CI) testler atlanır.
"""

from __future__ import annotations

import time
from pathlib import Path

import pytest

tk = pytest.importorskip("tkinter")

_YENIDEN_DENEME = 4
_DENEME_ARALIGI_SN = 0.35


@pytest.fixture(scope="module")
def ayar_yolu(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Modül boyunca paylaşılan geçici ayar dosyası yolu."""
    return tmp_path_factory.mktemp("ayar") / "ayar.json"


@pytest.fixture(scope="module")
def pencere(ayar_yolu: Path):
    """Tek bir ana pencere oluşturur ve modül sonunda kapatır."""
    from arayuz.ana_pencere import AnaPencere

    son_hata: Exception | None = None
    uygulama: AnaPencere | None = None
    for _ in range(_YENIDEN_DENEME):
        try:
            uygulama = AnaPencere(ayar_yolu=ayar_yolu)
            break
        except tk.TclError as exc:  # pragma: no cover - ortam yarışı
            son_hata = exc
            time.sleep(_DENEME_ARALIGI_SN)
    if uygulama is None:  # pragma: no cover - Tk yoksa
        pytest.skip(f"Tk başlatılamadı: {son_hata}")

    uygulama.kok.withdraw()
    uygulama.kok.update()
    yield uygulama
    try:
        if uygulama.kok.winfo_exists():
            uygulama.kapat()
    except tk.TclError:  # pragma: no cover - test zaten kapatmışsa
        pass


@pytest.fixture(autouse=True)
def _durumu_sifirla(pencere):
    """Her testten önce girişleri, grafikleri ve sonucu temizler."""
    pencere.sekme.temizle()
    pencere.sekme.yontem.set("Otomatik")
    yield


def test_pencere_acilir(pencere) -> None:
    assert pencere.kok.winfo_exists()
    assert pencere.kok.title() == "Konvolüsyon Laboratuvarı"
    assert len(pencere.defter.tabs()) == 6


def test_ornek_hesaplanir_ve_tablo_dolar(pencere) -> None:
    sekme = pencere.sekme
    sekme.ornek_yukle("Dikdörtgen * Dikdörtgen")
    y = sekme.hesapla_senkron()
    assert y.degerler.tolist() == [1.0, 2.0, 3.0, 3.0, 2.0, 1.0]
    assert y.baslangic == 0
    assert len(sekme.tablo.get_children()) == 6
    assert "Yöntem" in sekme.durum.get()


def test_tum_yontemler_ayni_sonucu_verir(pencere) -> None:
    sekme = pencere.sekme
    sekme.ornek_yukle("Üstel * Basamak")
    sonuclar = []
    for ad in (
        "Doğrudan toplam",
        "Vektörleştirilmiş",
        "Toeplitz matris",
        "FFT tabanlı",
    ):
        sekme.yontem.set(ad)
        sonuclar.append(sekme.hesapla_senkron().degerler)
    for dizi in sonuclar[1:]:
        assert dizi == pytest.approx(sonuclar[0], abs=1e-9)


def test_hatali_girdi_cokertmez(pencere) -> None:
    from konvolusyon.hatalar import KonvolusyonHatasi

    sekme = pencere.sekme
    sekme.x_panel.set_metin("abc")
    with pytest.raises(KonvolusyonHatasi):
        sekme.hesapla_senkron()
    assert sekme.x_panel._hata.get() != ""


def test_temizle_ve_degistir(pencere) -> None:
    sekme = pencere.sekme
    sekme.ornek_yukle("Gecikmiş darbe")
    sekme.hesapla_senkron()
    x_once = sekme.x_panel.sinyal_uret()
    h_once = sekme.h_panel.sinyal_uret()
    sekme.x_h_degistir()
    assert sekme.x_panel.sinyal_uret().degerler.tolist() == h_once.degerler.tolist()
    assert sekme.h_panel.sinyal_uret().degerler.tolist() == x_once.degerler.tolist()
    sekme.temizle()
    assert sekme._son_y is None
    assert len(sekme.tablo.get_children()) == 0


def test_tema_ve_ayar_kaydi(pencere, ayar_yolu: Path) -> None:
    pencere.tema_degistir("koyu")
    pencere.tema_degistir("acik")
    pencere._yazi_degistir(1)
    metin = ayar_yolu.read_text(encoding="utf-8")
    assert '"tema": "acik"' in metin


def test_yeni_sekmeler_olusturuldu(pencere) -> None:
    assert pencere.animasyon.winfo_exists()
    assert pencere.ozellikler.winfo_exists()
    assert pencere.lti.winfo_exists()
    assert pencere.karsilastirma.winfo_exists()
    assert len(pencere.defter.tabs()) == 6


def test_animasyon_adim_adim_calisir(pencere) -> None:
    pencere.sekme.ornek_yukle("Dikdörtgen * Dikdörtgen")
    anim = pencere.animasyon
    anim.yenile()
    assert anim.adim_sayisi == 6
    assert anim.adim == 0
    assert "y[" in anim.dokum
    anim.ilerle()
    assert anim.adim == 1
    anim.geri()
    assert anim.adim == 0
    anim.n_ye_git(5)
    assert anim.adim == 5
    anim.ilerle()
    assert anim.adim == 5
    anim.sifirla()
    assert anim.adim == 0
    anim.oynat_duraklat()
    anim.oynat_duraklat()  # zamanlayıcıyı iptal eder


def test_ozellikler_tumunu_dogrular(pencere) -> None:
    pencere.sekme.ornek_yukle("Üstel * Basamak")
    ozellik = pencere.ozellikler
    ozellik.g_metni.set("1, 1, 1")
    ozellik.g_baslangic.set("0")
    sonuclar = ozellik.dogrula()
    assert len(sonuclar) == 11
    assert all(sonuc.gecti for _, sonuc in sonuclar)
    assert len(ozellik.tablo.get_children()) == 11
    assert "GEÇTİ" in ozellik._kanit.get("1.0", "end")


def test_lti_analizi_ve_cikis(pencere) -> None:
    pencere.sekme.x_panel.set_metin("1, 1, 1", 0)
    pencere.sekme.h_panel.set_metin("1, 1, 1", 0)
    lti = pencere.lti
    lti.yenile()
    assert lti.ozet is not None
    assert lti.ozet["nedensel"] is True
    assert lti.ozet["kararli"] is True
    assert lti.ozet["belleksiz"] is False
    lti.giris_metni.set("1, 0, 0")
    y = lti.cikis_hesapla()
    assert y is not None
    # x = [1, 0, 0], h = [1, 1, 1] -> y uzunluğu N+M-1 = 5 olmalıdır.
    assert y.degerler.tolist() == [1.0, 1.0, 1.0, 0.0, 0.0]
    assert y.baslangic == 0
    assert y.bitis == 4


def test_karsilastirma_matris_ve_olcum(pencere) -> None:
    from konvolusyon.cekirdek import YONTEMLER

    pencere.sekme.ornek_yukle("Dikdörtgen * Dikdörtgen")
    karsilastirma = pencere.karsilastirma
    matris = karsilastirma.matris_hesapla()
    assert set(matris) == set(YONTEMLER)
    assert all(matris[y][y] == 0.0 for y in YONTEMLER)
    assert len(karsilastirma.tablo.get_children()) == 5
    satirlar = karsilastirma.olcum_senkron([8, 16], tekrar=1)
    assert len(satirlar) >= 2
    assert {int(s["n"]) for s in satirlar} == {8, 16}


def test_sekme_gecisi_animasyonu_yukler(pencere) -> None:
    pencere.sekme.ornek_yukle("Gecikmiş darbe")
    pencere.defter.select(pencere.animasyon)
    pencere.kok.update()
    assert pencere.animasyon.adim_sayisi == 7


# ----------------------------------------------------------------------
# Sekme 6: Katman C ek araçları
# ----------------------------------------------------------------------
def test_ek_araclar_sekmesi_ve_alt_sekmeler(pencere) -> None:
    ek = pencere.ek_araclar
    assert ek.winfo_exists()
    assert len(ek.defter.tabs()) == 8
    assert str(ek) in pencere.defter.tabs()


def test_ek_bloklu_konvolusyon(pencere) -> None:
    pencere.sekme.ornek_yukle("Dikdörtgen * Dikdörtgen")
    alt = pencere.ek_araclar.bloklu
    alt._calistir()
    assert alt._y is not None
    assert alt._y.degerler.tolist() == [1.0, 2.0, 3.0, 3.0, 2.0, 1.0]
    assert alt._fark is not None
    assert float(alt._fark.max()) < 1e-9
    assert "Blok" in alt._bilgi.get()


def test_ek_fark_denklemi(pencere) -> None:
    alt = pencere.ek_araclar.fark
    alt._calistir()
    assert alt._y is not None and alt._h is not None
    # b = [1, 0.5], a = [1, -0.5] -> h[0] = 1, h[1] = 1.0
    assert alt._h.degerler[:2].tolist() == pytest.approx([1.0, 1.0])
    assert alt._y.uzunluk == 8


def test_ek_sistem_baglantilari(pencere) -> None:
    alt = pencere.ek_araclar.baglanti
    alt._h1_metni.set("1, 1")
    alt._h2_metni.set("1, -0.5")
    alt._tur.set("Seri")
    alt._calistir()
    assert alt._heq is not None
    assert alt._heq.degerler.tolist() == pytest.approx([1.0, 0.5, -0.5])
    alt._tur.set("Paralel")
    alt._calistir()
    assert alt._heq.degerler.tolist() == pytest.approx([2.0, 0.5])
    alt._tur.set("Geri besleme")
    alt._uzunluk.set("12")
    alt._calistir()
    assert alt._heq is not None and 0 < alt._heq.uzunluk <= 12


def test_ek_ters_konvolusyon(pencere) -> None:
    alt = pencere.ek_araclar.ters
    alt._calistir()
    assert alt._x is not None
    assert alt._x.degerler.tolist() == pytest.approx([1.0, 2.0, 3.0, 4.0])
    assert alt._artik is not None
    assert float(alt._artik.max()) < 1e-9


def test_ek_korelasyon(pencere) -> None:
    pencere.sekme.ornek_yukle("Gecikmiş darbe")
    alt = pencere.ek_araclar.korelasyon
    alt._tur.set("Çapraz (x, h)")
    alt._calistir()
    assert alt._r is not None
    alt._tur.set("Öz (x)")
    alt._calistir()
    assert alt._r is not None


def test_ek_surekli_zaman(pencere) -> None:
    alt = pencere.ek_araclar.surekli
    alt._degiskenler["dt"].set("0,1")
    alt._calistir()
    assert alt._t is not None and alt._y is not None
    assert alt._t.size == alt._y.size


def test_ek_ses_filtreleme(pencere, tmp_path: Path) -> None:
    import numpy as np

    from konvolusyon.dosya_io import wav_yaz

    alt = pencere.ek_araclar.ses
    yol = tmp_path / "giris.wav"
    t = np.arange(400) / 8000.0
    wav_yaz(yol, 0.4 * np.sin(2 * np.pi * 440 * t), 8000)
    alt._yol.set(str(yol))
    alt._giris = None
    alt._cekirdek.set("Hareketli ortalama")
    alt._parametre.set("5")
    alt._filtrele()
    assert alt._giris is not None
    assert alt._cikis is not None
    assert alt._cikis.size >= alt._giris.size


def test_ek_2b_konvolusyon(pencere) -> None:
    alt = pencere.ek_araclar.iki_b
    alt._calistir()
    assert alt._cikti is not None
    assert alt._cikti.shape[0] >= alt._girdi.shape[0]
    assert alt._cikti.shape[1] >= alt._girdi.shape[1]


def test_ek_araclar_tema_degisimi(pencere) -> None:
    pencere.tema_degistir("koyu")
    try:
        assert pencere.ek_araclar._tema == "koyu"
    finally:
        pencere.tema_degistir("acik")
