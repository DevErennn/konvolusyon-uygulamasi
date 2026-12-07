"""Rapor şekillerini gerçek hesaplamalardan üretir.

Tüm şekiller ``ornek_ciktilar/rapor`` altına 200 dpi PNG olarak yazılır.
Betik tek başına çalıştırılabilir::

    python -m rapor_uretici.grafik_uret

Şekillerde kullanılan sayısal değerler, ``konvolusyon`` paketinin ilgili
fonksiyonlarıyla yeniden hesaplanır; elle girilmiş sonuç yoktur.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from konvolusyon import (
    Sinyal,
    analitik_yakinlasma,
    basamak_yaniti,
    bindirme_saklama,
    bindirme_toplama,
    capraz_korelasyon,
    dekonvolusyon,
    dtft,
    durtu_yaniti,
    fark_denklemi_coz,
    filtre_turu,
    geri_besleme,
    hepsini_dogrula,
    konvolusyon,
    konvolusyon2b,
    lti_analizi,
    normalize_korelasyon,
    oz_korelasyon,
    paralel_baglanti,
    seri_baglanti,
    sinyal_csv_yaz,
    surekli_konvolusyon,
)
from konvolusyon.konvolusyon2b import BULANIKLASTIRMA, KESKINLESTIRME
from konvolusyon.ses import fir_filtrele, hareketli_ortalama_cekirdegi
from konvolusyon.sinyaller import (
    birim_basamak,
    birim_darbe,
    dikdortgen,
    rampa,
    sinus,
    testere_disi,
    ustel,
)

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "ornek_ciktilar" / "rapor"

RENK = {
    "x": "#0072B2",
    "h": "#D55E00",
    "y": "#009E73",
    "vurgu": "#CC79A7",
    "gri": "#666666",
    "on": "#222222",
}
_ARKA_PLAN = "#FFFFFF"


def _stil() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
            "figure.facecolor": _ARKA_PLAN,
            "axes.facecolor": _ARKA_PLAN,
            "savefig.facecolor": _ARKA_PLAN,
            "legend.fontsize": 8,
            "legend.frameon": False,
            "grid.alpha": 0.3,
        }
    )


def _stem(eksen, sinyal: Sinyal | np.ndarray, baslangic: int, renk: str, etiket: str) -> None:
    degerler = sinyal.degerler if isinstance(sinyal, Sinyal) else np.asarray(sinyal)
    n = np.arange(baslangic, baslangic + degerler.size)
    cizim = eksen.stem(n, np.real(degerler), linefmt="-", markerfmt="o", basefmt=" ")
    cizim.markerline.set_color(renk)
    cizim.stemlines.set_color(renk)
    eksen.plot([], [], "o-", color=renk, label=etiket)
    eksen.grid(True)
    eksen.axhline(0.0, color="#888888", linewidth=0.7)


def _kaydet(fig: Figure, ad: str) -> Path:
    CIKTI.mkdir(parents=True, exist_ok=True)
    yol = CIKTI / ad
    fig.savefig(yol, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return yol


def _ucay(x: Sinyal, h: Sinyal, y: Sinyal, baslik: str) -> Figure:
    fig, eksenler = plt.subplots(3, 1, figsize=(7.2, 6.0), constrained_layout=True)
    for eksen, sinyal, renk, ad in (
        (eksenler[0], x, RENK["x"], "x[n]"),
        (eksenler[1], h, RENK["h"], "h[n]"),
        (eksenler[2], y, RENK["y"], "y[n] = x[n] * h[n]"),
    ):
        _stem(eksen, sinyal, sinyal.baslangic, renk, ad)
        eksen.set_title(ad)
        eksen.set_xlabel("n")
        eksen.set_ylabel("Genlik")
    fig.suptitle(baslik, fontsize=11)
    return fig


# ----------------------------------------------------------------------
# Temel sinyaller
# ----------------------------------------------------------------------
def _temel_sinyaller() -> Path:
    fig, eksenler = plt.subplots(2, 3, figsize=(7.6, 4.8), constrained_layout=True)
    ornekler = (
        (birim_darbe(0, baslangic=-2, uzunluk=5), "δ[n]"),
        (birim_basamak(0, baslangic=-2, uzunluk=6), "u[n]"),
        (rampa(baslangic=-2, uzunluk=6), "rampa"),
        (ustel(0.7, baslangic=0, uzunluk=10), "0,7ⁿ u[n]"),
        (sinus(frekans=0.1, uzunluk=30), "sin(2π·0,1·n)"),
        (testere_disi(frekans=0.08, uzunluk=30), "testere dişi"),
    )
    for eksen, (sinyal, ad) in zip(eksenler.ravel(), ornekler, strict=False):
        _stem(eksen, sinyal, sinyal.baslangic, RENK["x"], ad)
        eksen.set_title(ad)
        eksen.set_xlabel("n")
    fig.suptitle("Temel ayrık zamanlı diziler", fontsize=11)
    return _kaydet(fig, "sekil_temel_sinyaller.png")


# ----------------------------------------------------------------------
# Örnek çalışmalar
# ----------------------------------------------------------------------
def _ornek_dikdortgen() -> tuple[Path, Sinyal]:
    x = dikdortgen(0, 4)
    h = dikdortgen(0, 4)
    y = konvolusyon(x, h, "dogrudan")
    fig = _ucay(x, h, y, "Dikdörtgen * dikdörtgen = üçgen")
    return _kaydet(fig, "sekil_ornek_dikdortgen.png"), y


def _ornek_ustel() -> tuple[Path, dict[str, Sinyal], dict[str, np.ndarray]]:
    fig, eksenler = plt.subplots(1, 2, figsize=(7.6, 3.2), constrained_layout=True)
    sonuclar: dict[str, Sinyal] = {}
    kapali: dict[str, np.ndarray] = {}
    for eksen, a in zip(eksenler, (0.5, 0.9), strict=False):
        x = ustel(a, 0, 40)
        h = birim_basamak(0, 0, 12)
        y = konvolusyon(x, h, "vektor")
        n = y.indisler[:40]
        beklenen = (1.0 - a ** (n + 1)) / (1.0 - a)
        sonuclar[str(a)] = y
        kapali[str(a)] = beklenen
        _stem(eksen, Sinyal(y.degerler[:40], y.baslangic), y.baslangic, RENK["y"], "yazılım")
        eksen.plot(n, beklenen, "--", color=RENK["vurgu"], label="kapalı form")
        eksen.set_title(f"a = {a}")
        eksen.set_xlabel("n")
        eksen.set_ylabel("y[n]")
        eksen.legend()
    fig.suptitle("aⁿu[n] * u[n] ve kapalı form karşılaştırması", fontsize=11)
    return _kaydet(fig, "sekil_ornek_ustel.png"), sonuclar, kapali


def _ornek_sinus() -> tuple[Path, dict[str, float]]:
    h = dikdortgen(0, 10)
    fig, eksenler = plt.subplots(2, 1, figsize=(7.2, 5.0), constrained_layout=True)
    genlikler: dict[str, float] = {}
    for f, renk in ((0.02, RENK["x"]), (0.20, RENK["h"])):
        x = sinus(frekans=f, uzunluk=80)
        y = konvolusyon(x, h, "vektor")
        genlikler[f"{f:.2f}"] = float(np.max(np.abs(y.degerler)) / np.max(np.abs(x.degerler)))
        eksenler[0].plot(y.indisler, y.degerler, color=renk, linewidth=1.1, label=f"f = {f}")
    eksenler[0].set_title("Sinüs girişlerin 10 örnekli hareketli ortalama ile çıkışı")
    eksenler[0].set_xlabel("n")
    eksenler[0].set_ylabel("y[n]")
    eksenler[0].legend()
    eksenler[0].grid(True)

    frekanslar = np.linspace(0.0, 0.5, 501)
    kazanc = np.abs(np.sin(np.pi * frekanslar * 10) / (10 * np.sin(np.pi * frekanslar + 1e-15)))
    eksenler[1].plot(frekanslar, kazanc, color=RENK["gri"])
    for f, renk in ((0.02, RENK["x"]), (0.20, RENK["h"])):
        eksenler[1].axvline(f, color=renk, linestyle="--", linewidth=1.0)
        eksenler[1].plot([f], [genlikler[f"{f:.2f}"]], "o", color=renk)
    eksenler[1].set_title("10 örnekli hareketli ortalamanın normalize genlik yanıtı")
    eksenler[1].set_xlabel("Normalize frekans (çevrim/örnek)")
    eksenler[1].set_ylabel("|H| / M")
    eksenler[1].grid(True)
    return _kaydet(fig, "sekil_ornek_sinus.png"), genlikler


def _ornek_kaymis() -> tuple[Path, Sinyal]:
    x = Sinyal([1, 2, 3, 2, 1], baslangic=-3, ad="x")
    h = Sinyal([0.5, 1.0, 0.5], baslangic=2, ad="h")
    y = konvolusyon(x, h, "dogrudan")
    fig = _ucay(x, h, y, "Negatif ve pozitif başlangıç indeksli sinyaller")
    return _kaydet(fig, "sekil_ornek_kaymis.png"), y


def _ornek_yanki() -> tuple[Path, Sinyal, Sinyal]:
    x = dikdortgen(0, 5)
    h = Sinyal([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.25], 0, "yankı")
    y = konvolusyon(x, h, "vektor")
    fig = _ucay(x, h, y, "Gecikmeli darbelerle yankı sistemi")
    return _kaydet(fig, "sekil_ornek_yanki.png"), h, y


def _ornek_rastgele() -> tuple[Path, Sinyal]:
    rng = np.random.default_rng(2024)
    x = Sinyal(rng.normal(size=9), 0, "x")
    h = Sinyal(rng.normal(size=5), 0, "h")
    y = konvolusyon(x, h, "fft")
    fig = _ucay(x, h, y, "Farklı uzunlukta rastgele sinyaller (tohum = 2024)")
    return _kaydet(fig, "sekil_ornek_rastgele.png"), y


def _ozellik_farklari() -> tuple[Path, list[tuple[str, Any]]]:
    x = Sinyal([1.0, 2.0, 3.0], 0, "x")
    h = Sinyal([0.5, 1.0, 0.5], 0, "h")
    g = Sinyal([1.0, -1.0, 1.0], 0, "g")
    sonuclar = hepsini_dogrula(x, h, g)
    fig, eksen = plt.subplots(figsize=(7.4, 4.2), constrained_layout=True)
    adlar = [ad for ad, _ in sonuclar]
    farklar = [max(sonuc.maksimum_fark, 1e-18) for _, sonuc in sonuclar]
    eksen.barh(adlar[::-1], farklar[::-1], color=RENK["x"])
    eksen.set_xscale("log")
    eksen.set_xlabel("Maksimum mutlak fark (log ölçek)")
    eksen.set_title("11 cebirsel özelliğin doğrulama farkları")
    eksen.grid(True, axis="x")
    return _kaydet(fig, "sekil_ozellik_fark.png"), sonuclar


def _ozellik_karsilastirma() -> Path:
    x = Sinyal([1.0, 2.0, 3.0], 0, "x")
    h = Sinyal([0.5, 1.0, 0.5], 0, "h")
    g = Sinyal([1.0, -1.0, 1.0], 0, "g")
    sol = konvolusyon(x, konvolusyon(h, g), "vektor")
    sag = konvolusyon(konvolusyon(x, h), g, "vektor")
    fig, eksenler = plt.subplots(2, 1, figsize=(7.2, 4.6), constrained_layout=True)
    _stem(eksenler[0], sol, sol.baslangic, RENK["x"], "x * (h * g)")
    _stem(eksenler[0], sag, sag.baslangic, RENK["y"], "(x * h) * g")
    eksenler[0].set_title("Birleşme özelliği: iki taraf üst üste")
    eksenler[0].set_xlabel("n")
    eksenler[0].legend()
    fark = np.abs(sol.degerler - sag.degerler)
    cizim = eksenler[1].stem(sol.indisler, fark, linefmt="-", markerfmt="o", basefmt=" ")
    cizim.markerline.set_color(RENK["vurgu"])
    cizim.stemlines.set_color(RENK["vurgu"])
    eksenler[1].set_title(f"Fark (maksimum = {fark.max():.3g})")
    eksenler[1].set_xlabel("n")
    eksenler[1].grid(True)
    return _kaydet(fig, "sekil_ozellik_karsilastirma.png")


# ----------------------------------------------------------------------
# LTI analizi
# ----------------------------------------------------------------------
def _lti_figur(ad: str, h: Sinyal, baslik: str) -> tuple[Path, dict[str, object]]:
    ozet = lti_analizi(h)
    omega, H = dtft(h, nokta=1025)
    s = basamak_yaniti(h)
    fig, eksenler = plt.subplots(2, 2, figsize=(7.6, 5.2), constrained_layout=True)
    _stem(eksenler[0, 0], h, h.baslangic, RENK["h"], "h[n]")
    eksenler[0, 0].set_title("Dürtü yanıtı h[n]")
    _stem(eksenler[0, 1], s, s.baslangic, RENK["y"], "s[n]")
    eksenler[0, 1].set_title("Basamak yanıtı s[n] = h * u")
    genlik = 20 * np.log10(np.maximum(np.abs(H), 1e-12))
    eksenler[1, 0].plot(omega, genlik, color=RENK["x"], linewidth=1.2)
    eksenler[1, 0].set_title(f"|H(e^jω)| (dB) · {filtre_turu(h)}")
    eksenler[1, 0].set_xlabel("ω (rad/örnek)")
    eksenler[1, 0].grid(True)
    eksenler[1, 1].plot(omega, np.unwrap(np.angle(H)), color=RENK["vurgu"], linewidth=1.2)
    eksenler[1, 1].set_title("Açılmış faz")
    eksenler[1, 1].set_xlabel("ω (rad/örnek)")
    eksenler[1, 1].grid(True)
    fig.suptitle(baslik, fontsize=11)
    return _kaydet(fig, ad), ozet


def _lti_giris_cikis() -> Path:
    """Hareketli ortalamanın giriş-çıkış benzetimi."""
    h = Sinyal(np.ones(5) / 5.0, 0, "h")
    n = np.arange(0, 80)
    x = Sinyal(np.sin(2 * np.pi * 0.02 * n) + 0.35 * np.sin(2 * np.pi * 0.25 * n), 0, "x")
    y = konvolusyon(x, h, "vektor")
    fig, eksen = plt.subplots(figsize=(7.4, 3.4), constrained_layout=True)
    eksen.plot(x.indisler, x.degerler, color=RENK["x"], linewidth=1.0, label="giriş x[n]")
    eksen.plot(y.indisler, y.degerler, color=RENK["y"], linewidth=1.4, label="çıkış y[n]")
    eksen.set_title("Hareketli ortalama sisteminin giriş-çıkış benzetimi")
    eksen.set_xlabel("n")
    eksen.set_ylabel("Genlik")
    eksen.grid(True)
    eksen.legend()
    return _kaydet(fig, "sekil_lti_giris_cikis.png")


def _lti_figurleri() -> dict[str, dict[str, object]]:
    return {
        "hareketli_ortalama": _lti_figur(
            "sekil_lti_hareketli_ortalama.png",
            Sinyal(np.ones(5) / 5.0, 0, "h"),
            "5 örnekli hareketli ortalama (FIR)",
        )[1],
        "iir": _lti_figur(
            "sekil_lti_iir.png",
            ustel(0.8, 0, 40),
            "0,8ⁿ u[n] kesik üstel (IIR yaklaşımı)",
        )[1],
        "fark_alici": _lti_figur(
            "sekil_lti_fark_alici.png",
            Sinyal([1.0, -1.0], 0, "h"),
            "Birinci fark alıcı (yüksek geçiren)",
        )[1],
    }


# ----------------------------------------------------------------------
# Performans
# ----------------------------------------------------------------------
def _performans() -> tuple[Path, list[dict[str, Any]], float]:
    from konvolusyon.performans import tarama

    uzunluklar = [16, 32, 64, 128, 256, 512]
    satirlar = tarama(uzunluklar, tekrar=5, tohum=7)
    yontemler = ("dogrudan", "vektor", "toeplitz", "dairesel", "fft")
    renkler = {
        "dogrudan": RENK["h"],
        "vektor": RENK["x"],
        "toeplitz": RENK["vurgu"],
        "dairesel": "#E69F00",
        "fft": RENK["y"],
    }
    fig, eksen = plt.subplots(figsize=(7.2, 4.2), constrained_layout=True)
    kesisim = float("nan")
    for yontem in yontemler:
        n = [int(s["n"]) for s in satirlar if s["yontem"] == yontem]
        t = [float(s["medyan_ms"]) for s in satirlar if s["yontem"] == yontem]
        eksen.loglog(n, t, "o-", color=renkler[yontem], label=yontem, linewidth=1.2)
    # Teorik kılavuz eğriler (veriye göre ölçeklenmiş)
    n_dizi = np.asarray(uzunluklar, dtype=float)
    ilk = next(s for s in satirlar if s["yontem"] == "vektor")
    olcek = float(ilk["medyan_ms"]) / (int(ilk["n"]) ** 2)
    eksen.loglog(n_dizi, olcek * n_dizi**2, "--", color=RENK["gri"], label="O(L²) kılavuz")
    ilk_fft = next(s for s in satirlar if s["yontem"] == "fft")
    olcek_fft = float(ilk_fft["medyan_ms"]) / (int(ilk_fft["n"]) * np.log2(int(ilk_fft["n"])))
    eksen.loglog(
        n_dizi, olcek_fft * n_dizi * np.log2(n_dizi), ":", color=RENK["gri"], label="O(L log L) kılavuz"
    )
    fft = {
        int(s["n"]): float(s["medyan_ms"]) for s in satirlar if s["yontem"] == "fft"
    }
    dogrudan = {
        int(s["n"]): float(s["medyan_ms"]) for s in satirlar if s["yontem"] == "dogrudan"
    }
    for n_esik in uzunluklar[:-1]:
        if fft[n_esik] < dogrudan[n_esik] and fft[n_esik * 2] >= dogrudan[n_esik * 2]:
            kesisim = float(n_esik * 2)
            break
    if np.isnan(kesisim):
        kesisim = float(uzunluklar[-1])
    eksen.axvline(kesisim, color="#999999", linestyle="-.", linewidth=0.9)
    eksen.set_xlabel("Sinyal uzunluğu L = N = M")
    eksen.set_ylabel("Medyan süre (ms)")
    eksen.set_title("Konvolüsyon yöntemlerinin ölçülen süreleri (5 tekrar, log-log)")
    eksen.grid(True, which="both")
    eksen.legend(ncol=2)
    return _kaydet(fig, "sekil_performans.png"), satirlar, kesisim


# ----------------------------------------------------------------------
# Katman C
# ----------------------------------------------------------------------
def _bloklu() -> Path:
    rng = np.random.default_rng(11)
    x = Sinyal(rng.normal(size=120), 0, "x")
    h = Sinyal(rng.normal(size=7), 0, "h")
    dogrudan = konvolusyon(x, h, "vektor")
    toplama = bindirme_toplama(x, h, 32)
    saklama = bindirme_saklama(x, h, 32)
    fig, eksenler = plt.subplots(2, 1, figsize=(7.2, 4.4), constrained_layout=True)
    _stem(eksenler[0], dogrudan, 0, RENK["x"], "doğrudan")
    eksenler[0].set_title(f"Bloklu konvolüsyon · OLA blok={toplama.blok_boyutu}, OLS blok={saklama.blok_boyutu}")
    eksenler[0].legend()
    for sonuc, renk, ad in ((toplama, RENK["h"], "OLA fark"), (saklama, RENK["y"], "OLS fark")):
        eksenler[1].semilogy(
            np.arange(sonuc.sinyal.uzunluk),
            np.maximum(np.abs(sonuc.sinyal.degerler - dogrudan.degerler), 1e-18),
            color=renk,
            linewidth=1.0,
            label=ad,
        )
    eksenler[1].set_title("Doğrudan sonuca göre mutlak fark")
    eksenler[1].set_xlabel("n")
    eksenler[1].legend()
    eksenler[1].grid(True)
    return _kaydet(fig, "sekil_katman_c_bloklu.png")


def _fark_denklemi() -> tuple[Path, Sinyal]:
    b = np.array([1.0])
    a = np.array([1.0, -0.8])
    h = durtu_yaniti(b, a, 40)
    x = birim_basamak(0, 0, 40)
    y = fark_denklemi_coz(b, a, x)
    fig, eksenler = plt.subplots(2, 1, figsize=(7.2, 4.6), constrained_layout=True)
    _stem(eksenler[0], h, 0, RENK["h"], "h[n]")
    eksenler[0].set_title("y[n] − 0,8y[n−1] = x[n] sisteminin dürtü yanıtı")
    _stem(eksenler[1], y, 0, RENK["y"], "s[n]")
    eksenler[1].set_title("Birim basamak girişine yanıt")
    eksenler[1].set_xlabel("n")
    return _kaydet(fig, "sekil_katman_c_fark.png"), h


def _baglanti() -> tuple[Path, tuple[Sinyal, Sinyal, Sinyal]]:
    h1 = Sinyal([1.0, 0.5], 0, "h1")
    h2 = Sinyal([1.0, -0.5], 0, "h2")
    seri = seri_baglanti(h1, h2)
    paralel = paralel_baglanti(h1, h2)
    geri = geri_besleme(h1, h2, uzunluk=20)
    fig, eksen = plt.subplots(figsize=(7.2, 3.6), constrained_layout=True)
    _stem(eksen, seri, 0, RENK["x"], "seri h1*h2")
    _stem(eksen, paralel, 0, RENK["h"], "paralel h1+h2")
    _stem(eksen, geri, 0, RENK["y"], "geri besleme")
    eksen.set_title("Sistem bağlantılarının eşdeğer dürtü yanıtları")
    eksen.set_xlabel("n")
    eksen.legend()
    return _kaydet(fig, "sekil_katman_c_baglanti.png"), (seri, paralel, geri)


def _dekonvolusyon() -> tuple[Path, float]:
    x = Sinyal([1.0, 2.0, 3.0, 4.0, 5.0], 0, "x")
    h = Sinyal([1.0, -0.5, 0.25], 0, "h")
    y = konvolusyon(x, h, "dogrudan")
    bulunan = dekonvolusyon(y, h)
    artik = konvolusyon(bulunan, h, "vektor")
    fig, eksenler = plt.subplots(2, 1, figsize=(7.2, 4.4), constrained_layout=True)
    _stem(eksenler[0], x, 0, RENK["x"], "gerçek x")
    _stem(eksenler[0], bulunan, 0, RENK["y"], "bulunan x")
    eksenler[0].set_title("Ters konvolüsyon: y = x*h verildiğinde x'in geri bulunması")
    eksenler[0].legend()
    fark = np.abs(artik.degerler - y.degerler)
    eksenler[1].semilogy(np.arange(fark.size), np.maximum(fark, 1e-18), color=RENK["vurgu"])
    eksenler[1].set_title(f"Artık konvolüsyon hatası (maksimum {fark.max():.3g})")
    eksenler[1].set_xlabel("n")
    eksenler[1].grid(True)
    return _kaydet(fig, "sekil_katman_c_dekonvolusyon.png"), float(fark.max())


def _korelasyon() -> tuple[Path, float]:
    x = sinus(frekans=0.08, uzunluk=48)
    h = Sinyal([0.0, 0.0, 0.0, 0.0, 1.0], 0, "gecikme")
    r_xy = normalize_korelasyon(capraz_korelasyon(x, h))
    r_xx = normalize_korelasyon(oz_korelasyon(x))
    fig, eksenler = plt.subplots(2, 1, figsize=(7.2, 4.6), constrained_layout=True)
    _stem(eksenler[0], r_xy, r_xy.baslangic, RENK["h"], "r_xy")
    eksenler[0].set_title("Çapraz korelasyon (h, x'i 4 örnek geciktirir)")
    _stem(eksenler[1], r_xx, r_xx.baslangic, RENK["y"], "r_xx")
    eksenler[1].set_title("Öz korelasyon")
    eksenler[1].set_xlabel("n")
    tepe = int(r_xy.indisler[int(np.argmax(np.abs(r_xy.degerler)))])
    return _kaydet(fig, "sekil_katman_c_korelasyon.png"), float(tepe)


def _ucgen(t: np.ndarray) -> np.ndarray:
    """[0,1] birim dikdörtgeninin kendisiyle sürekli konvolüsyonu (üçgen).

    ``rect[0,1] * rect[0,1]`` sonucu, 0'dan 1'e yükselen, 1'den 2'ye inen ve
    dışında sıfır olan üçgendir: ``ramp(t) - 2 ramp(t-1) + ramp(t-2)``.
    """
    return np.asarray(
        np.maximum(t, 0.0)
        - 2.0 * np.maximum(t - 1.0, 0.0)
        + np.maximum(t - 2.0, 0.0),
        dtype=float,
    )


def _surekli_zaman() -> tuple[Path, float, float]:
    dts = [0.5, 0.25, 0.1, 0.05, 0.02, 0.01]
    hatalar = []
    for dt in dts:
        x = lambda t: ((t >= 0) & (t <= 1)).astype(float)  # noqa: E731
        h = lambda t: ((t >= 0) & (t <= 1)).astype(float)  # noqa: E731
        sonuc = analitik_yakinlasma(x, h, 0.0, 3.0, dt, _ucgen)
        hatalar.append((dt, sonuc["maksimum_hata"]))
    fig, eksenler = plt.subplots(1, 2, figsize=(7.6, 3.4), constrained_layout=True)
    t0, y0 = surekli_konvolusyon(
        np.ones(int(1 / 0.02) + 1), np.ones(int(1 / 0.02) + 1), 0.02
    )
    eksenler[0].plot(t0, y0, color=RENK["x"], linewidth=1.2, label="Δt = 0,02")
    tt = np.linspace(0, 3, 500)
    eksenler[0].plot(tt, _ucgen(tt), "--", color=RENK["h"], label="analitik")
    eksenler[0].set_title("Dikdörtgen * dikdörtgen (sürekli zaman)")
    eksenler[0].set_xlabel("t")
    eksenler[0].legend()
    eksenler[0].grid(True)
    dizi = np.array(hatalar)
    eksenler[1].loglog(dizi[:, 0], dizi[:, 1], "o-", color=RENK["y"])
    eksenler[1].set_title("Δt küçüldükçe maksimum hata")
    eksenler[1].set_xlabel("Δt")
    eksenler[1].set_ylabel("maks |y − y_analitik|")
    eksenler[1].grid(True, which="both")
    return _kaydet(fig, "sekil_katman_c_surekli.png"), float(hatalar[-1][1]), float(hatalar[-1][0])


def _ses() -> tuple[Path, int]:
    hiz = 8000
    t = np.arange(8000) / hiz
    rng = np.random.default_rng(5)
    x = 0.45 * np.sin(2 * np.pi * 440 * t) + 0.2 * np.sin(2 * np.pi * 1200 * t) + 0.05 * rng.normal(size=t.size)
    h = hareketli_ortalama_cekirdegi(9)
    y = fir_filtrele(x, h).degerler
    fig, eksenler = plt.subplots(2, 1, figsize=(7.4, 4.6), constrained_layout=True)
    eksenler[0].plot(t[:1600], x[:1600], color=RENK["x"], linewidth=0.8, label="giriş")
    eksenler[0].plot(t[:1600], y[:1600], color=RENK["y"], linewidth=1.0, label="9 örnekli ortalama")
    eksenler[0].set_title("Ses dalga formu: filtre öncesi/sonrası (ilk 0,2 s)")
    eksenler[0].set_xlabel("t (s)")
    eksenler[0].legend()
    eksenler[0].grid(True)
    for dizi, renk, ad in ((x, RENK["x"], "giriş"), (y, RENK["y"], "çıkış")):
        spektrum = np.abs(np.fft.rfft(dizi))
        frekans = np.fft.rfftfreq(dizi.size, 1 / hiz)
        eksenler[1].plot(frekans, 20 * np.log10(np.maximum(spektrum, 1e-9)), color=renk, linewidth=0.8, label=ad)
    eksenler[1].set_xlim(0, 2000)
    eksenler[1].set_title("Genlik spektrumu")
    eksenler[1].set_xlabel("Frekans (Hz)")
    eksenler[1].legend()
    eksenler[1].grid(True)
    return _kaydet(fig, "sekil_katman_c_ses.png"), hiz


def _iki_b() -> tuple[Path, tuple[int, int]]:
    d = np.zeros((32, 32))
    d[6:26, 6:26] = 1.0
    d[12:20, 12:20] = 0.5
    d[::4, :] += 0.15
    d = np.clip(d, 0.0, 1.0)
    bulanik = konvolusyon2b(d, BULANIKLASTIRMA)
    keskin = konvolusyon2b(d, KESKINLESTIRME)
    fig, eksenler = plt.subplots(1, 3, figsize=(7.6, 2.9), constrained_layout=True)
    for eksen, goruntu, ad in (
        (eksenler[0], d, "giriş"),
        (eksenler[1], bulanik, "bulanıklaştırma"),
        (eksenler[2], keskin, "keskinleştirme"),
    ):
        eksen.imshow(goruntu, cmap="gray")
        eksen.set_title(ad)
        eksen.set_xticks([])
        eksen.set_yticks([])
    fig.suptitle("2B konvolüsyon: 3×3 çekirdekler", fontsize=11)
    return _kaydet(fig, "sekil_katman_c_2b.png"), bulanik.shape


def _ornek_tablolari() -> Path:
    """Rapor tabloları için CSV çıktısı (sayıların denetlenebilirliği)."""
    x = dikdortgen(0, 4)
    h = dikdortgen(0, 4)
    y = konvolusyon(x, h, "dogrudan")
    yol = CIKTI / "ornek_dikdortgen_sonuc.csv"
    sinyal_csv_yaz(y, yol)
    return yol


def uret() -> dict[str, object]:
    """Tüm rapor şekillerini üretir ve özet bilgi döndürür."""
    _stil()
    CIKTI.mkdir(parents=True, exist_ok=True)
    bilgi: dict[str, object] = {}
    bilgi["temel"] = _temel_sinyaller()
    bilgi["dikdortgen"], bilgi["dikdortgen_y"] = _ornek_dikdortgen()
    bilgi["ustel"], bilgi["ustel_sonuc"], bilgi["ustel_kapali"] = _ornek_ustel()
    bilgi["sinus"], bilgi["sinus_genlik"] = _ornek_sinus()
    bilgi["kaymis"], bilgi["kaymis_y"] = _ornek_kaymis()
    bilgi["yanki"], bilgi["yanki_h"], bilgi["yanki_y"] = _ornek_yanki()
    bilgi["rastgele"], bilgi["rastgele_y"] = _ornek_rastgele()
    bilgi["ozellik_fark"], bilgi["ozellik_sonuc"] = _ozellik_farklari()
    bilgi["ozellik_karsilastirma"] = _ozellik_karsilastirma()
    bilgi["lti"] = _lti_figurleri()
    bilgi["lti_giris_cikis"] = _lti_giris_cikis()
    bilgi["performans"], bilgi["performans_satir"], bilgi["kesisim"] = _performans()
    bilgi["bloklu"] = _bloklu()
    bilgi["fark"], bilgi["fark_h"] = _fark_denklemi()
    bilgi["baglanti"], bilgi["baglanti_sonuc"] = _baglanti()
    bilgi["dekonvolusyon"], bilgi["dekonvolusyon_hata"] = _dekonvolusyon()
    bilgi["korelasyon"], bilgi["korelasyon_tepe"] = _korelasyon()
    bilgi["surekli"], bilgi["surekli_hata"], bilgi["surekli_dt"] = _surekli_zaman()
    bilgi["ses"], bilgi["ses_hiz"] = _ses()
    bilgi["iki_b"], bilgi["iki_b_sekil"] = _iki_b()
    bilgi["csv"] = _ornek_tablolari()
    return bilgi


def main() -> int:
    """Betik giriş noktası."""
    bilgi = uret()
    print("Rapor şekilleri üretildi:")
    for anahtar, deger in bilgi.items():
        if isinstance(deger, Path):
            print(f"  {anahtar}: {deger.relative_to(KOK)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
