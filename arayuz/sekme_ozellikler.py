"""Sekme 3: konvolüsyonun cebirsel özelliklerinin doğrulanması.

Ana sekmedeki ``x`` ve ``h`` ile bu sekmedeki üçüncü ``g`` sinyali kullanılır.
Tüm özellikler tek tuşla çalıştırılır; seçilen satır için iki tarafın
karşılaştırması ve fark grafiği çizilir.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import NamedTuple

import numpy as np

from konvolusyon.cekirdek import konvolusyon
from konvolusyon.dogrulama import metinden_sinyal
from konvolusyon.hatalar import KonvolusyonHatasi
from konvolusyon.ozellikler import KANITLAR, DogrulamaSonucu, hepsini_dogrula
from konvolusyon.sinyal import Sinyal

from .grafik_panelleri import GrafikPaneli, eksen_bicimlendir, stem_ciz
from .metinler import METINLER as M
from .ortak import (
    SinyalSaglayici,
    ayni_sinyal,
    hata_goster,
    hizala_cift,
    kisa_sayi,
    ondalik_oku,
    tamsayi_oku,
)
from .temalar import metin_kutusu_renklendir

KISA_ACIKLAMALAR: dict[str, str] = {
    "değişme": "x*h = h*x",
    "birleşme": "(x*h)*g = x*(h*g)",
    "dağılma": "x*(h+g) = x*h + x*g",
    "birim darbe özdeşliği": "x*δ = x",
    "kaydırma": "x*δ[n−2] = x[n−2]",
    "doğrusallık": "(2x − 0.5g)*h = 2(x*h) − 0.5(g*h)",
    "zamanla değişmezlik": "x[n−3]*h = y[n−3]",
    "toplam kuralı": "Σy = (Σx)(Σh)",
    "uzunluk kuralı": "len(y) = N + M − 1",
    "destek kayması": "destek(y) = destek(x) + destek(h)",
    "enerji (Young) eşitsizliği": "‖y‖₂ ≤ min(‖x‖₁‖h‖₂, ‖h‖₁‖x‖₂)",
}

MAKS_OZELLIK_ORNEK = 50_000
"""Bu uzunluğun üzerindeki sinyallerde özellik doğrulama uyarı verir."""


class Karsilastirma(NamedTuple):
    """Bir özelliğin iki tarafını grafik için temsil eder."""

    etiket_sol: str
    etiket_sag: str
    sol: Sinyal | None = None
    sag: Sinyal | None = None
    skaler_sol: float | None = None
    skaler_sag: float | None = None


def _konv(a: Sinyal, b: Sinyal) -> Sinyal:
    """Özellik karşılaştırmalarında hızlı yöntemi seçer."""
    if a.uzunluk * b.uzunluk <= 100_000:
        return konvolusyon(a, b, "vektor")
    return konvolusyon(a, b, "fft")


def _delta(k: int) -> Sinyal:
    return Sinyal(np.array([1.0]), k, f"δ[n-{k}]")


def _gercek(degerler: np.ndarray) -> np.ndarray:
    if np.iscomplexobj(degerler):
        return np.asarray(degerler.real, dtype=float)
    return np.asarray(degerler, dtype=float)


def _deger_metni(deger: object) -> str:
    if isinstance(deger, (float, int, np.floating, np.integer, complex)):
        return kisa_sayi(deger)
    return str(deger)


def _gercek_skaler(deger: float | complex) -> float:
    """Karmaşık bir skaleri çubuk grafikte gösterilebilecek gerçek sayıya indirger.

    Karmaşık değerlerde büyüklük kullanılır; gerçek değerlerde işaret korunur.
    """
    if isinstance(deger, complex):
        return float(abs(deger))
    return float(deger)


class OzelliklerSekmesi(ttk.Frame):
    """Özellik doğrulama sekmesi."""

    def __init__(
        self,
        master: tk.Misc,
        sinyal_saglayici: SinyalSaglayici,
        tema: str = "acik",
    ) -> None:
        super().__init__(master, padding=6)
        self._saglayici = sinyal_saglayici
        self._tema = tema
        self._x: Sinyal | None = None
        self._h: Sinyal | None = None
        self._g: Sinyal | None = None
        self._sonuclar: list[tuple[str, DogrulamaSonucu]] = []
        self._karsilastirma: Karsilastirma | None = None
        self._insa_et()

    # ------------------------------------------------------------------
    # Arayüz
    # ------------------------------------------------------------------
    def _insa_et(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        ttk.Button(
            ust, text=M["ozellik_sinyalleri_al"], command=self.sinyalleri_al
        ).pack(side="left", padx=(0, 6))

        ttk.Label(ust, text=M["ozellik_g"] + ":").pack(side="left", padx=(8, 2))
        self.g_metni = tk.StringVar(value="1, 1, 1")
        ttk.Entry(ust, textvariable=self.g_metni, width=28).pack(side="left")
        ttk.Label(ust, text=M["baslangic_kisa"] + ":").pack(side="left", padx=(6, 2))
        self.g_baslangic = tk.StringVar(value="0")
        ttk.Entry(ust, textvariable=self.g_baslangic, width=5).pack(side="left")

        ttk.Label(ust, text=M["ozellik_tolerans"] + ":").pack(side="left", padx=(8, 2))
        self.tolerans = tk.StringVar(value="1e-9")
        ttk.Entry(ust, textvariable=self.tolerans, width=8).pack(side="left")

        ttk.Button(
            ust,
            text=M["ozellik_dogrula"],
            style="Vurgu.TButton",
            command=self.dogrula,
        ).pack(side="left", padx=(10, 0))

        self._bilgi = tk.StringVar(value=M["ozellik_hazir"])
        ttk.Label(
            self, textvariable=self._bilgi, style="Soluk.TLabel", wraplength=1200
        ).grid(row=1, column=0, sticky="ew", pady=(4, 2))

        tablo_cerceve = ttk.LabelFrame(self, text=M["ozellik_tablo_baslik"], padding=4)
        tablo_cerceve.grid(row=2, column=0, sticky="ew")
        tablo_cerceve.columnconfigure(0, weight=1)
        self.tablo = ttk.Treeview(
            tablo_cerceve,
            columns=("ozellik", "fark", "sonuc", "aciklama"),
            show="headings",
            height=6,
        )
        basliklar = {
            "ozellik": M["ozellik_sutun_ad"],
            "fark": M["ozellik_sutun_fark"],
            "sonuc": M["ozellik_sutun_sonuc"],
            "aciklama": M["ozellik_sutun_aciklama"],
        }
        genislikler = {"ozellik": 220, "fark": 110, "sonuc": 80, "aciklama": 360}
        # Genişlikler 96 dpi için verilmiştir; ölçekli ekranlarda yazı büyüdüğü
        # için aynı oranda büyütülür, aksi hâlde başlıklar kesilir.
        olcek = max(1.0, float(self.winfo_fpixels("1i")) / 96.0)
        for kolon, baslik in basliklar.items():
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(
                kolon,
                width=round(genislikler[kolon] * olcek),
                anchor="w",
                stretch=kolon == "aciklama",
            )
        self.tablo.grid(row=0, column=0, sticky="ew")
        kaydirma = ttk.Scrollbar(
            tablo_cerceve, orient="vertical", command=self.tablo.yview
        )
        kaydirma.grid(row=0, column=1, sticky="ns")
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.bind("<<TreeviewSelect>>", self._secim_degisti)

        alt = ttk.Frame(self)
        alt.grid(row=3, column=0, sticky="nsew", pady=(6, 0))
        alt.columnconfigure(0, weight=3)
        alt.columnconfigure(1, weight=2)
        alt.rowconfigure(0, weight=1)
        self._grafik = GrafikPaneli(
            alt, satir=2, sutun=1, tema=self._tema, yukseklik=3.8, genislik=5.0
        )
        self._grafik.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self._grafik.bosalt(M["ozellik_sec"])

        kanit_cerceve = ttk.LabelFrame(alt, text=M["ozellik_kanit"], padding=4)
        kanit_cerceve.grid(row=0, column=1, sticky="nsew")
        kanit_cerceve.rowconfigure(0, weight=1)
        kanit_cerceve.columnconfigure(0, weight=1)
        self._kanit = tk.Text(kanit_cerceve, wrap="word", width=44, height=12, state="disabled")
        self._kanit.grid(row=0, column=0, sticky="nsew")
        metin_kutusu_renklendir(self._kanit, self._tema)
        kaydirma2 = ttk.Scrollbar(
            kanit_cerceve, orient="vertical", command=self._kanit.yview
        )
        kaydirma2.grid(row=0, column=1, sticky="ns")
        self._kanit.configure(yscrollcommand=kaydirma2.set)

    # ------------------------------------------------------------------
    # Sinyaller
    # ------------------------------------------------------------------
    def sinyalleri_al(self) -> None:
        """Ana sekmedeki ``x`` ve ``h`` sinyallerini alır."""
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi as exc:
            self._x = self._h = None
            self._sonuclari_temizle()
            self._bilgi.set(str(exc))
            return
        self._x, self._h = x, h
        self._sonuclari_temizle()
        self._bilgi.set(
            M["ozellik_sinyal_bilgi"].format(
                n=x.uzunluk, m=h.uzunluk, ax=x.baslangic, ah=h.baslangic
            )
        )

    def _sonuclari_temizle(self) -> None:
        """Önceki sinyallere ait tablo, grafik ve kanıt metnini siler."""
        self._sonuclar = []
        self._karsilastirma = None
        self.tablo.delete(*self.tablo.get_children())
        self._grafik.bosalt(M["ozellik_sec"])
        self._kanit.configure(state="normal")
        self._kanit.delete("1.0", "end")
        self._kanit.configure(state="disabled")

    def _g_sinyali(self) -> Sinyal:
        baslangic = tamsayi_oku(self.g_baslangic.get(), M["baslangic_kisa"])
        return metinden_sinyal(self.g_metni.get(), baslangic=baslangic, ad="g")

    def dogrula(self) -> list[tuple[str, DogrulamaSonucu]]:
        """Tüm özellikleri çalıştırır, tabloyu doldurur ve sonuçları döndürür."""
        if self._x is None or self._h is None:
            self.sinyalleri_al()
            if self._x is None or self._h is None:
                return []
        try:
            g = self._g_sinyali()
            tolerans = ondalik_oku(self.tolerans.get(), M["ozellik_tolerans"])
            if tolerans < 0:
                raise KonvolusyonHatasi(M["ozellik_tolerans"] + " negatif olamaz.")
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return []

        x, h = self._x, self._h
        if max(x.uzunluk, h.uzunluk, g.uzunluk) > MAKS_OZELLIK_ORNEK:
            self._bilgi.set(M["ozellik_cok_uzun"].format(maks=MAKS_OZELLIK_ORNEK))
        self._g = g
        try:
            self._sonuclar = hepsini_dogrula(x, h, g, tolerans)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return []

        self.tablo.delete(*self.tablo.get_children())
        gecen = 0
        for ad, sonuc in self._sonuclar:
            gecen += int(sonuc.gecti)
            self.tablo.insert(
                "",
                "end",
                values=(
                    ad,
                    f"{sonuc.maksimum_fark:.3g}",
                    M["ozellik_gecerli"] if sonuc.gecti else M["ozellik_kaldi"],
                    KISA_ACIKLAMALAR.get(ad, ""),
                ),
            )
        if gecen == len(self._sonuclar):
            self._bilgi.set(M["ozellik_basarili"].format(n=gecen))
        else:
            self._bilgi.set(
                M["ozellik_basarisiz"].format(
                    n=len(self._sonuclar), k=len(self._sonuclar) - gecen
                )
            )
        ilk = self.tablo.get_children()
        if ilk:
            self.tablo.selection_set(ilk[0])
            self.tablo.focus(ilk[0])
            self._secim_degisti()
        return self._sonuclar

    # ------------------------------------------------------------------
    # Ayrıntı ve grafik
    # ------------------------------------------------------------------
    def _secim_degisti(self, _olay: object | None = None) -> None:
        secili = self.tablo.selection()
        if not secili or self._x is None or self._h is None or self._g is None:
            return
        ad = str(self.tablo.item(secili[0], "values")[0])
        sonuc = next((s for a, s in self._sonuclar if a == ad), None)
        if sonuc is None:
            return
        self._karsilastirma = self._karsilastir(ad)
        self._kanit_yaz(ad, sonuc)
        self._ciz()

    def _karsilastir(self, ad: str) -> Karsilastirma:
        x, h, g = self._x, self._h, self._g
        assert x is not None and h is not None and g is not None
        if ad == "değişme":
            return Karsilastirma("x*h", "h*x", _konv(x, h), _konv(h, x))
        if ad == "birleşme":
            return Karsilastirma(
                "(x*h)*g", "x*(h*g)", _konv(_konv(x, h), g), _konv(x, _konv(h, g))
            )
        if ad == "dağılma":
            return Karsilastirma(
                "x*(h+g)", "x*h + x*g",
                _konv(x, h.topla(g)),
                _konv(x, h).topla(_konv(x, g)),
            )
        if ad == "birim darbe özdeşliği":
            return Karsilastirma("x*δ", "x", _konv(x, _delta(0)), x)
        if ad == "kaydırma":
            return Karsilastirma("x*δ[n−2]", "x[n−2]", _konv(x, _delta(2)), x.kaydir(2))
        if ad == "doğrusallık":
            sol = _konv(x.olcekle(2.0).topla(g.olcekle(-0.5)), h)
            sag = _konv(x, h).olcekle(2.0).topla(_konv(g, h).olcekle(-0.5))
            return Karsilastirma("(2x−0.5g)*h", "2(x*h)−0.5(g*h)", sol, sag)
        if ad == "zamanla değişmezlik":
            return Karsilastirma(
                "x[n−3]*h", "y[n−3]", _konv(x.kaydir(3), h), _konv(x, h).kaydir(3)
            )
        if ad == "toplam kuralı":
            y = _konv(x, h)
            return Karsilastirma(
                "Σy", "(Σx)(Σh)",
                skaler_sol=_gercek_skaler(y.toplam),
                skaler_sag=_gercek_skaler(x.toplam * h.toplam),
            )
        if ad == "uzunluk kuralı":
            y = _konv(x, h)
            return Karsilastirma(
                "len(y)", "N + M − 1",
                skaler_sol=float(y.uzunluk),
                skaler_sag=float(x.uzunluk + h.uzunluk - 1),
            )
        if ad == "destek kayması":
            y = _konv(x, h)
            return Karsilastirma(
                "y başlangıcı", "a_x + a_h",
                skaler_sol=float(y.baslangic),
                skaler_sag=float(x.baslangic + h.baslangic),
            )
        # enerji (Young) eşitsizliği
        y = _konv(x, h)
        young_sol = float(np.sqrt(y.enerji))
        x_l1 = float(np.sum(np.abs(x.degerler)))
        h_l1 = float(np.sum(np.abs(h.degerler)))
        young_sag = min(
            x_l1 * float(np.sqrt(h.enerji)), h_l1 * float(np.sqrt(x.enerji))
        )
        return Karsilastirma(
            "‖y‖₂", "Young sınırı", skaler_sol=young_sol, skaler_sag=young_sag
        )

    def _kanit_yaz(self, ad: str, sonuc: DogrulamaSonucu) -> None:
        ayrinti = ", ".join(
            f"{anahtar}={_deger_metni(deger)}" for anahtar, deger in sonuc.ayrinti.items()
        )
        metin = (
            f"{ad}\n"
            f"Sonuç: {'GEÇTİ' if sonuc.gecti else 'KALDI'}\n"
            f"Maksimum fark: {sonuc.maksimum_fark:.6g}\n\n"
            f"{KANITLAR.get(ad, '')}\n\n"
            f"Ayrıntı: {ayrinti}"
        )
        self._kanit.configure(state="normal")
        self._kanit.delete("1.0", "end")
        self._kanit.insert("1.0", metin)
        self._kanit.configure(state="disabled")

    def _ciz(self) -> None:
        karsilastirma = self._karsilastirma
        renk = self._grafik.renk()
        karsilastirma_ekseni, fark_ekseni = self._grafik.eksenler
        if karsilastirma is None:
            self._grafik.bosalt(M["ozellik_sec"])
            return
        karsilastirma_ekseni.clear()
        fark_ekseni.clear()

        if karsilastirma.sol is not None and karsilastirma.sag is not None:
            indisler, sol, sag = hizala_cift(karsilastirma.sol, karsilastirma.sag)
            eksen_bicimlendir(
                karsilastirma_ekseni,
                renk,
                baslik=f"{karsilastirma.etiket_sol}  ve  {karsilastirma.etiket_sag}",
                xlabel="n",
                ylabel="Genlik",
            )
            sol_g = _gercek(sol)
            sag_g = _gercek(sag)
            stem_ciz(karsilastirma_ekseni, indisler, sol_g, renk["x"], cizgi="-", isaret="o")
            stem_ciz(
                karsilastirma_ekseni,
                indisler,
                sag_g,
                renk["h"],
                cizgi="--",
                isaret="s",
            )
            karsilastirma_ekseni.plot(
                [], [], color=renk["x"], marker="o", label=karsilastirma.etiket_sol
            )
            karsilastirma_ekseni.plot(
                [], [], color=renk["h"], marker="s", label=karsilastirma.etiket_sag
            )
            karsilastirma_ekseni.legend(
                loc="upper right", fontsize=7, frameon=False, labelcolor=renk["on"]
            )

            fark = np.abs(sol - sag)
            eksen_bicimlendir(
                fark_ekseni,
                renk,
                baslik=M["ozellik_fark_grafigi"],
                xlabel="n",
                ylabel="|fark|",
            )
            fark_ekseni.plot(indisler, fark, color=renk["vurgu"], linewidth=1.0)
            if fark.size:
                fark_ekseni.text(
                    0.02,
                    0.92,
                    f"maks |fark| = {float(np.max(fark)):.3g}",
                    transform=fark_ekseni.transAxes,
                    color=renk["vurgu"],
                    fontsize=8,
                    va="top",
                )
        else:
            sol_deger = karsilastirma.skaler_sol or 0.0
            sag_deger = karsilastirma.skaler_sag or 0.0
            eksen_bicimlendir(
                karsilastirma_ekseni,
                renk,
                baslik=M["ozellik_skaler_baslik"],
                xlabel="",
                ylabel=karsilastirma.etiket_sol,
            )
            cubuklar = karsilastirma_ekseni.bar(
                [0, 1], [sol_deger, sag_deger], color=[renk["x"], renk["h"]], width=0.55
            )
            karsilastirma_ekseni.set_xticks([0, 1])
            karsilastirma_ekseni.set_xticklabels(
                [karsilastirma.etiket_sol, karsilastirma.etiket_sag]
            )
            for cubuk, deger in zip(cubuklar, (sol_deger, sag_deger), strict=False):
                karsilastirma_ekseni.text(
                    cubuk.get_x() + cubuk.get_width() / 2,
                    cubuk.get_height(),
                    f"{deger:.4g}",
                    ha="center",
                    va="bottom",
                    color=renk["on"],
                    fontsize=8,
                )
            eksen_bicimlendir(
                fark_ekseni,
                renk,
                baslik=M["ozellik_fark_grafigi"],
                xlabel=None,
                ylabel=None,
            )
            fark_ekseni.set_xticks([])
            fark_ekseni.set_yticks([])
            fark_ekseni.text(
                0.5,
                0.5,
                f"|fark| = {abs(sol_deger - sag_deger):.4g}",
                transform=fark_ekseni.transAxes,
                ha="center",
                va="center",
                color=renk["vurgu"],
                fontsize=9,
            )
        self._grafik.ciz()

    # ------------------------------------------------------------------
    # Tema / yaşam döngüsü
    # ------------------------------------------------------------------
    def tema_ayarla(self, tema: str) -> None:
        """Paneli yeni temayla yeniden çizer."""
        self._tema = tema
        self._grafik.tema_ayarla(tema)
        metin_kutusu_renklendir(self._kanit, tema)
        if self._karsilastirma is not None:
            self._ciz()
        else:
            self._grafik.bosalt(M["ozellik_sec"])

    def etkinles(self) -> None:
        """Sekme görünür olduğunda, girdi değiştiyse sinyalleri tazeler."""
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi:
            self.sinyalleri_al()
            return
        if not (ayni_sinyal(x, self._x) and ayni_sinyal(h, self._h)):
            self.sinyalleri_al()

    def destroy(self) -> None:  # noqa: D401 - Tk yaşam döngüsü
        super().destroy()
