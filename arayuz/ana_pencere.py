"""Ana pencere: menü, sekmeler, tema/yazı boyutu ve kısayollar."""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from types import TracebackType

from konvolusyon import __version__
from konvolusyon.sinyal import Sinyal
from konvolusyon.yardimci import gunluk_ayarla

from .ayarlar import ayarlari_kaydet, ayarlari_yukle, varsayilan_yol
from .metinler import METINLER as M
from .ortak import hata_goster
from .sekme_animasyon import AnimasyonSekmesi
from .sekme_ek_araclar import EkAraclarSekmesi
from .sekme_karsilastirma import KarsilastirmaSekmesi
from .sekme_konvolusyon import YONTEM_ESLEME, KonvolusyonSekmesi
from .sekme_lti import LTISekmesi
from .sekme_ozellikler import OzelliklerSekmesi
from .temalar import (
    MAKS_YAZI_BOYUTU,
    MIN_YAZI_BOYUTU,
    VARSAYILAN_TEMA,
    VARSAYILAN_YAZI_BOYUTU,
    stil_uygula,
)


class AnaPencere:
    """Uygulamanın kök penceresini ve sekme yönetimini kapsar."""

    def __init__(self, ayar_yolu: str | Path | None = None) -> None:
        self._ayar_yolu = (
            Path(ayar_yolu) if ayar_yolu is not None else varsayilan_yol()
        )
        self._ayarlar = ayarlari_yukle(self._ayar_yolu)
        self._tema = str(self._ayarlar.get("tema", VARSAYILAN_TEMA))
        if self._tema not in ("acik", "koyu"):
            self._tema = VARSAYILAN_TEMA
        self._yazi = int(self._ayarlar.get("yazi_boyutu", VARSAYILAN_YAZI_BOYUTU))
        self._yazi = max(MIN_YAZI_BOYUTU, min(MAKS_YAZI_BOYUTU, self._yazi))

        self.kok = tk.Tk()
        self.kok.report_callback_exception = self._beklenmeyen_hata
        self.kok.title(M["uygulama_basligi"])
        self.kok.geometry("1280x760")
        self.kok.minsize(1024, 640)
        self._tema_var = tk.StringVar(value=self._tema)
        self._durum = tk.StringVar(value=M["uygulama_altbasligi"])

        stil_uygula(self.kok, self._tema, self._yazi)
        self.sekme = self._govde_olustur()
        self._menu_olustur()
        self._kisayollar()
        self.kok.protocol("WM_DELETE_WINDOW", self.kapat)

    def _beklenmeyen_hata(
        self,
        _tur: type[BaseException],
        hata: BaseException,
        _iz: TracebackType | None,
    ) -> None:
        """Olay döngüsünde yakalanmayan her hatayı günlüğe yazar ve gösterir."""
        hata_goster(self.kok, hata)

    # ------------------------------------------------------------------
    # Kurulum
    # ------------------------------------------------------------------
    def _govde_olustur(self) -> KonvolusyonSekmesi:
        self.defter = ttk.Notebook(self.kok)
        self.defter.pack(fill="both", expand=True, padx=6, pady=(6, 0))

        varsayilan = str(self._ayarlar.get("yontem", "otomatik"))
        sekme = KonvolusyonSekmesi(
            self.defter, tema=self._tema, varsayilan_yontem=varsayilan
        )
        self.defter.add(sekme, text=M["sekme_konvolusyon"])

        self.animasyon = AnimasyonSekmesi(
            self.defter, sinyal_saglayici=self._sinyalleri_sagla, tema=self._tema
        )
        self.defter.add(self.animasyon, text=M["sekme_animasyon"])

        self.ozellikler = OzelliklerSekmesi(
            self.defter, sinyal_saglayici=self._sinyalleri_sagla, tema=self._tema
        )
        self.defter.add(self.ozellikler, text=M["sekme_ozellikler"])

        self.lti = LTISekmesi(
            self.defter,
            sinyal_saglayici=self._sinyalleri_sagla,
            tema=self._tema,
            kesik_mi=lambda: sekme.h_panel.kesik_mi,
        )
        self.defter.add(self.lti, text=M["sekme_lti"])

        self.karsilastirma = KarsilastirmaSekmesi(
            self.defter, sinyal_saglayici=self._sinyalleri_sagla, tema=self._tema
        )
        self.defter.add(self.karsilastirma, text=M["sekme_karsilastirma"])

        self.ek_araclar = EkAraclarSekmesi(
            self.defter, sinyal_saglayici=self._sinyalleri_sagla, tema=self._tema
        )
        self.defter.add(self.ek_araclar, text=M["sekme_ek_araclar"])

        self._sekmeler = (
            sekme,
            self.animasyon,
            self.ozellikler,
            self.lti,
            self.karsilastirma,
            self.ek_araclar,
        )
        self.defter.bind("<<NotebookTabChanged>>", self._sekme_degisti)

        alt = ttk.Frame(self.kok, padding=(8, 4))
        alt.pack(fill="x", side="bottom")
        ttk.Label(
            alt,
            text=f"{M['uygulama_basligi']} · v{__version__}",
            style="Soluk.TLabel",
        ).pack(side="left")
        ttk.Label(alt, textvariable=self._durum, style="Soluk.TLabel").pack(
            side="right"
        )
        return sekme

    def _sinyalleri_sagla(self) -> tuple[Sinyal, Sinyal]:
        """Ana sekmedeki ``x`` ve ``h`` sinyallerini döndürür."""
        return self.sekme.x_panel.sinyal_uret(), self.sekme.h_panel.sinyal_uret()

    def _sekme_degisti(self, _olay: object | None = None) -> None:
        """Etkin sekmeye ilk yükleme kancasını çağırır."""
        try:
            secili = self.defter.nametowidget(self.defter.select())
        except (tk.TclError, KeyError):  # pragma: no cover - pencere kapanırken
            return
        etkinles = getattr(secili, "etkinles", None)
        if callable(etkinles):
            etkinles()

    def _menu_olustur(self) -> None:
        menu = tk.Menu(self.kok)

        dosya = tk.Menu(menu, tearoff=False)
        dosya.add_command(
            label=M["menu_oturum_ac"], accelerator="Ctrl+O", command=self.sekme.oturum_ac
        )
        dosya.add_command(
            label=M["menu_oturum_kaydet"],
            accelerator="Ctrl+S",
            command=self.sekme.oturum_kaydet,
        )
        disa = tk.Menu(dosya, tearoff=False)
        disa.add_command(
            label=M["grafik_png"], command=lambda: self.sekme.grafik_kaydet("png")
        )
        disa.add_command(
            label=M["grafik_pdf"], command=lambda: self.sekme.grafik_kaydet("pdf")
        )
        disa.add_command(
            label=M["grafik_svg"], command=lambda: self.sekme.grafik_kaydet("svg")
        )
        disa.add_separator()
        disa.add_command(
            label=M["sonuc_csv"], command=lambda: self.sekme.sonuc_kaydet("csv")
        )
        disa.add_command(
            label=M["sonuc_txt"], command=lambda: self.sekme.sonuc_kaydet("txt")
        )
        disa.add_command(
            label=M["sonuc_json"], command=lambda: self.sekme.sonuc_kaydet("json")
        )
        dosya.add_cascade(label=M["menu_disa_aktar"], menu=disa)
        dosya.add_separator()
        dosya.add_command(label=M["menu_cikis"], command=self.kapat)
        menu.add_cascade(label=M["menu_dosya"], menu=dosya)

        gorunum = tk.Menu(menu, tearoff=False)
        gorunum.add_radiobutton(
            label=M["menu_tema_acik"],
            value="acik",
            variable=self._tema_var,
            command=lambda: self.tema_degistir("acik"),
        )
        gorunum.add_radiobutton(
            label=M["menu_tema_koyu"],
            value="koyu",
            variable=self._tema_var,
            command=lambda: self.tema_degistir("koyu"),
        )
        gorunum.add_separator()
        gorunum.add_command(
            label=M["menu_yazi_buyut"],
            command=lambda: self._yazi_degistir(1),
        )
        gorunum.add_command(
            label=M["menu_yazi_kucult"],
            command=lambda: self._yazi_degistir(-1),
        )
        menu.add_cascade(label=M["menu_gorunum"], menu=gorunum)

        yardim = tk.Menu(menu, tearoff=False)
        yardim.add_command(label=M["menu_kullanim"], command=self.yardim_goster)
        yardim.add_command(
            label=M["menu_konvolusyon_nedir"], command=self.konvolusyon_goster
        )
        yardim.add_separator()
        yardim.add_command(label=M["menu_hakkinda"], command=self.hakkinda_goster)
        menu.add_cascade(label=M["menu_yardim"], menu=yardim)

        self.kok.configure(menu=menu)
        self._menu = menu

    def _kisayollar(self) -> None:
        self.kok.bind("<Control-Return>", lambda _olay: self.sekme.hesapla())
        self.kok.bind("<Control-KP_Enter>", lambda _olay: self.sekme.hesapla())
        self.kok.bind("<Control-l>", lambda _olay: self.sekme.temizle())
        self.kok.bind("<Control-L>", lambda _olay: self.sekme.temizle())
        self.kok.bind("<Control-s>", lambda _olay: self.sekme.oturum_kaydet())
        self.kok.bind("<Control-S>", lambda _olay: self.sekme.oturum_kaydet())
        self.kok.bind("<Control-o>", lambda _olay: self.sekme.oturum_ac())
        self.kok.bind("<Control-O>", lambda _olay: self.sekme.oturum_ac())
        self.kok.bind("<F1>", lambda _olay: self.yardim_goster())
        self.kok.bind("<space>", self._bosluk_tuslari)

    def _bosluk_tuslari(self, olay: tk.Event | None = None) -> str | None:
        """Animasyon sekmesindeyken Space ile oynat/duraklat yapar.

        Metin giriş alanlarında boşluk tuşunun normal işlevi korunur. Odak bir
        düğmedeyse tuşu düğmenin kendisi işler; burada da işlemek Oynat
        düğmesini aynı anda iki kez tetikleyip etkisiz bırakırdı.
        """
        # Tuşu alan öğe olayın kendisinden okunur; focus_get() pencere ön
        # planda değilken None döner ve tuş iki kez işlenirdi.
        odak = getattr(olay, "widget", None) or self.kok.focus_get()
        if isinstance(odak, tk.Misc) and odak.winfo_class() in (
            "Entry",
            "TEntry",
            "TCombobox",
            "TSpinbox",
            "Text",
            "Spinbox",
            "TButton",
            "TCheckbutton",
            "TRadiobutton",
        ):
            return None
        try:
            secili = self.defter.nametowidget(self.defter.select())
        except (tk.TclError, KeyError):  # pragma: no cover - pencere kapanırken
            return None
        if secili is self.animasyon:
            self.animasyon.oynat_duraklat()
            return "break"
        return None

    # ------------------------------------------------------------------
    # Görünüm
    # ------------------------------------------------------------------
    def tema_degistir(self, tema: str) -> None:
        """Temayı değiştirir, tüm sekmeleri yeniler ve ayarı kaydeder."""
        self._tema = tema
        self._tema_var.set(tema)
        stil_uygula(self.kok, tema, self._yazi)
        for sekme in self._sekmeler:
            sekme.tema_ayarla(tema)
        self._ayarlari_kaydet()

    def _yazi_degistir(self, fark: int) -> None:
        yeni = max(MIN_YAZI_BOYUTU, min(MAKS_YAZI_BOYUTU, self._yazi + fark))
        if yeni == self._yazi:
            return
        self._yazi = yeni
        stil_uygula(self.kok, self._tema, yeni)
        for sekme in self._sekmeler:
            sekme.tema_ayarla(self._tema)
        self._ayarlari_kaydet()

    # ------------------------------------------------------------------
    # Yardım pencereleri
    # ------------------------------------------------------------------
    def _metin_penceresi(self, baslik: str, metin: str) -> None:
        pencere = tk.Toplevel(self.kok)
        pencere.title(baslik)
        pencere.geometry("660x440")
        cerceve = ttk.Frame(pencere, padding=8)
        cerceve.pack(fill="both", expand=True)
        cerceve.rowconfigure(0, weight=1)
        cerceve.columnconfigure(0, weight=1)
        kutu = tk.Text(cerceve, wrap="word", width=74, height=20)
        kutu.insert("1.0", metin)
        kutu.configure(state="disabled")
        kaydirma = ttk.Scrollbar(cerceve, orient="vertical", command=kutu.yview)
        kutu.configure(yscrollcommand=kaydirma.set)
        kutu.grid(row=0, column=0, sticky="nsew")
        kaydirma.grid(row=0, column=1, sticky="ns")
        ttk.Button(cerceve, text=M["kapat"], command=pencere.destroy).grid(
            row=1, column=0, columnspan=2, pady=(6, 0)
        )

    def yardim_goster(self) -> None:
        self._metin_penceresi(M["yardim_baslik"], M["yardim_metni"])

    def konvolusyon_goster(self) -> None:
        self._metin_penceresi(
            M["konvolusyon_nedir_baslik"], M["konvolusyon_nedir_metni"]
        )

    def hakkinda_goster(self) -> None:
        messagebox.showinfo(
            M["hakkinda_baslik"],
            M["hakkinda_metni"].format(surum=__version__),
            parent=self.kok,
        )

    # ------------------------------------------------------------------
    # Yaşam döngüsü
    # ------------------------------------------------------------------
    def _ayarlari_kaydet(self) -> None:
        self._ayarlar.update(
            {
                "tema": self._tema,
                "yazi_boyutu": self._yazi,
                "yontem": YONTEM_ESLEME.get(self.sekme.yontem.get(), "otomatik"),
            }
        )
        ayarlari_kaydet(self._ayarlar, self._ayar_yolu)

    def kapat(self) -> None:
        """Arka plan işlerini durdurup ayarları kaydederek pencereyi kapatır."""
        try:
            animasyon = getattr(self, "animasyon", None)
            if animasyon is not None:
                animasyon.durdur()
            karsilastirma = getattr(self, "karsilastirma", None)
            if karsilastirma is not None:
                karsilastirma.durdur()
        finally:
            self._ayarlari_kaydet()
            self.kok.destroy()

    def calistir(self) -> None:
        """Tk olay döngüsünü başlatır."""
        self.kok.mainloop()


def uygulama_calistir(ayar_yolu: str | Path | None = None) -> None:
    """Uygulamayı oluşturup çalıştırır (``main.py`` için kısayol)."""
    ayar = Path(ayar_yolu) if ayar_yolu is not None else varsayilan_yol()
    try:
        gunluk_ayarla(ayar.parent / "konvolusyon.log")
    except OSError as exc:  # pragma: no cover - yazılamayan ev dizini
        sys.stderr.write(f"Günlük dosyası açılamadı: {exc}\n")
    AnaPencere(ayar_yolu=ayar).calistir()
