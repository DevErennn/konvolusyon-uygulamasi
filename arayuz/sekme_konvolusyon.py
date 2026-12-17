"""Ana konvolüsyon sekmesi (Katman A çekirdeği).

Sinyal girişi, yöntem seçimi, hesaplama (arka planda), üç grafik, sonuç
tablosu ve dışa aktarma tek ekranda toplanmıştır.
"""

from __future__ import annotations

import queue
import threading
import time
import tkinter as tk
from functools import partial
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any

import numpy as np

from konvolusyon.cekirdek import Olcum, konvolusyon
from konvolusyon.dosya_io import (
    oturum_json_oku,
    oturum_json_yaz,
    sinyal_csv_yaz,
    sinyal_json_yaz,
)
from konvolusyon.hatalar import KonvolusyonHatasi, YontemHatasi
from konvolusyon.sinyal import Sinyal

from .grafik_panelleri import SinyalGrafigi, birlesik_figur
from .metinler import METINLER as M
from .ortak import ayni_sinyal, hata_goster, kisa_sayi
from .sinyal_girisi import SinyalGirisPaneli, sinyal_metni

YONTEM_ESLEME: dict[str, str] = {
    "Otomatik": "otomatik",
    "Doğrudan toplam": "dogrudan",
    "Vektörleştirilmiş": "vektor",
    "Toeplitz matris": "toeplitz",
    "Dairesel": "dairesel",
    "FFT tabanlı": "fft",
}
YONTEM_TERS = {deger: anahtar for anahtar, deger in YONTEM_ESLEME.items()}

ISLEM_SINIRLARI: dict[str, int] = {
    "dogrudan": 30_000_000,
    "toeplitz": 60_000_000,
    "dairesel": 2_000_000_000,
}
"""Arayüzde izin verilen en fazla işlem (Toeplitz'de matris elemanı) sayısı.

Sınır aşılırsa uygulama dakikalarca kilitlenmek yerine FFT'yi önerir.
"""


def _sinir_kontrol(x: Sinyal, h: Sinyal, yontem: str) -> None:
    n, m = x.uzunluk, h.uzunluk
    maliyet = {
        "dogrudan": n * m,
        "toeplitz": (n + m - 1) * n,
        "dairesel": (n + m - 1) ** 2,
    }.get(yontem, 0)
    if maliyet > ISLEM_SINIRLARI.get(yontem, maliyet):
        raise YontemHatasi(
            M["yontem_cok_yavas"].format(n=n, m=m, yontem=YONTEM_TERS[yontem])
        )


ORNEKLER: dict[str, tuple[str, int, str, int]] = {
    "Dikdörtgen * Dikdörtgen": ("1, 1, 1, 1", 0, "1, 1, 1", 0),
    "Üstel * Basamak": ("1, 0.5, 0.25, 0.125, 0.0625", 0, "1, 1, 1, 1, 1", 0),
    "Gecikmiş darbe": ("1, 2, 3, 2, 1", 0, "0, 0, 1", 0),
    "Negatif başlangıç": ("1, 2, 3", -2, "1, 1", 1),
    "Sinüs * Hareketli ortalama": (
        "0, 0.588, 0.951, 0.951, 0.588, 0, -0.588, -0.951, -0.951, -0.588",
        0,
        "0.2, 0.2, 0.2, 0.2, 0.2",
        0,
    ),
    "İki darbeli yankı": ("1, 2, 3, 4, 5", 0, "1, 0, 0, 0.5", 0),
}


class KonvolusyonSekmesi(ttk.Frame):
    """Katman A'nın ana ekranı."""

    def __init__(
        self,
        master: tk.Misc,
        tema: str = "acik",
        varsayilan_yontem: str = "otomatik",
    ) -> None:
        super().__init__(master, padding=6)
        self._tema = tema
        self._varsayilan_yontem = varsayilan_yontem
        self._son_x: Sinyal | None = None
        self._son_h: Sinyal | None = None
        self._son_y: Sinyal | None = None
        self._son_olcum: Olcum | None = None
        self._satirlar: list[tuple[int, str, float]] = []
        self._calisiyor = False
        self._is_no = 0
        self._yok_edildi = False
        self._kuyruk: queue.Queue[tuple[int, str, Any]] = queue.Queue()
        self._son_dizin = Path.cwd()
        self._insa_et()

    # ------------------------------------------------------------------
    # Arayüz kurulumu
    # ------------------------------------------------------------------
    def _insa_et(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        giris = ttk.Frame(self)
        giris.grid(row=0, column=0, sticky="ew")
        giris.columnconfigure(0, weight=1)
        giris.columnconfigure(1, weight=1)
        self.x_panel = SinyalGirisPaneli(
            giris,
            "x[n]",
            baslangic=0,
            metin="1, 2, 3, 2, 1",
            on_degisim=self._onizleme,
        )
        self.x_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        self.h_panel = SinyalGirisPaneli(
            giris,
            "h[n]",
            baslangic=0,
            metin="1, 1, 1",
            on_degisim=self._onizleme,
        )
        self.h_panel.grid(row=0, column=1, sticky="nsew")

        kontrol = ttk.Frame(self)
        kontrol.grid(row=1, column=0, sticky="ew", pady=6)
        ttk.Label(kontrol, text=M["yontem"] + ":").pack(side="left")
        self.yontem = tk.StringVar(
            value=YONTEM_TERS.get(self._varsayilan_yontem, "Otomatik")
        )
        self.yontem_kutusu = ttk.Combobox(
            kontrol,
            textvariable=self.yontem,
            values=list(YONTEM_ESLEME),
            state="readonly",
            width=20,
        )
        self.yontem_kutusu.pack(side="left", padx=(4, 10))

        self._hesapla_dugme = ttk.Button(
            kontrol,
            text=M["hesapla"],
            style="Vurgu.TButton",
            command=self._hesapla_baslat,
        )
        self._hesapla_dugme.pack(side="left", padx=(0, 4))
        ttk.Button(kontrol, text=M["temizle"], command=self.temizle).pack(
            side="left", padx=4
        )
        ttk.Button(kontrol, text=M["degistir"], command=self.x_h_degistir).pack(
            side="left", padx=4
        )

        self._ornek_menu = tk.Menu(self, tearoff=False)
        for ad in ORNEKLER:
            self._ornek_menu.add_command(
                label=ad, command=partial(self.ornek_yukle, ad)
            )
        ornek_dugme = ttk.Menubutton(kontrol, text=M["ornek_yukle"])
        ornek_dugme["menu"] = self._ornek_menu
        ornek_dugme.pack(side="left", padx=4)

        self._disa_menu = tk.Menu(self, tearoff=False)
        self._disa_menu.add_command(
            label=M["grafik_png"], command=lambda: self.grafik_kaydet("png")
        )
        self._disa_menu.add_command(
            label=M["grafik_pdf"], command=lambda: self.grafik_kaydet("pdf")
        )
        self._disa_menu.add_command(
            label=M["grafik_svg"], command=lambda: self.grafik_kaydet("svg")
        )
        self._disa_menu.add_separator()
        self._disa_menu.add_command(
            label=M["sonuc_csv"], command=lambda: self.sonuc_kaydet("csv")
        )
        self._disa_menu.add_command(
            label=M["sonuc_txt"], command=lambda: self.sonuc_kaydet("txt")
        )
        self._disa_menu.add_command(
            label=M["sonuc_json"], command=lambda: self.sonuc_kaydet("json")
        )
        self._disa_menu.add_separator()
        self._disa_menu.add_command(
            label=M["oturum_json"], command=self.oturum_kaydet
        )
        disa_dugme = ttk.Menubutton(kontrol, text=M["disa_aktar"])
        disa_dugme["menu"] = self._disa_menu
        disa_dugme.pack(side="left", padx=4)

        self.ilerleme = ttk.Progressbar(
            kontrol, mode="determinate", length=90, value=0
        )
        self.ilerleme.pack(side="right", padx=(6, 0))
        self.iptal_dugme = ttk.Button(
            kontrol, text=M["iptal"], command=self._iptal_et, state="disabled"
        )
        self.iptal_dugme.pack(side="right", padx=(6, 0))

        grafikler = ttk.Frame(self)
        grafikler.grid(row=2, column=0, sticky="nsew")
        for sutun in range(3):
            grafikler.columnconfigure(sutun, weight=1)
        grafikler.rowconfigure(0, weight=1)
        self.g_x = SinyalGrafigi(grafikler, "x[n]", "x", tema=self._tema)
        self.g_x.grid(row=0, column=0, sticky="nsew", padx=(0, 3))
        self.g_h = SinyalGrafigi(grafikler, "h[n]", "h", tema=self._tema)
        self.g_h.grid(row=0, column=1, sticky="nsew", padx=3)
        self.g_y = SinyalGrafigi(grafikler, "y[n]", "y", tema=self._tema)
        self.g_y.grid(row=0, column=2, sticky="nsew", padx=(3, 0))

        alt = ttk.Frame(self)
        alt.grid(row=3, column=0, sticky="ew", pady=(6, 0))
        alt.columnconfigure(0, weight=1)
        tablo_cerceve = ttk.LabelFrame(
            alt, text=M["sonuc_tablosu"], padding=4
        )
        tablo_cerceve.grid(row=0, column=0, sticky="ew")
        tablo_cerceve.columnconfigure(0, weight=1)
        self.tablo = ttk.Treeview(
            tablo_cerceve,
            columns=("n", "y"),
            show="headings",
            height=5,
            selectmode="extended",
        )
        self.tablo.heading("n", text=M["sutun_n"], command=lambda: self._sirala("n"))
        self.tablo.heading("y", text=M["sutun_y"], command=lambda: self._sirala("y"))
        self.tablo.column("n", width=80, anchor="center", stretch=False)
        self.tablo.column("y", width=160, anchor="center")
        self.tablo.grid(row=0, column=0, sticky="nsew")
        kaydirma = ttk.Scrollbar(
            tablo_cerceve, orient="vertical", command=self.tablo.yview
        )
        kaydirma.grid(row=0, column=1, sticky="ns")
        self.tablo.configure(yscrollcommand=kaydirma.set)
        ttk.Button(
            tablo_cerceve, text=M["kopyala"], command=self._kopyala
        ).grid(row=0, column=2, sticky="n", padx=(6, 0))

        self.durum = tk.StringVar(value=M["durum_hazir"])
        ttk.Label(
            alt, textvariable=self.durum, style="Soluk.TLabel", wraplength=1200
        ).grid(row=1, column=0, sticky="ew", pady=(4, 0))

        self._onizleme()

    # ------------------------------------------------------------------
    # Önizleme ve hesaplama
    # ------------------------------------------------------------------
    def _onizleme(self) -> None:
        sinyaller = []
        for panel, grafik in ((self.x_panel, self.g_x), (self.h_panel, self.g_h)):
            sinyal = panel.sinyal_uret_veya_none()
            if sinyal is not None:
                grafik.ciz(sinyal)
            elif panel.bos_mu:
                grafik.temizle()
            sinyaller.append(sinyal)
        if (
            self._son_y is not None
            and not self._calisiyor
            and not self._sonuc_guncel_mi(*sinyaller)
        ):
            self.durum.set(M["girdi_degisti"])

    def _sonuc_guncel_mi(self, x: Sinyal | None, h: Sinyal | None) -> bool:
        """Eldeki ``y``, verilen ``x`` ve ``h`` çiftinden mi hesaplandı?"""
        return (
            self._son_y is not None
            and ayni_sinyal(x, self._son_x)
            and ayni_sinyal(h, self._son_h)
        )

    def _yontem_anahtari(self) -> str:
        return YONTEM_ESLEME.get(self.yontem.get(), "otomatik")

    def hesapla_senkron(self) -> Sinyal:
        """Sinyalleri okuyup konvolüsyonu ana iş parçacığında hesaplar.

        Testler ve kısa girişler için kullanılır. Hatalar çağırana iletilir.
        """
        x = self.x_panel.sinyal_uret()
        h = self.h_panel.sinyal_uret()
        _sinir_kontrol(x, h, self._yontem_anahtari())
        basla = time.perf_counter()
        y, olcum = konvolusyon(x, h, self._yontem_anahtari(), olc=True)
        sure = (time.perf_counter() - basla) * 1000.0
        self._guncelle_sonuc(x, h, y, olcum, sure)
        return y

    def _hesapla_baslat(self) -> None:
        if self._calisiyor:
            return
        try:
            x = self.x_panel.sinyal_uret()
            h = self.h_panel.sinyal_uret()
            yontem = self._yontem_anahtari()
            _sinir_kontrol(x, h, yontem)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        self._calisiyor = True
        self._is_no += 1
        self._hesapla_dugme.configure(state="disabled")
        self.iptal_dugme.configure(state="normal")
        self.ilerleme.configure(mode="indeterminate")
        self.ilerleme.start(12)
        self.durum.set(M["hesaplaniyor"])
        threading.Thread(
            target=self._isci, args=(self._is_no, x, h, yontem), daemon=True
        ).start()
        self.after(60, self._kuyruk_kontrol)

    def _isci(self, is_no: int, x: Sinyal, h: Sinyal, yontem: str) -> None:
        try:
            basla = time.perf_counter()
            y, olcum = konvolusyon(x, h, yontem, olc=True)
            sure = (time.perf_counter() - basla) * 1000.0
            self._kuyruk.put((is_no, "ok", (x, h, y, olcum, sure)))
        except Exception as exc:  # noqa: BLE001 - arayüze raporlanacak
            self._kuyruk.put((is_no, "hata", exc))

    def _kuyruk_kontrol(self) -> None:
        if self._yok_edildi or not self._calisiyor:
            return
        try:
            is_no, tur, veri = self._kuyruk.get_nowait()
        except queue.Empty:
            self.after(60, self._kuyruk_kontrol)
            return
        if is_no != self._is_no:  # iptal edilmiş eski işin gecikmiş sonucu
            self.after(0, self._kuyruk_kontrol)
            return
        self._bitir()
        if tur == "ok":
            x, h, y, olcum, sure = veri
            self._guncelle_sonuc(x, h, y, olcum, sure)
        else:
            hata_goster(self, veri)
            self.durum.set(M["durum_hazir"])

    def _bitir(self) -> None:
        self._calisiyor = False
        self.ilerleme.stop()
        # Boştayken yarım kalmış bir çubuk "hâlâ çalışıyor" izlenimi vermesin.
        self.ilerleme.configure(mode="determinate", value=0)
        self._hesapla_dugme.configure(state="normal")
        self.iptal_dugme.configure(state="disabled")

    def _iptal_et(self) -> None:
        """Süren hesabı bırakır; arayüz hemen yeniden kullanılabilir.

        İş parçacığı zorla durdurulamaz; iş numarası değiştiği için geç gelen
        sonucu yok sayılır.
        """
        if self._calisiyor:
            self._is_no += 1
            self._bitir()
            self.durum.set(M["iptal_edildi"])

    def hesapla(self) -> None:
        """Hesapla düğmesinin genel arayüzü (kısayollar ve menü için)."""
        self._hesapla_baslat()

    def _guncelle_sonuc(
        self,
        x: Sinyal,
        h: Sinyal,
        y: Sinyal,
        olcum: Olcum,
        sure_ms: float,
    ) -> None:
        self._son_x, self._son_h, self._son_y = x, h, y
        self._son_olcum = olcum
        self.g_x.ciz(x, "x[n]")
        self.g_h.ciz(h, "h[n]")
        self.g_y.ciz(y, "y[n]", isaretle_maks=True)
        self._tablo_doldur(y)
        konum = int(np.argmax(np.abs(y.degerler)))
        self.durum.set(
            M["durum_ozet"].format(
                yontem=YONTEM_TERS.get(olcum.yontem, olcum.yontem),
                sure=sure_ms,
                n=x.uzunluk,
                m=h.uzunluk,
                uzunluk=y.uzunluk,
                bas=y.baslangic,
                son=y.bitis,
                maks=kisa_sayi(y.degerler[konum]),
                maks_n=int(y.indisler[konum]),
                toplam=kisa_sayi(y.toplam),
                enerji=kisa_sayi(y.enerji),
            )
            + (
                M["alt_tasma"]
                if not y.degerler.any() and x.degerler.any() and h.degerler.any()
                else ""
            )
        )

    # ------------------------------------------------------------------
    # Sonuç tablosu
    # ------------------------------------------------------------------
    def _tablo_doldur(self, y: Sinyal) -> None:
        self._satirlar = []
        for n, deger in zip(y.indisler, y.degerler, strict=False):
            if np.iscomplexobj(deger):
                karmasik = complex(deger)
                metin = f"{karmasik.real:.10g}{karmasik.imag:+.10g}j"
                anahtar = float(abs(karmasik))
            else:
                metin = f"{float(deger):.10g}"
                anahtar = float(deger)
            self._satirlar.append((int(n), metin, anahtar))
        self._sirala("n")

    def _sirala(self, anahtar: str) -> None:
        if anahtar == "y":
            sirali = sorted(self._satirlar, key=lambda satir: satir[2])
        else:
            sirali = sorted(self._satirlar, key=lambda satir: satir[0])
        self.tablo.delete(*self.tablo.get_children())
        for n, metin, _ in sirali:
            self.tablo.insert("", "end", values=(n, metin))

    def _kopyala(self) -> None:
        secili = self.tablo.selection()
        satirlar = (
            [self.tablo.item(oge, "values") for oge in secili]
            if secili
            else [self.tablo.item(oge, "values") for oge in self.tablo.get_children()]
        )
        if not satirlar:
            return
        metin = "\n".join(
            f"{deger[0]}\t{deger[1]}" for deger in satirlar if len(deger) >= 2
        )
        self.clipboard_clear()
        self.clipboard_append(metin)
        self.durum.set(M["tablo_kopyalandi"].format(n=len(satirlar)))

    # ------------------------------------------------------------------
    # Eylemler
    # ------------------------------------------------------------------
    def temizle(self) -> None:
        """Girişleri, grafikleri ve sonuçları sıfırlar; süren hesabı bırakır."""
        self._iptal_et()
        self.x_panel.temizle()
        self.h_panel.temizle()
        self._son_x = self._son_h = self._son_y = None
        self._son_olcum = None
        self._satirlar = []
        self.tablo.delete(*self.tablo.get_children())
        self.g_x.temizle()
        self.g_h.temizle()
        self.g_y.temizle()
        self.durum.set(M["durum_hazir"])

    def x_h_degistir(self) -> None:
        """x ve h sinyallerinin rollerini değiştirir (kaynak türü korunur)."""
        x_durumu, h_durumu = self.x_panel.durum_al(), self.h_panel.durum_al()
        self.x_panel.durum_yukle(h_durumu)
        self.h_panel.durum_yukle(x_durumu)
        self._onizleme()

    def ornek_yukle(self, ad: str) -> None:
        """Adlandırılmış örneği panellere yükler."""
        if ad not in ORNEKLER:
            return
        x_metin, x_bas, h_metin, h_bas = ORNEKLER[ad]
        self.x_panel.set_metin(x_metin, x_bas)
        self.h_panel.set_metin(h_metin, h_bas)
        self._onizleme()

    # ------------------------------------------------------------------
    # Dosya işlemleri
    # ------------------------------------------------------------------
    def _dizin(self) -> str:
        return str(self._son_dizin)

    def _guncelle_dizin(self, yol: str) -> None:
        if yol:
            self._son_dizin = Path(yol).parent

    def oturum_kaydet(self) -> None:
        """x, h ve (bu girdilere aitse) y sinyalini JSON oturumu olarak kaydeder."""
        try:
            x = self.x_panel.sinyal_uret()
            h = self.h_panel.sinyal_uret()
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        yol = filedialog.asksaveasfilename(
            title=M["menu_oturum_kaydet"],
            initialdir=self._dizin(),
            defaultextension=".json",
            filetypes=[("JSON oturumu", "*.json")],
        )
        if not yol:
            return
        try:
            y = self._son_y if self._sonuc_guncel_mi(x, h) else None
            oturum_json_yaz(x, h, y, yol)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        self._guncelle_dizin(yol)
        self.durum.set(M["oturum_kaydedildi"].format(yol=yol))

    def oturum_ac(self) -> None:
        """Daha önce kaydedilmiş bir oturumu yükler ve yeniden hesaplar."""
        yol = filedialog.askopenfilename(
            title=M["menu_oturum_ac"],
            initialdir=self._dizin(),
            filetypes=[("JSON oturumu", "*.json")],
        )
        if not yol:
            return
        try:
            veri = oturum_json_oku(yol)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        self.x_panel.set_metin(sinyal_metni(veri["x"]), veri["x"].baslangic)
        self.h_panel.set_metin(sinyal_metni(veri["h"]), veri["h"].baslangic)
        self._guncelle_dizin(yol)
        self._onizleme()
        try:
            self.hesapla_senkron()
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        self.durum.set(M["oturum_acildi"].format(yol=yol))

    def grafik_kaydet(self, bicim: str) -> None:
        """Üç grafiği tek figürde PNG/PDF/SVG olarak kaydeder."""
        if self._son_y is None:
            messagebox.showwarning(M["uyari"], M["hazir_degil"], parent=self)
            return
        yol = filedialog.asksaveasfilename(
            title=M["disa_aktar"],
            initialdir=self._dizin(),
            defaultextension=f".{bicim}",
            filetypes=[(bicim.upper(), f"*.{bicim}")],
        )
        if not yol:
            return
        figur = birlesik_figur(
            [
                (self._son_x, "x[n]", "x"),
                (self._son_h, "h[n]", "h"),
                (self._son_y, "y[n]", "y"),
            ],
            tema=self._tema,
        )
        try:
            figur.savefig(yol, dpi=200)
        except OSError as exc:
            hata_goster(self, exc)
            return
        self._guncelle_dizin(yol)
        self.durum.set(M["grafik_kaydedildi"].format(yol=yol))

    def sonuc_kaydet(self, bicim: str) -> None:
        """y[n] sonucunu CSV/TXT/JSON olarak kaydeder."""
        if self._son_y is None:
            messagebox.showwarning(M["uyari"], M["hazir_degil"], parent=self)
            return
        yol = filedialog.asksaveasfilename(
            title=M["disa_aktar"],
            initialdir=self._dizin(),
            defaultextension=f".{bicim}",
            filetypes=[(bicim.upper(), f"*.{bicim}")],
        )
        if not yol:
            return
        try:
            if bicim == "json":
                sinyal_json_yaz(self._son_y, yol)
            elif bicim == "txt":
                sinyal_csv_yaz(self._son_y, yol, ayirici="\t")
            else:
                sinyal_csv_yaz(self._son_y, yol)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        self._guncelle_dizin(yol)
        self.durum.set(M["sonuc_kaydedildi"].format(yol=yol))

    # ------------------------------------------------------------------
    # Tema ve yaşam döngüsü
    # ------------------------------------------------------------------
    def tema_ayarla(self, tema: str) -> None:
        """Grafik panellerini yeni temayla yeniden çizer."""
        self._tema = tema
        for grafik in (self.g_x, self.g_h, self.g_y):
            grafik.tema_ayarla(tema)

    def destroy(self) -> None:  # noqa: D401 - Tk yaşam döngüsü
        self._yok_edildi = True
        super().destroy()
