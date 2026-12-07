"""Yeniden kullanılabilir Matplotlib grafik bileşenleri.

Bu modül Tkinter'a bağlıdır (gömülü canvas) ve yalnızca arayüz katmanında
kullanılır. Hesaplama katmanı bu modülü içe aktarmaz.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import matplotlib

matplotlib.use("TkAgg")
import numpy as np  # noqa: E402
from matplotlib.backends.backend_tkagg import (  # noqa: E402
    FigureCanvasTkAgg,
    NavigationToolbar2Tk,
)
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

from konvolusyon.sinyal import Sinyal  # noqa: E402

from .temalar import palet  # noqa: E402

_STEM_ESIGI = 1500
"""Bu uzunluğun üzerindeki sinyaller çizgi grafikle çizilir (stem yavaş)."""


def _gorunen_degerler(sinyal: Sinyal) -> tuple[np.ndarray, bool]:
    """Grafikte gösterilecek değerleri ve karmaşık olup olmadığını döndürür."""
    if np.iscomplexobj(sinyal.degerler):
        return np.asarray(sinyal.degerler.real, dtype=float), True
    return np.asarray(sinyal.degerler, dtype=float), False


def eksen_bicimlendir(
    eksen: matplotlib.axes.Axes,
    renk: dict[str, str],
    baslik: str | None = None,
    xlabel: str | None = "n",
    ylabel: str | None = "Genlik",
) -> None:
    """Eksen yüzeyi, ızgara, sıfır çizgisi ve etiketleri temaya göre ayarlar.

    Args:
        eksen: Biçimlendirilecek Matplotlib ekseni.
        renk: :func:`arayuz.temalar.palet` sözlüğü.
        baslik: Eksen başlığı (``None`` ise yazılmaz).
        xlabel: X ekseni etiketi (``None`` ise yazılmaz).
        ylabel: Y ekseni etiketi (``None`` ise yazılmaz).
    """
    eksen.set_facecolor(renk["panel"])
    eksen.grid(True, color=renk["izgara"], linewidth=0.6, alpha=0.9)
    eksen.axhline(0.0, color=renk["soluk"], linewidth=0.8)
    for kenar in eksen.spines.values():
        kenar.set_color(renk["sinir"])
    eksen.tick_params(colors=renk["on"], labelsize=8)
    if baslik:
        eksen.set_title(baslik, color=renk["on"], fontsize=9, fontweight="bold")
    if xlabel is not None:
        eksen.set_xlabel(xlabel, color=renk["on"], fontsize=8)
    if ylabel is not None:
        eksen.set_ylabel(ylabel, color=renk["on"], fontsize=8)


def _eksen_bicimlendir(eksen: matplotlib.axes.Axes, renk: dict[str, str]) -> None:
    """Geriye dönük uyumluluk için :func:`eksen_bicimlendir` sarmalayıcısı."""
    eksen_bicimlendir(eksen, renk)


class SinyalGrafigi(ttk.Frame):
    """Tek bir sinyali çubuk (stem) grafiğiyle gösteren gömülü panel."""

    def __init__(
        self,
        master: tk.Misc,
        baslik: str,
        renk_anahtari: str,
        tema: str = "acik",
        arac_cubugu: bool = True,
        yukseklik: float = 2.3,
        genislik: float = 3.4,
    ) -> None:
        super().__init__(master)
        self.baslik = baslik
        self.renk_anahtari = renk_anahtari
        self._tema = tema
        self._son: Sinyal | None = None
        self.figur = Figure(figsize=(genislik, yukseklik), dpi=100, tight_layout=True)
        self.eksen = self.figur.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figur, master=self)
        self.arac_cubugu: NavigationToolbar2Tk | None = None
        if arac_cubugu:
            self.arac_cubugu = NavigationToolbar2Tk(
                self.canvas, self, pack_toolbar=False
            )
            self.arac_cubugu.update()
            self.arac_cubugu.pack(side="bottom", fill="x")
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
        self.ciz(None)

    def tema_ayarla(self, tema: str) -> None:
        """Temayı değiştirir ve son grafiği yeniden çizer."""
        self._tema = tema
        self.ciz(self._son)

    def temizle(self) -> None:
        """Grafiği boşaltır."""
        self.ciz(None)

    def ciz(
        self,
        sinyal: Sinyal | None,
        baslik: str | None = None,
        isaretle_maks: bool = False,
    ) -> None:
        """Sinyali çizer; ``sinyal`` ``None`` ise "Veri yok" gösterir.

        Args:
            sinyal: Çizilecek sinyal.
            baslik: Eksen başlığı (verilmezse panel başlığı kullanılır).
            isaretle_maks: En büyük genliği işaretle ve etiketle.
        """
        renk = palet(self._tema)
        eksen = self.eksen
        eksen.clear()
        _eksen_bicimlendir(eksen, renk)
        self.figur.set_facecolor(renk["arka"])
        baslik = baslik or self.baslik
        eksen.set_title(baslik, color=renk["on"], fontsize=10, fontweight="bold")
        eksen.set_xlabel("n", color=renk["on"], fontsize=9)
        eksen.set_ylabel("Genlik", color=renk["on"], fontsize=9)

        if sinyal is None:
            eksen.text(
                0.5,
                0.5,
                "Veri yok",
                transform=eksen.transAxes,
                ha="center",
                va="center",
                color=renk["soluk"],
                fontsize=10,
            )
            eksen.set_xticks([])
            eksen.set_yticks([])
            self.canvas.draw_idle()
            return

        self._son = sinyal
        degerler, karmasik = _gorunen_degerler(sinyal)
        indisler = sinyal.indisler
        ana_renk = renk[self.renk_anahtari]
        if indisler.size <= _STEM_ESIGI:
            eksen.stem(
                indisler,
                degerler,
                linefmt="-",
                markerfmt="o",
                basefmt=" ",
                bottom=0.0,
            )
            for cizgi in eksen.get_lines():
                cizgi.set_color(ana_renk)
                if cizgi.get_marker() == "o":
                    cizgi.set_markerfacecolor(ana_renk)
                    cizgi.set_markeredgecolor(ana_renk)
                    cizgi.set_markersize(4)
        else:
            eksen.plot(indisler, degerler, color=ana_renk, linewidth=1.0)

        if isaretle_maks and degerler.size:
            konum = int(np.argmax(np.abs(degerler)))
            eksen.plot(
                [indisler[konum]],
                [degerler[konum]],
                marker="D",
                color=renk["vurgu"],
                markersize=7,
            )
            eksen.text(
                0.02,
                0.93,
                f"maks={degerler[konum]:.4g} (n={int(indisler[konum])})",
                transform=eksen.transAxes,
                ha="left",
                va="top",
                color=renk["vurgu"],
                fontsize=8,
            )

        eksen.margins(x=0.02, y=0.16)
        eksen.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=8))

        if karmasik:
            eksen.text(
                0.02,
                0.97,
                "(gerçek kısım)",
                transform=eksen.transAxes,
                ha="left",
                va="top",
                color=renk["soluk"],
                fontsize=8,
            )
        self.canvas.draw_idle()


def stem_ciz(
    eksen: matplotlib.axes.Axes,
    indisler: np.ndarray,
    degerler: np.ndarray,
    renk: str,
    esik: int = 1500,
    cizgi: str = "-",
    isaret: str = "o",
) -> None:
    """Tek renkli bir stem çizer; çok uzun dizilerde çizgiye düşer.

    Args:
        eksen: Çizim yapılacak eksen.
        indisler: Zaman indeksleri.
        degerler: Genlikler.
        renk: Çizgi ve işaretçi rengi.
        esik: Bu uzunluğun üzerinde ``plot`` kullanılır.
        cizgi: Stem çizgi biçimi.
        isaret: İşaretçi biçimi.
    """
    if indisler.size == 0:
        return
    if indisler.size > esik:
        eksen.plot(indisler, degerler, color=renk, linewidth=1.0)
        return
    konteyner = eksen.stem(
        indisler, degerler, linefmt=cizgi, markerfmt=isaret, basefmt=" "
    )
    konteyner.markerline.set_color(renk)
    konteyner.markerline.set_markerfacecolor(renk)
    konteyner.markerline.set_markeredgecolor(renk)
    konteyner.stemlines.set_color(renk)


class GrafikPaneli(ttk.Frame):
    """Birden çok ekseni tek gömülü figürde barındıran hafif panel.

    Sekme 2–5'te tekrar eden ``Figure``/``Canvas`` kurulumunu tek yerde
    toplar. Eksenler :attr:`eksenler` listesinde satır-satır sıralanır.
    """

    def __init__(
        self,
        master: tk.Misc,
        satir: int = 1,
        sutun: int = 1,
        tema: str = "acik",
        yukseklik: float = 2.0,
        genislik: float = 6.0,
        arac_cubugu: bool = False,
    ) -> None:
        super().__init__(master)
        self._tema = tema
        self.figur = Figure(figsize=(genislik, yukseklik), dpi=100, tight_layout=True)
        self.figur.set_facecolor(palet(tema)["arka"])
        if satir == 1 and sutun == 1:
            self.eksenler = [self.figur.add_subplot(111)]
        else:
            izgara = self.figur.subplots(satir, sutun, squeeze=False)
            self.eksenler = [eksen for satir_eksenleri in izgara for eksen in satir_eksenleri]
        self.canvas = FigureCanvasTkAgg(self.figur, master=self)
        self.arac_cubugu: NavigationToolbar2Tk | None = None
        if arac_cubugu:
            self.arac_cubugu = NavigationToolbar2Tk(
                self.canvas, self, pack_toolbar=False
            )
            self.arac_cubugu.update()
            self.arac_cubugu.pack(side="bottom", fill="x")
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

    def renk(self) -> dict[str, str]:
        """Geçerli temanın renk paletini döndürür."""
        return palet(self._tema)

    def tema_ayarla(self, tema: str) -> None:
        """Paneli yeni temaya geçirir (veriler çağıran tarafından çizilir)."""
        self._tema = tema
        self.figur.set_facecolor(palet(tema)["arka"])

    def ciz(self) -> None:
        """Tuvali yeniler."""
        self.canvas.draw_idle()

    def bosalt(self, mesaj: str = "Veri yok") -> None:
        """Tüm eksenleri temizleyip ortaya bir bilgi metni yazar."""
        renk = self.renk()
        for eksen in self.eksenler:
            eksen.clear()
            eksen_bicimlendir(eksen, renk, xlabel=None, ylabel=None)
            eksen.set_xticks([])
            eksen.set_yticks([])
            eksen.text(
                0.5,
                0.5,
                mesaj,
                transform=eksen.transAxes,
                ha="center",
                va="center",
                color=renk["soluk"],
                fontsize=9,
            )
        self.ciz()


def birlesik_figur(
    sinyaller: list[tuple[Sinyal | None, str, str]],
    tema: str,
    baslik: str = "Konvolüsyon sonucu",
) -> Figure:
    """Rapor/dışa aktarma için üç sinyali tek figürde alt alta çizer.

    Args:
        sinyaller: ``(sinyal, başlık, renk_anahtarı)`` üçlüleri.
        tema: Renk teması.
        baslik: Figürün genel başlığı.

    Returns:
        Çizilmiş :class:`matplotlib.figure.Figure`.
    """
    renk = palet(tema)
    figur = Figure(figsize=(9.0, 7.5), dpi=150, tight_layout=True)
    figur.set_facecolor(renk["arka"])
    for sira, (sinyal, ad, anahtar) in enumerate(sinyaller, start=1):
        eksen = figur.add_subplot(len(sinyaller), 1, sira)
        _eksen_bicimlendir(eksen, renk)
        eksen.set_title(ad, color=renk["on"], fontsize=10, fontweight="bold")
        eksen.set_xlabel("n", color=renk["on"], fontsize=9)
        eksen.set_ylabel("Genlik", color=renk["on"], fontsize=9)
        if sinyal is None:
            eksen.text(
                0.5,
                0.5,
                "Veri yok",
                transform=eksen.transAxes,
                ha="center",
                va="center",
                color=renk["soluk"],
            )
            continue
        degerler, _ = _gorunen_degerler(sinyal)
        eksen.stem(
            sinyal.indisler,
            degerler,
            linefmt="-",
            markerfmt="o",
            basefmt=" ",
        )
        for cizgi in eksen.get_lines():
            cizgi.set_color(renk[anahtar])
            if cizgi.get_marker() == "o":
                cizgi.set_markerfacecolor(renk[anahtar])
                cizgi.set_markeredgecolor(renk[anahtar])
                cizgi.set_markersize(4)
    figur.suptitle(baslik, color=renk["on"], fontsize=12, fontweight="bold")
    return figur
