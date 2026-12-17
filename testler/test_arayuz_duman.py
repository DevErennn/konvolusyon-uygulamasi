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


# ----------------------------------------------------------------------
# Regresyon testleri: arayüzde bulunup düzeltilen hatalar
# ----------------------------------------------------------------------
def _bekle(pencere, saniye: float = 0.45) -> None:
    """Gecikmeli önizleme ve zamanlayıcıların çalışması için olay döngüsünü döndürür."""
    bitis = time.time() + saniye
    while time.time() < bitis:
        pencere.kok.update()
        time.sleep(0.01)


def _hazir_sec(panel, ad: str, uzunluk: str | None = None) -> None:
    panel._kaynak.set("Hazır sinyal")
    panel._kaynak_degisti()
    panel._hazir.set(ad)
    panel._hazir_degisti()
    if uzunluk is not None:
        panel._uzunluk.set(uzunluk)


def test_takas_kayipsiz_ve_kaynak_turunu_korur(pencere) -> None:
    sekme = pencere.sekme
    sekme.x_panel.set_metin("0.123456789, 1e-12, 3", 0)
    _hazir_sec(sekme.h_panel, "Sinüs")
    sekme.h_panel._baslangic.set("-2")
    x0, h0 = sekme.x_panel.sinyal_uret(), sekme.h_panel.sinyal_uret()
    sekme.x_h_degistir()
    x1, h1 = sekme.x_panel.sinyal_uret(), sekme.h_panel.sinyal_uret()
    assert x1.esit(h0, tolerans=0.0) and h1.esit(x0, tolerans=0.0)
    assert sekme.x_panel._kaynak.get() == "Hazır sinyal"
    assert x1.ad == sekme.x_panel.ad


def test_sinyal_metni_kayipsiz() -> None:
    from arayuz.sinyal_girisi import sinyal_metni
    from konvolusyon.dogrulama import metinden_sinyal
    from konvolusyon.sinyal import Sinyal

    sinyal = Sinyal([0.1 + 0.2, 1 / 3, 1e-300, 123456789.123, 2 - 1j])
    geri = metinden_sinyal(sinyal_metni(sinyal))
    assert geri.esit(sinyal, tolerans=0.0)


def test_oturum_bayat_y_kaydetmez(pencere, tmp_path: Path, monkeypatch) -> None:
    import json
    from tkinter import filedialog

    sekme = pencere.sekme
    sekme.x_panel.set_metin("1, 2, 3", 0)
    sekme.h_panel.set_metin("1, 1", 0)
    sekme.hesapla_senkron()
    sekme.x_panel.set_metin("5, 5", 0)
    _bekle(pencere)
    assert "Girdi değişti" in sekme.durum.get()
    hedef = tmp_path / "oturum.json"
    monkeypatch.setattr(filedialog, "asksaveasfilename", lambda **_: str(hedef))
    sekme.oturum_kaydet()
    veri = json.loads(hedef.read_text(encoding="utf-8"))
    assert not veri.get("y")
    assert veri["x"]["degerler"] == [5.0, 5.0]


def test_temizle_sonrasi_tema_eski_grafigi_getirmez(pencere) -> None:
    sekme = pencere.sekme
    sekme.x_panel.set_metin("1, 2, 3", 0)
    sekme.h_panel.set_metin("1, 1", 0)
    sekme.hesapla_senkron()
    sekme.temizle()
    _bekle(pencere)
    pencere.tema_degistir("koyu")
    try:
        assert sekme.g_x._son is None and sekme.g_y._son is None
        assert sekme.x_panel._hata.get() == ""
    finally:
        pencere.tema_degistir("acik")


def test_stem_cizgileri_tema_renginde(pencere) -> None:
    from matplotlib.colors import to_rgba

    from arayuz.temalar import palet

    sekme = pencere.sekme
    sekme.x_panel.set_metin("1, 2, 3", 0)
    sekme.h_panel.set_metin("1, 1", 0)
    sekme.hesapla_senkron()
    cizgi_rengi = sekme.g_y.eksen.collections[0].get_color()[0]
    assert to_rgba(cizgi_rengi) == pytest.approx(to_rgba(palet("acik")["y"]))


@pytest.mark.parametrize("metin", ["inf", "2.7", "1e400", "abc"])
def test_gecersiz_baslangic_yakalanir(pencere, metin: str) -> None:
    panel = pencere.sekme.x_panel
    panel.set_metin("1, 2", 0)
    panel._baslangic.set(metin)
    assert panel.sinyal_uret_veya_none() is None
    assert "tamsayı" in panel._hata.get()
    panel._baslangic.set("0")


def test_tablo_ve_durum_buyuk_tamsayiyi_yuvarlamaz(pencere) -> None:
    sekme = pencere.sekme
    sekme.x_panel.set_metin("1234567", 0)
    sekme.h_panel.set_metin("1", 0)
    sekme.hesapla_senkron()
    assert sekme.tablo.item(sekme.tablo.get_children()[0], "values")[1] == "1234567"
    assert "Σy=1234567" in sekme.durum.get()


def test_yavas_yontem_kilitlemeden_reddedilir(pencere, monkeypatch) -> None:
    from tkinter import messagebox

    mesajlar: list[str] = []
    monkeypatch.setattr(messagebox, "showerror", lambda *a, **_: mesajlar.append(a[1]))
    sekme = pencere.sekme
    _hazir_sec(sekme.x_panel, "Rastgele (düzgün)", "100000")
    _hazir_sec(sekme.h_panel, "Rastgele (düzgün)", "100000")
    sekme.yontem.set("Doğrudan toplam")
    basla = time.perf_counter()
    sekme.hesapla()
    assert time.perf_counter() - basla < 2.0
    assert mesajlar and "FFT" in mesajlar[-1]
    assert not sekme._calisiyor


def test_iptalden_sonra_gec_sonuc_yok_sayilir(pencere) -> None:
    sekme = pencere.sekme
    sekme.x_panel.set_metin("1, 2, 3", 0)
    sekme.h_panel.set_metin("1, 1", 0)
    sekme.hesapla()
    sekme._iptal_et()
    assert not sekme._calisiyor
    sekme.x_panel.set_metin("1, 1", 0)
    sekme.hesapla()
    bitis = time.time() + 5
    while sekme._calisiyor and time.time() < bitis:
        _bekle(pencere, 0.05)
    _bekle(pencere, 0.2)
    assert sekme._son_y is not None
    assert sekme._son_y.degerler.tolist() == [1.0, 2.0, 1.0]


def test_animasyon_yenile_ve_hiz(pencere) -> None:
    anim = pencere.animasyon
    pencere.sekme.x_panel.set_metin("{1, 2, [3]}", 0)
    pencere.sekme.h_panel.set_metin("1, 1", 0)
    anim.yenile()
    assert anim._n_degiskeni.get() == str(anim._y.baslangic) == "-2"
    anim.oynat_duraklat()
    assert anim._oynatiliyor
    anim.yenile()
    assert anim._zamanlayici is None and not anim._oynatiliyor
    anim._hiz_degisti(anim._hiz_olcegi.cget("to"))
    assert anim._hiz == 150  # sağ uç = en hızlı
    anim.durdur()


def test_space_dugmede_bir_kez_islenir(pencere, monkeypatch) -> None:
    anim = pencere.animasyon
    pencere.sekme.x_panel.set_metin("1, 2, 3", 0)
    pencere.sekme.h_panel.set_metin("1, 1", 0)
    pencere.defter.select(anim)
    anim.yenile()
    cagrilar: list[int] = []
    monkeypatch.setattr(anim, "oynat_duraklat", lambda: cagrilar.append(1))
    anim._oynat_dugme.configure(command=anim.oynat_duraklat)

    class Olay:
        widget = anim._oynat_dugme

    # Odak düğmedeyken genel kısayol tuşu bırakır; düğme kendisi tetiklenir.
    assert pencere._bosluk_tuslari(Olay()) is None
    Olay.widget = anim
    assert pencere._bosluk_tuslari(Olay()) == "break"
    assert len(cagrilar) == 1
    pencere.defter.select(pencere.sekme)


def test_lti_ve_ozellikler_sinyal_degisince_yenilenir(pencere) -> None:
    sekme = pencere.sekme
    sekme.x_panel.set_metin("1, 2", 0)
    sekme.h_panel.set_metin("1, 1, 1", 0)
    pencere.lti.etkinles()
    pencere.ozellikler.etkinles()
    pencere.ozellikler.dogrula()
    assert pencere.ozellikler.tablo.get_children()
    sekme.h_panel.set_metin("2, 2", 0)
    pencere.lti.etkinles()
    pencere.ozellikler.etkinles()
    assert pencere.lti._h.degerler.tolist() == [2.0, 2.0]
    assert pencere.ozellikler._h.degerler.tolist() == [2.0, 2.0]
    assert not pencere.ozellikler.tablo.get_children()


def test_lti_kesik_sinyalde_uyari_ve_grup_gecikmesi(pencere) -> None:
    import numpy as np

    sekme = pencere.sekme
    sekme.x_panel.set_metin("1", 0)
    sekme.h_panel.set_metin("1, 1, 1", 0)
    pencere.lti.yenile()
    gecikme = pencere.lti._gd
    assert np.nanmax(np.abs(gecikme - 1.0)) < 1e-6  # sıfırlarda sahte tepe yok
    _hazir_sec(sekme.h_panel, "Üstel aⁿ", "30")
    pencere.lti.etkinles()
    assert pencere.lti.ozet is not None
    assert pencere.lti.ozet["kesme_uyarisi"]


def test_ozellikler_buyuk_genlikte_gecer(pencere) -> None:
    sekme = pencere.sekme
    sekme.x_panel.set_metin("100000, -300000, 250000", 0)
    sekme.h_panel.set_metin("1000, 3, -7", 0)
    pencere.ozellikler.sinyalleri_al()
    pencere.ozellikler.dogrula()
    assert all(sonuc.gecti for _, sonuc in pencere.ozellikler._sonuclar)


def test_ses_yeni_dosyayi_okur_ve_spektrum_cizer(pencere, tmp_path: Path) -> None:
    import numpy as np

    from konvolusyon.dosya_io import wav_yaz

    alt = pencere.ek_araclar.ses
    for ad, n in (("a.wav", 100), ("b.wav", 300)):
        wav_yaz(tmp_path / ad, np.full(n, 0.1), 8000)
        alt._yol.set(str(tmp_path / ad))
        alt._filtrele()
        assert alt._giris is not None and alt._giris.size == n
    assert len(alt.panel.eksenler) == 4


def test_baglanti_aciklama_renkleri(pencere) -> None:
    from matplotlib.colors import to_rgba

    alt = pencere.ek_araclar.baglanti
    alt._tur.set("Seri")
    alt._calistir()
    aciklama = alt.panel.eksenler[0].get_legend()
    renk = alt.panel.renk()
    beklenen = [to_rgba(renk[k]) for k in ("h", "x", "y")]
    assert [to_rgba(h.get_color()) for h in aciklama.legend_handles] == beklenen


def test_surekli_giris_ekseni_zamandir(pencere) -> None:
    alt = pencere.ek_araclar.surekli
    alt._degiskenler["dt"].set("0,1")
    alt._calistir()
    # x örneklerinin işaretçi çizgisi: t = 0, dt, 2dt, ... anlarında olmalı.
    isaretciler = [
        c.get_xdata()
        for c in alt.panel.eksenler[0].get_lines()
        if c.get_marker() == "o" and len(c.get_xdata()) > 1
    ]
    assert isaretciler
    assert list(isaretciler[0][:3]) == pytest.approx([0.0, 0.1, 0.2])
    assert alt.panel.eksenler[0].get_xlabel() == "t"


def test_ters_konvolusyon_bolunmezse_uyarir(pencere) -> None:
    alt = pencere.ek_araclar.ters
    alt._y_metni.set("1, 2, 3")
    alt._h_metni.set("1, 1")
    alt._calistir()
    assert "UYARI" in alt.durum.get()


def test_ek_araclar_gecersiz_sayi_turkce_hata(pencere, monkeypatch) -> None:
    from tkinter import messagebox

    mesajlar: list[str] = []
    monkeypatch.setattr(messagebox, "showerror", lambda *a, **_: mesajlar.append(a[1]))
    pencere.sekme.x_panel.set_metin("1, 2, 3", 0)
    pencere.sekme.h_panel.set_metin("1, 1", 0)
    alt = pencere.ek_araclar.bloklu
    alt._blok.set("abc")
    alt._calistir()
    alt._blok.set("32")
    assert mesajlar and "tamsayı" in mesajlar[-1]


def test_beklenmeyen_hata_yakalanir_ve_gunluge_yazilir(pencere, monkeypatch, caplog) -> None:
    from tkinter import messagebox

    mesajlar: list[str] = []
    monkeypatch.setattr(messagebox, "showerror", lambda *a, **_: mesajlar.append(a[1]))
    with caplog.at_level("ERROR", logger="konvolusyon"):
        pencere.kok.report_callback_exception(
            ZeroDivisionError, ZeroDivisionError("deneme"), None
        )
    assert mesajlar and "Beklenmeyen" in mesajlar[-1]
    assert any("Beklenmeyen" in kayit.message for kayit in caplog.records)


def test_sonsuz_hazir_sinyal_adlari_gecerli() -> None:
    from arayuz.sinyal_girisi import HAZIR_TANIMLAR, SONSUZ_SINYALLER

    assert SONSUZ_SINYALLER <= set(HAZIR_TANIMLAR)


def test_karsilastirma_matrisi_sinyal_degisince_tazelenir(pencere) -> None:
    kars = pencere.karsilastirma
    pencere.sekme.x_panel.set_metin("1, 2, 3", 0)
    pencere.sekme.h_panel.set_metin("1, 1", 0)
    kars.matris_hesapla()
    pencere.sekme.x_panel.set_metin("4, 5, 6, 7", 0)
    kars.etkinles()
    assert kars._matris_girdisi is not None
    assert kars._matris_girdisi[0].degerler.tolist() == [4.0, 5.0, 6.0, 7.0]
