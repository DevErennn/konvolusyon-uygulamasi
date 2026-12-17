"""Sekme 6: Katman C ek araçları.

Alt sekmeler: bloklu konvolüsyon, fark denklemi, sistem bağlantıları, ters
konvolüsyon, korelasyon, sürekli zaman yaklaşımı, ses ve 2B görüntü.
Hesaplamalar ``konvolusyon/`` paketinden yapılır; bu modül yalnızca arayüz
katmanıdır.
"""

from __future__ import annotations

import tkinter as tk
import warnings
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import numpy as np

from konvolusyon.baglanti import geri_besleme, paralel_baglanti, seri_baglanti
from konvolusyon.bloklu import bloklu_konvolusyon
from konvolusyon.cekirdek import konvolusyon
from konvolusyon.dekonvolusyon import dekonvolusyon
from konvolusyon.dogrulama import metinden_sinyal
from konvolusyon.dosya_io import wav_oku, wav_yaz
from konvolusyon.fark_denklemi import durtu_yaniti, fark_denklemi_coz
from konvolusyon.hatalar import KonvolusyonHatasi
from konvolusyon.konvolusyon2b import (
    BULANIKLASTIRMA,
    KESKINLESTIRME,
    SOBEL_DIKEY,
    konvolusyon2b,
)
from konvolusyon.korelasyon import capraz_korelasyon, normalize_korelasyon, oz_korelasyon
from konvolusyon.ses import fir_filtrele, hareketli_ortalama_cekirdegi, yanki_cekirdegi
from konvolusyon.sinyal import Sinyal
from konvolusyon.sureklizaman import surekli_konvolusyon

from .grafik_panelleri import GrafikPaneli, eksen_bicimlendir, stem_ciz
from .metinler import METINLER as M
from .ortak import (
    SinyalSaglayici,
    hata_goster,
    hata_metni,
    hizala_cift,
    ondalik_oku,
    tamsayi_oku,
)

_BLOK_YONTEMLERI = {
    "Bindirme-toplama": "toplama",
    "Bindirme-saklama": "saklama",
}
_BAGLANTI_TURLERI = ("Seri", "Paralel", "Geri besleme")
_2B_CEKIRDEKLERI = {
    "Bulanıklaştırma": BULANIKLASTIRMA,
    "Keskinleştirme": KESKINLESTIRME,
    "Sobel (dikey)": SOBEL_DIKEY,
}


def _gercek(degerler: np.ndarray) -> np.ndarray:
    if np.iscomplexobj(degerler):
        return np.asarray(degerler.real, dtype=float)
    return np.asarray(degerler, dtype=float)


def _katsayi(metin: str, ad: str) -> np.ndarray:
    """Virgül/boşlukla ayrılmış katsayı metnini sayı dizisine çevirir."""
    sinyal = metinden_sinyal(metin, ad=ad)
    if np.iscomplexobj(sinyal.degerler):
        raise KonvolusyonHatasi(f"{ad} katsayıları gerçek sayı olmalı.")
    return np.asarray(sinyal.degerler, dtype=float)


class _AltSekme(ttk.Frame):
    """Ortak panel ve durum satırı sağlayan alt sekme tabanı."""

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, padding=6)
        self._tema = tema
        self.panel: GrafikPaneli | None = None
        self.durum = tk.StringVar(value="")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

    def _panel_olustur(self, satir: int = 1, sutun: int = 1) -> GrafikPaneli:
        self.panel = GrafikPaneli(
            self,
            satir=satir,
            sutun=sutun,
            tema=self._tema,
            yukseklik=4.2,
            genislik=6.0,
        )
        self.panel.grid(row=2, column=0, sticky="nsew", pady=(6, 0))
        return self.panel

    def _durum_etiketi(self, satir: int = 3) -> None:
        ttk.Label(
            self, textvariable=self.durum, style="Soluk.TLabel", wraplength=1200
        ).grid(row=satir, column=0, sticky="ew", pady=(4, 0))

    def _hata(self, exc: Exception) -> None:
        self.durum.set(hata_metni(exc))
        hata_goster(self, exc)

    def tema_ayarla(self, tema: str) -> None:
        self._tema = tema
        if self.panel is not None:
            self.panel.tema_ayarla(tema)
            self._yeniden_ciz()

    def _yeniden_ciz(self) -> None:  # pragma: no cover - alt sınıflar uygular
        pass

    def etkinles(self) -> None:
        """Alt sekme görünür olduğunda özel işlem gerekmez."""


class BlokluAlt(_AltSekme):
    """Bindirme-toplama/saklama denemesi."""

    def __init__(self, master: tk.Misc, saglayici: SinyalSaglayici, tema: str) -> None:
        super().__init__(master, tema)
        self._saglayici = saglayici
        self._y: Sinyal | None = None
        self._fark: np.ndarray | None = None
        self._fark_indisleri: np.ndarray | None = None
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        ttk.Label(ust, text=M["ek_blok_yontem"] + ":").pack(side="left")
        self._yontem = tk.StringVar(value="Bindirme-toplama")
        ttk.Combobox(
            ust,
            textvariable=self._yontem,
            values=list(_BLOK_YONTEMLERI),
            state="readonly",
            width=18,
        ).pack(side="left", padx=(4, 10))
        ttk.Label(ust, text=M["ek_blok_boyutu"] + ":").pack(side="left")
        self._blok = tk.StringVar(value="32")
        ttk.Entry(ust, textvariable=self._blok, width=8).pack(side="left", padx=(4, 10))
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        self._bilgi = tk.StringVar(value=M["ek_ana_sinyaller"])
        ttk.Label(self, textvariable=self._bilgi, style="Soluk.TLabel").grid(
            row=1, column=0, sticky="ew", pady=(4, 0)
        )
        panel = self._panel_olustur(2, 1)
        panel.bosalt(M["ek_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            x, h = self._saglayici()
            blok = tamsayi_oku(self._blok.get(), M["ek_blok_boyutu"])
            sonuc = bloklu_konvolusyon(x, h, _BLOK_YONTEMLERI[self._yontem.get()], blok)
            dogrudan = konvolusyon(x, h, "vektor")
            self._y = sonuc.sinyal
            self._fark_indisleri, a, b = hizala_cift(sonuc.sinyal, dogrudan)
            self._fark = np.abs(a - b)
            self._bilgi.set(
                M["ek_blok_ozet"].format(
                    yontem=sonuc.yontem,
                    blok=sonuc.blok_boyutu,
                    sayi=sonuc.blok_sayisi,
                    islem=sonuc.islem_sayisi,
                    fark=float(np.max(self._fark)),
                )
            )
            self.durum.set(M["ek_tamam"])
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._y is None or self._fark is None:
            return
        renk = self.panel.renk()
        eksen_y, eksen_fark = self.panel.eksenler
        for eksen in self.panel.eksenler:
            eksen.clear()
        eksen_bicimlendir(eksen_y, renk, baslik=M["ek_blok_sonuc"], xlabel="n", ylabel="y[n]")
        stem_ciz(eksen_y, self._y.indisler, _gercek(self._y.degerler), renk["y"])
        eksen_bicimlendir(
            eksen_fark, renk, baslik=M["ek_blok_fark"], xlabel="n", ylabel="|fark|"
        )
        eksen_fark.plot(self._fark_indisleri, self._fark, color=renk["vurgu"])
        self.panel.ciz()


class FarkAlt(_AltSekme):
    """Fark denklemi çözücü."""

    _ek_b_degisken: tk.StringVar
    _ek_a_degisken: tk.StringVar
    _ek_x_degisken: tk.StringVar
    _ek_h_uzunluk_degisken: tk.StringVar

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, tema)
        self._y: Sinyal | None = None
        self._h: Sinyal | None = None
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        alanlar = (
            ("ek_b", "1, 0.5", 18),
            ("ek_a", "1, -0.5", 18),
            ("ek_x", "1, 0, 0, 0, 0, 0, 0, 0", 28),
            ("ek_h_uzunluk", "20", 6),
        )
        for anahtar, varsayilan, genislik in alanlar:
            ttk.Label(ust, text=M[anahtar] + ":").pack(side="left", padx=(0, 2))
            degisken = tk.StringVar(value=varsayilan)
            ttk.Entry(ust, textvariable=degisken, width=genislik).pack(
                side="left", padx=(0, 8)
            )
            setattr(self, f"_{anahtar}_degisken", degisken)
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        panel = self._panel_olustur(2, 1)
        panel.bosalt(M["ek_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            b = _katsayi(self._ek_b_degisken.get(), "b")
            a = _katsayi(self._ek_a_degisken.get(), "a")
            x = metinden_sinyal(self._ek_x_degisken.get(), ad="x")
            uzunluk = tamsayi_oku(self._ek_h_uzunluk_degisken.get(), M["ek_h_uzunluk"])
            self._y = fark_denklemi_coz(b, a, x)
            self._h = durtu_yaniti(b, a, uzunluk)
            self.durum.set(M["ek_tamam"])
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._y is None or self._h is None:
            return
        renk = self.panel.renk()
        eksen_y, eksen_h = self.panel.eksenler
        for eksen in self.panel.eksenler:
            eksen.clear()
        eksen_bicimlendir(eksen_y, renk, baslik=M["ek_fark_cikis"], xlabel="n", ylabel="y[n]")
        stem_ciz(eksen_y, self._y.indisler, _gercek(self._y.degerler), renk["y"])
        eksen_bicimlendir(eksen_h, renk, baslik=M["ek_fark_durtu"], xlabel="n", ylabel="h[n]")
        stem_ciz(eksen_h, self._h.indisler, _gercek(self._h.degerler), renk["h"])
        self.panel.ciz()


class BaglantiAlt(_AltSekme):
    """Seri, paralel ve geri besleme bağlantıları."""

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, tema)
        self._h1: Sinyal | None = None
        self._h2: Sinyal | None = None
        self._heq: Sinyal | None = None
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        ttk.Label(ust, text="h1:").pack(side="left")
        self._h1_metni = tk.StringVar(value="1, 1")
        ttk.Entry(ust, textvariable=self._h1_metni, width=18).pack(side="left", padx=(2, 8))
        ttk.Label(ust, text="h2:").pack(side="left")
        self._h2_metni = tk.StringVar(value="1, -0.5")
        ttk.Entry(ust, textvariable=self._h2_metni, width=18).pack(side="left", padx=(2, 8))
        ttk.Label(ust, text=M["ek_baglanti_tur"] + ":").pack(side="left")
        self._tur = tk.StringVar(value="Seri")
        ttk.Combobox(
            ust, textvariable=self._tur, values=list(_BAGLANTI_TURLERI),
            state="readonly", width=14,
        ).pack(side="left", padx=(2, 8))
        ttk.Label(ust, text=M["ek_uzunluk"] + ":").pack(side="left")
        self._uzunluk = tk.StringVar(value="40")
        ttk.Entry(ust, textvariable=self._uzunluk, width=6).pack(side="left", padx=(2, 8))
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        panel = self._panel_olustur(1, 1)
        panel.bosalt(M["ek_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            self._h1 = metinden_sinyal(self._h1_metni.get(), ad="h1")
            self._h2 = metinden_sinyal(self._h2_metni.get(), ad="h2")
            tur = self._tur.get()
            if tur == "Seri":
                self._heq = seri_baglanti(self._h1, self._h2)
            elif tur == "Paralel":
                self._heq = paralel_baglanti(self._h1, self._h2)
            else:
                self._heq = geri_besleme(
                    self._h1,
                    self._h2,
                    uzunluk=tamsayi_oku(self._uzunluk.get(), M["ek_uzunluk"]),
                )
            self.durum.set(M["ek_tamam"])
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._heq is None:
            return
        renk = self.panel.renk()
        eksen = self.panel.eksenler[0]
        eksen.clear()
        eksen_bicimlendir(eksen, renk, baslik=M["ek_baglanti_sonuc"], xlabel="n", ylabel="h[n]")
        for sinyal, anahtar, isaret, etiket, bos in (
            (self._h1, "h", "o", "h1", True),
            (self._h2, "x", "s", "h2", True),
            (self._heq, "y", "D", "h_eq", False),
        ):
            if sinyal is None:
                continue
            cizgi = "--" if bos else "-"
            stem_ciz(
                eksen, sinyal.indisler, _gercek(sinyal.degerler), renk[anahtar],
                cizgi=cizgi, isaret=isaret, boyut=9 if bos else 5, bos=bos,
            )
            # Açıklama için boş vekil çizgi: stem parçaları tek etiket taşımaz.
            eksen.plot(
                [], [], color=renk[anahtar], linestyle=cizgi, marker=isaret,
                markerfacecolor="none" if bos else renk[anahtar], label=etiket,
            )
        eksen.legend(
            loc="upper right", fontsize=7, frameon=False, labelcolor=renk["on"]
        )
        self.panel.ciz()


class TersAlt(_AltSekme):
    """Ters konvolüsyon denemesi."""

    _y_metni: tk.StringVar
    _h_metni: tk.StringVar

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, tema)
        self._x: Sinyal | None = None
        self._artik: np.ndarray | None = None
        self._artik_indisleri: np.ndarray | None = None
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        for anahtar, varsayilan, genislik in (
            ("y", "1, 3, 5, 7, 4", 24),
            ("h", "1, 1", 16),
        ):
            ttk.Label(ust, text=anahtar + "[n]:").pack(side="left", padx=(0, 2))
            degisken = tk.StringVar(value=varsayilan)
            ttk.Entry(ust, textvariable=degisken, width=genislik).pack(side="left", padx=(0, 8))
            setattr(self, f"_{anahtar}_metni", degisken)
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        panel = self._panel_olustur(2, 1)
        panel.bosalt(M["ek_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            y = metinden_sinyal(self._y_metni.get(), ad="y")
            h = metinden_sinyal(self._h_metni.get(), ad="h")
            with warnings.catch_warnings(record=True) as uyarilar:
                warnings.simplefilter("always")
                self._x = dekonvolusyon(y, h)
            artik = konvolusyon(self._x, h, "vektor")
            self._artik_indisleri, a, b = hizala_cift(artik, y)
            self._artik = np.abs(a - b)
            metin = M["ek_ters_uyari"] if uyarilar else M["ek_ters_ozet"]
            self.durum.set(metin.format(fark=float(np.max(self._artik))))
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._x is None or self._artik is None:
            return
        renk = self.panel.renk()
        eksen_x, eksen_artik = self.panel.eksenler
        for eksen in self.panel.eksenler:
            eksen.clear()
        eksen_bicimlendir(eksen_x, renk, baslik=M["ek_ters_sonuc"], xlabel="n", ylabel="x[n]")
        stem_ciz(eksen_x, self._x.indisler, _gercek(self._x.degerler), renk["x"])
        eksen_bicimlendir(
            eksen_artik, renk, baslik=M["ek_ters_artik"], xlabel="n", ylabel="|artık|"
        )
        eksen_artik.plot(self._artik_indisleri, self._artik, color=renk["vurgu"])
        self.panel.ciz()


class KorelasyonAlt(_AltSekme):
    """Çapraz ve öz korelasyon."""

    def __init__(self, master: tk.Misc, saglayici: SinyalSaglayici, tema: str) -> None:
        super().__init__(master, tema)
        self._saglayici = saglayici
        self._r: Sinyal | None = None
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        self._tur = tk.StringVar(value="Çapraz (x, h)")
        ttk.Combobox(
            ust,
            textvariable=self._tur,
            values=["Çapraz (x, h)", "Öz (x)"],
            state="readonly",
            width=16,
        ).pack(side="left", padx=(0, 10))
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        panel = self._panel_olustur(1, 1)
        panel.bosalt(M["ek_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            x, h = self._saglayici()
            r = oz_korelasyon(x) if self._tur.get().startswith("Öz") else capraz_korelasyon(x, h)
            self._r = normalize_korelasyon(r)
            self.durum.set(M["ek_korelasyon_ozet"].format(n=self._r.uzunluk))
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._r is None:
            return
        renk = self.panel.renk()
        eksen = self.panel.eksenler[0]
        eksen.clear()
        eksen_bicimlendir(eksen, renk, baslik=M["ek_korelasyon_sonuc"], xlabel="n", ylabel="r[n]")
        stem_ciz(eksen, self._r.indisler, _gercek(self._r.degerler), renk["vurgu"])
        self.panel.ciz()


class SurekliAlt(_AltSekme):
    """Sürekli zaman konvolüsyon yaklaşımı."""

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, tema)
        self._t: np.ndarray | None = None
        self._y: np.ndarray | None = None
        self._girdiler: tuple[np.ndarray, ...] = ()
        self._dt = 1.0
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        alanlar = (
            (M["ek_x"], "1, 1, 1, 1, 1", 24),
            (M["ek_h"], "1, 1", 18),
            (M["ek_dt"], "0.1", 6),
        )
        self._degiskenler: dict[str, tk.StringVar] = {}
        for etiket, varsayilan, genislik in alanlar:
            ttk.Label(ust, text=etiket + ":").pack(side="left", padx=(0, 2))
            degisken = tk.StringVar(value=varsayilan)
            self._degiskenler[etiket] = degisken
            ttk.Entry(ust, textvariable=degisken, width=genislik).pack(
                side="left", padx=(0, 8)
            )
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        panel = self._panel_olustur(2, 1)
        panel.bosalt(M["ek_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            x = metinden_sinyal(self._degiskenler[M["ek_x"]].get(), ad="x")
            h = metinden_sinyal(self._degiskenler[M["ek_h"]].get(), ad="h")
            dt = ondalik_oku(self._degiskenler[M["ek_dt"]].get(), M["ek_dt"])
            if dt <= 0:
                raise KonvolusyonHatasi("Örnekleme adımı pozitif olmalı.")
            t, y = surekli_konvolusyon(x.degerler, h.degerler, dt)
            self._t, self._y = t, y
            self._girdiler = (x.degerler, h.degerler)
            self._dt = dt
            self.durum.set(M["ek_surekli_ozet"].format(dt=dt, n=y.size))
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._t is None or self._y is None:
            return
        renk = self.panel.renk()
        eksen_giris, eksen_cikis = self.panel.eksenler
        for eksen in self.panel.eksenler:
            eksen.clear()
        eksen_bicimlendir(
            eksen_giris, renk, baslik=M["ek_surekli_giris"], xlabel="t", ylabel="x, h"
        )
        if len(self._girdiler) == 2:
            for dizi, anahtar, isaret, etiket, cizgi in zip(
                self._girdiler, ("x", "h"), ("o", "s"), ("x(k·dt)", "h(k·dt)"),
                ("-", "--"), strict=True,
            ):
                # Modül örnekleri t = k·dt anlarındaki değerler olarak alır
                # (dikdörtgen kuralı); giriş de bu anlarda örnek olarak çizilir.
                bos = anahtar == "h"
                stem_ciz(
                    eksen_giris, np.arange(dizi.size) * self._dt, dizi,
                    renk[anahtar], cizgi=cizgi, isaret=isaret,
                    boyut=8 if bos else 5, bos=bos,
                )
                eksen_giris.plot(
                    [], [], color=renk[anahtar], linestyle=cizgi, marker=isaret,
                    markerfacecolor="none" if bos else renk[anahtar], label=etiket,
                )
            eksen_giris.legend(
                loc="upper right", fontsize=7, frameon=False, labelcolor=renk["on"]
            )
        eksen_bicimlendir(eksen_cikis, renk, baslik=M["ek_surekli_cikis"], xlabel="t", ylabel="y(t)")
        eksen_cikis.plot(
            self._t, self._y, color=renk["y"], linewidth=1.4, marker="o", markersize=3
        )
        self.panel.ciz()


class SesAlt(_AltSekme):
    """WAV okuma, FIR filtreleme ve kaydetme."""

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, tema)
        self._giris: np.ndarray | None = None
        self._cikis: np.ndarray | None = None
        self._hiz = 8000
        self._okunan_yol = ""
        self._insa_et()

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        self._yol = tk.StringVar(value="")
        ttk.Entry(ust, textvariable=self._yol, width=42).pack(side="left", padx=(0, 4))
        ttk.Button(ust, text=M["ek_dosya_sec"], command=self._sec).pack(side="left", padx=(0, 8))
        ttk.Label(ust, text=M["ek_cekirdek"] + ":").pack(side="left")
        self._cekirdek = tk.StringVar(value="Hareketli ortalama")
        ttk.Combobox(
            ust,
            textvariable=self._cekirdek,
            values=["Hareketli ortalama", "Yankı"],
            state="readonly",
            width=16,
        ).pack(side="left", padx=(2, 8))
        ttk.Label(ust, text=M["ek_parametre"] + ":").pack(side="left")
        self._parametre = tk.StringVar(value="5")
        ttk.Entry(ust, textvariable=self._parametre, width=6).pack(side="left", padx=(2, 8))
        ttk.Button(ust, text=M["ek_filtrele"], command=self._filtrele).pack(side="left")
        ttk.Button(ust, text=M["ek_kaydet"], command=self._kaydet).pack(side="left", padx=(6, 0))
        panel = self._panel_olustur(2, 2)
        panel.bosalt(M["ek_ses_veri_yok"])
        self._durum_etiketi()

    def _sec(self) -> None:
        yol = filedialog.askopenfilename(
            title=M["ek_dosya_sec"], filetypes=[("WAV", "*.wav"), (M["dosya_sec_penceresi_tum"], "*.*")]
        )
        if yol:
            self._yol.set(yol)
            try:
                giris = self._wav_yukle()
                self.durum.set(M["dosya_yuklendi"].format(ad=Path(yol).name, n=giris.size))
                self._yeniden_ciz()
            except KonvolusyonHatasi as exc:
                self._hata(exc)

    def _wav_yukle(self) -> np.ndarray:
        """Yol kutusundaki dosyayı okur; aynı dosya zaten yüklüyse onu verir."""
        yol = self._yol.get().strip()
        if not yol:
            raise KonvolusyonHatasi(M["ek_ses_veri_yok"])
        if self._giris is None or yol != self._okunan_yol:
            self._giris, self._hiz = wav_oku(yol)
            self._okunan_yol = yol
            self._cikis = None
        return self._giris

    def _filtrele(self) -> None:
        try:
            giris = self._wav_yukle()
            deger = tamsayi_oku(self._parametre.get(), M["ek_parametre"])
            if deger > giris.size:
                raise KonvolusyonHatasi("Parametre, ses uzunluğundan büyük olamaz.")
            if self._cekirdek.get().startswith("Yankı"):
                h = yanki_cekirdegi(deger, 0.5)
            else:
                h = hareketli_ortalama_cekirdegi(deger)
            self._cikis = fir_filtrele(giris, h).degerler
            self.durum.set(M["ek_ses_ozet"].format(n=self._cikis.size))
            self._yeniden_ciz()
        except (KonvolusyonHatasi, MemoryError) as exc:
            self._hata(exc)

    def _kaydet(self) -> None:
        if self._cikis is None:
            messagebox.showwarning(M["uyari"], M["ek_ses_uyari"], parent=self)
            return
        yol = filedialog.asksaveasfilename(
            title=M["ek_kaydet"], defaultextension=".wav", filetypes=[("WAV", "*.wav")]
        )
        if not yol:
            return
        try:
            tepe = float(np.max(np.abs(self._cikis)))
            wav_yaz(yol, self._cikis / max(1.0, tepe), self._hiz)
            self.durum.set(
                M["sonuc_kaydedildi"].format(yol=yol)
                + (M["ek_ses_olceklendi"].format(tepe=tepe) if tepe > 1.0 else "")
            )
        except KonvolusyonHatasi as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None or self._giris is None:
            return
        renk = self.panel.renk()
        once, once_f, sonra, sonra_f = self.panel.eksenler
        for dalga, spektrum, veri, anahtar, baslik in (
            (once, once_f, self._giris, "x", M["ek_ses_once"]),
            (sonra, sonra_f, self._cikis, "y", M["ek_ses_sonra"]),
        ):
            dalga.clear()
            spektrum.clear()
            eksen_bicimlendir(dalga, renk, baslik=baslik, xlabel="Örnek", ylabel="Genlik")
            eksen_bicimlendir(
                spektrum, renk, baslik=M["ek_ses_spektrum"],
                xlabel="Frekans (Hz)", ylabel="|X(f)|/N",
            )
            if veri is None:
                continue
            dalga.plot(veri, color=renk[anahtar], linewidth=0.8)
            spektrum.plot(
                np.fft.rfftfreq(veri.size, 1.0 / self._hiz),
                np.abs(np.fft.rfft(veri)) / veri.size,
                color=renk[anahtar],
                linewidth=0.8,
            )
        self.panel.ciz()


class IkiBAlt(_AltSekme):
    """2B görüntü konvolüsyonu."""

    def __init__(self, master: tk.Misc, tema: str) -> None:
        super().__init__(master, tema)
        self._girdi = self._desen()
        self._cikti: np.ndarray | None = None
        self._insa_et()

    @staticmethod
    def _desen() -> np.ndarray:
        d = np.zeros((32, 32))
        d[6:26, 6:26] = 1.0
        d[12:20, 12:20] = 0.5
        d[::4, :] += 0.15
        return np.clip(d, 0.0, 1.0)

    def _insa_et(self) -> None:
        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        ttk.Label(ust, text=M["ek_cekirdek"] + ":").pack(side="left")
        self._cekirdek = tk.StringVar(value="Bulanıklaştırma")
        ttk.Combobox(
            ust, textvariable=self._cekirdek, values=list(_2B_CEKIRDEKLERI),
            state="readonly", width=18,
        ).pack(side="left", padx=(2, 8))
        ttk.Button(ust, text=M["ek_calistir"], command=self._calistir).pack(side="left")
        panel = self._panel_olustur(1, 2)
        panel.bosalt(M["ek_2b_veri_yok"])
        self._durum_etiketi()

    def _calistir(self) -> None:
        try:
            cekirdek = _2B_CEKIRDEKLERI[self._cekirdek.get()]
            self._cikti = konvolusyon2b(self._girdi, cekirdek)
            self.durum.set(
                M["ek_2b_ozet"].format(
                    h=self._girdi.shape[0], w=self._girdi.shape[1], kh=cekirdek.shape[0], kw=cekirdek.shape[1]
                )
            )
            self._yeniden_ciz()
        except KonvolusyonHatasi as exc:
            self._hata(exc)

    def _yeniden_ciz(self) -> None:
        if self.panel is None:
            return
        renk = self.panel.renk()
        eksen_giris, eksen_cikis = self.panel.eksenler
        for eksen in self.panel.eksenler:
            eksen.clear()
        eksen_giris.imshow(self._girdi, cmap="gray", vmin=0.0, vmax=1.0)
        eksen_giris.set_title(M["ek_2b_giris"], color=renk["on"], fontsize=9)
        eksen_giris.set_xticks([])
        eksen_giris.set_yticks([])
        eksen_cikis.set_title(M["ek_2b_cikis"], color=renk["on"], fontsize=9)
        if self._cikti is not None:
            eksen_cikis.imshow(self._cikti, cmap="gray")
        eksen_cikis.set_xticks([])
        eksen_cikis.set_yticks([])
        self.panel.ciz()


class EkAraclarSekmesi(ttk.Frame):
    """Katman C araçlarını alt sekmelerde toplayan üst sekme."""

    def __init__(
        self,
        master: tk.Misc,
        sinyal_saglayici: SinyalSaglayici,
        tema: str = "acik",
    ) -> None:
        super().__init__(master, padding=4)
        self._tema = tema
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.defter = ttk.Notebook(self)
        self.defter.grid(row=0, column=0, sticky="nsew")
        self.bloklu = BlokluAlt(self.defter, sinyal_saglayici, tema)
        self.fark = FarkAlt(self.defter, tema)
        self.baglanti = BaglantiAlt(self.defter, tema)
        self.ters = TersAlt(self.defter, tema)
        self.korelasyon = KorelasyonAlt(self.defter, sinyal_saglayici, tema)
        self.surekli = SurekliAlt(self.defter, tema)
        self.ses = SesAlt(self.defter, tema)
        self.iki_b = IkiBAlt(self.defter, tema)
        for panel, ad in (
            (self.bloklu, M["ek_bloklu"]),
            (self.fark, M["ek_fark"]),
            (self.baglanti, M["ek_baglanti"]),
            (self.ters, M["ek_ters"]),
            (self.korelasyon, M["ek_korelasyon"]),
            (self.surekli, M["ek_surekli"]),
            (self.ses, M["ek_ses"]),
            (self.iki_b, M["ek_2b"]),
        ):
            self.defter.add(panel, text=ad)
        self.defter.bind("<<NotebookTabChanged>>", self._degisti)

    def _degisti(self, _olay: object | None = None) -> None:
        try:
            secili = self.defter.nametowidget(self.defter.select())
        except (tk.TclError, KeyError):  # pragma: no cover - kapanış yarışı
            return
        etkinles = getattr(secili, "etkinles", None)
        if callable(etkinles):
            etkinles()

    def tema_ayarla(self, tema: str) -> None:
        """Tüm alt sekmelerin grafiklerini yeni temaya geçirir."""
        self._tema = tema
        for panel in (
            self.bloklu,
            self.fark,
            self.baglanti,
            self.ters,
            self.korelasyon,
            self.surekli,
            self.ses,
            self.iki_b,
        ):
            panel.tema_ayarla(tema)
