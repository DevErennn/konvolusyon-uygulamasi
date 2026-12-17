"""Sekme 4: LTI sistem analizi.

Dürtü yanıtı ``h[n]`` üzerinden nedensellik, BIBO kararlılığı, basamak yanıtı,
DTFT genlik/faz/grup gecikmesi ve isteğe bağlı giriş-çıkış benzetimi sunar.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk
from typing import cast

import numpy as np

from konvolusyon.cekirdek import konvolusyon
from konvolusyon.dogrulama import metinden_sinyal
from konvolusyon.hatalar import KonvolusyonHatasi
from konvolusyon.lti import (
    basamak_yaniti,
    dtft,
    faz_acilmis,
    genlik_db,
    grup_gecikmesi_tam,
    lti_analizi,
)
from konvolusyon.sinyal import Sinyal

from .grafik_panelleri import GrafikPaneli, eksen_bicimlendir, stem_ciz
from .metinler import METINLER as M
from .ortak import SinyalSaglayici, ayni_sinyal, hata_goster, kisa_sayi, tamsayi_oku

MAKS_LTI_ORNEK = 200_000
"""Bu uzunluğun üzerindeki dürtü yanıtları için DTFT maliyeti yüksektir."""


def _gercek(degerler: np.ndarray) -> np.ndarray:
    if np.iscomplexobj(degerler):
        return np.asarray(degerler.real, dtype=float)
    return np.asarray(degerler, dtype=float)


class LTISekmesi(ttk.Frame):
    """LTI sistem analizi sekmesi."""

    def __init__(
        self,
        master: tk.Misc,
        sinyal_saglayici: SinyalSaglayici,
        tema: str = "acik",
        kesik_mi: Callable[[], bool] | None = None,
    ) -> None:
        super().__init__(master, padding=6)
        self._saglayici = sinyal_saglayici
        self._kesik_mi = kesik_mi or (lambda: False)
        self._son_kesik = False
        self._tema = tema
        self._x: Sinyal | None = None
        self._h: Sinyal | None = None
        self._s: Sinyal | None = None
        self._omega: np.ndarray | None = None
        self._H: np.ndarray | None = None
        self._faz: np.ndarray | None = None
        self._gd: np.ndarray | None = None
        self._cikis_x: Sinyal | None = None
        self._cikis_y: Sinyal | None = None
        self.ozet: dict[str, object] | None = None
        self._insa_et()

    # ------------------------------------------------------------------
    # Arayüz
    # ------------------------------------------------------------------
    def _insa_et(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        ust = ttk.Frame(self)
        ust.grid(row=0, column=0, sticky="ew")
        ttk.Button(ust, text=M["lti_h_al"], command=self.yenile).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(ust, text=M["lti_yeniden"], command=self._ciz).pack(
            side="left", padx=3
        )
        ttk.Label(ust, text=M["lti_olcek"] + ":").pack(side="left", padx=(10, 2))
        self._olcek = tk.StringVar(value=M["lti_lineer"])
        olcek_kutusu = ttk.Combobox(
            ust,
            textvariable=self._olcek,
            values=[M["lti_lineer"], M["lti_db"]],
            state="readonly",
            width=8,
        )
        olcek_kutusu.pack(side="left")
        olcek_kutusu.bind("<<ComboboxSelected>>", lambda _olay: self._ciz())

        ttk.Label(ust, text=M["lti_giris"] + ":").pack(side="left", padx=(14, 2))
        self.giris_metni = tk.StringVar(value="")
        giris = ttk.Entry(ust, textvariable=self.giris_metni, width=26)
        giris.pack(side="left")
        giris.bind("<Return>", lambda _olay: self.cikis_hesapla())
        ttk.Label(ust, text=M["baslangic_kisa"] + ":").pack(side="left", padx=(6, 2))
        self.giris_baslangic = tk.StringVar(value="0")
        ttk.Entry(ust, textvariable=self.giris_baslangic, width=5).pack(side="left")
        ttk.Button(
            ust, text=M["lti_cikis"], command=self.cikis_hesapla
        ).pack(side="left", padx=(8, 0))

        self._bilgi = tk.StringVar(value=M["lti_h_yok"])
        ttk.Label(
            self, textvariable=self._bilgi, style="Soluk.TLabel", wraplength=1200
        ).grid(row=1, column=0, sticky="ew", pady=(4, 2))

        ozet_cerceve = ttk.LabelFrame(self, text=M["lti_ozet"], padding=4)
        ozet_cerceve.grid(row=2, column=0, sticky="ew")
        self._ozet_degiskenleri = {
            "nedensel": tk.StringVar(value="-"),
            "kararli": tk.StringVar(value="-"),
            "sinif": tk.StringVar(value="-"),
            "belleksiz": tk.StringVar(value="-"),
            "sum_abs_h": tk.StringVar(value="-"),
            "dc_kazanci": tk.StringVar(value="-"),
            "nyquist_kazanci": tk.StringVar(value="-"),
            "filtre_turu": tk.StringVar(value="-"),
        }
        yerlesim = (
            ("lti_nedensel", "nedensel", "lti_kararli", "kararli"),
            ("lti_sinif", "sinif", "lti_belleksiz", "belleksiz"),
            ("lti_sum_abs", "sum_abs_h", "lti_dc", "dc_kazanci"),
            ("lti_nyquist", "nyquist_kazanci", "lti_filtre", "filtre_turu"),
        )
        for satir, (sol_etiket, sol_anahtar, sag_etiket, sag_anahtar) in enumerate(
            yerlesim
        ):
            ttk.Label(ozet_cerceve, text=M[sol_etiket] + ":", style="Soluk.TLabel").grid(
                row=satir, column=0, sticky="e", padx=(4, 3), pady=1
            )
            ttk.Label(
                ozet_cerceve, textvariable=self._ozet_degiskenleri[sol_anahtar]
            ).grid(row=satir, column=1, sticky="w", padx=(0, 18), pady=1)
            ttk.Label(ozet_cerceve, text=M[sag_etiket] + ":", style="Soluk.TLabel").grid(
                row=satir, column=2, sticky="e", padx=(4, 3), pady=1
            )
            ttk.Label(
                ozet_cerceve, textvariable=self._ozet_degiskenleri[sag_anahtar]
            ).grid(row=satir, column=3, sticky="w", pady=1)

        self._grafik = GrafikPaneli(
            self, satir=3, sutun=2, tema=self._tema, yukseklik=4.6, genislik=6.0
        )
        self._grafik.grid(row=3, column=0, sticky="nsew", pady=(6, 0))
        self._grafik.bosalt(M["lti_veri_yok"])

    # ------------------------------------------------------------------
    # Hesaplama
    # ------------------------------------------------------------------
    def yenile(self) -> None:
        """Ana sekmedeki ``x`` ve ``h`` sinyallerini alıp analizi yeniler."""
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi as exc:
            self._temizle()
            self._bilgi.set(str(exc))
            return
        self._temizle()
        if h.uzunluk > MAKS_LTI_ORNEK:
            self._bilgi.set(M["lti_cok_uzun"].format(maks=MAKS_LTI_ORNEK))
            return
        self._son_kesik = self._kesik_mi()
        try:
            self.ozet = lti_analizi(h, ifade_kaynakli=self._son_kesik)
            omega, H = dtft(h)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return
        self._x, self._h = x, h
        self._omega, self._H = omega, H
        self._s = basamak_yaniti(h)
        self._faz = faz_acilmis(H)
        self._gd = grup_gecikmesi_tam(h, omega)
        self._bilgi.set(M["lti_hazir"])
        self._ozet_guncelle()
        try:
            self._cikis_x = self._giris_sinyali()
            self._cikis_y = konvolusyon(self._cikis_x, h, "otomatik")
        except KonvolusyonHatasi:
            self._cikis_x = self._cikis_y = None
        self._ciz()

    def _giris_sinyali(self) -> Sinyal:
        """Giriş kutusundaki sinyali, kutu boşsa ana sekmedeki ``x``'i verir."""
        metin = self.giris_metni.get().strip()
        if metin:
            baslangic = tamsayi_oku(self.giris_baslangic.get(), M["baslangic_kisa"])
            return metinden_sinyal(metin, baslangic=baslangic, ad="x")
        if self._x is None:
            raise KonvolusyonHatasi(M["lti_giris_yok"])
        return self._x

    def _temizle(self) -> None:
        self._x = self._h = self._s = None
        self._omega = self._H = self._faz = self._gd = None
        self._cikis_x = self._cikis_y = None
        self.ozet = None
        for degisken in self._ozet_degiskenleri.values():
            degisken.set("-")
        self._grafik.bosalt(M["lti_veri_yok"])

    def _ozet_guncelle(self) -> None:
        if self.ozet is None:
            return
        evet_hayir = {True: M["lti_evet"], False: M["lti_hayir"]}
        self._ozet_degiskenleri["nedensel"].set(evet_hayir[bool(self.ozet["nedensel"])])
        self._ozet_degiskenleri["kararli"].set(evet_hayir[bool(self.ozet["kararli"])])
        self._ozet_degiskenleri["belleksiz"].set(
            evet_hayir[bool(self.ozet["belleksiz"])]
        )
        self._ozet_degiskenleri["sinif"].set(str(self.ozet["sinif"]))
        self._ozet_degiskenleri["sum_abs_h"].set(
            f"{float(cast(float, self.ozet['sum_abs_h'])):.6g}"
        )
        self._ozet_degiskenleri["dc_kazanci"].set(
            kisa_sayi(self.ozet["dc_kazanci"])  # type: ignore[arg-type]
        )
        self._ozet_degiskenleri["nyquist_kazanci"].set(
            kisa_sayi(self.ozet["nyquist_kazanci"])  # type: ignore[arg-type]
        )
        self._ozet_degiskenleri["filtre_turu"].set(str(self.ozet["filtre_turu"]))
        uyari = self.ozet.get("kesme_uyarisi")
        if uyari:
            self._bilgi.set(M["lti_kesme"].format(uyari=uyari))

    def cikis_hesapla(self) -> Sinyal | None:
        """Giriş sinyaline ``h`` uygulayıp çıkışı hesaplar ve çizer."""
        if self._h is None:
            messagebox.showwarning(M["uyari"], M["lti_h_yok"], parent=self)
            return None
        try:
            x = self._giris_sinyali()
            y = konvolusyon(x, self._h, "otomatik")
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return None
        self._cikis_x, self._cikis_y = x, y
        self._ciz()
        self._bilgi.set(M["lti_cikis_hazir"])
        return y

    # ------------------------------------------------------------------
    # Çizim
    # ------------------------------------------------------------------
    def _ciz(self) -> None:
        if self._h is None or self._s is None or self._omega is None or self._H is None:
            return
        renk = self._grafik.renk()
        eksen_h, eksen_s, eksen_genlik, eksen_faz, eksen_gd, eksen_cikis = (
            self._grafik.eksenler
        )
        omega_pi = self._omega / np.pi
        for eksen in self._grafik.eksenler:
            eksen.clear()

        eksen_bicimlendir(eksen_h, renk, baslik=M["lti_kanal_h"], xlabel="n", ylabel="h[n]")
        stem_ciz(eksen_h, self._h.indisler, _gercek(self._h.degerler), renk["h"])

        eksen_bicimlendir(
            eksen_s, renk, baslik=M["lti_kanal_s"], xlabel="n", ylabel="s[n]"
        )
        stem_ciz(eksen_s, self._s.indisler, _gercek(self._s.degerler), renk["y"])

        eksen_bicimlendir(
            eksen_genlik,
            renk,
            baslik=M["lti_kanal_hf"],
            xlabel="ω/π",
            ylabel="|H| (dB)" if self._olcek.get() == M["lti_db"] else "|H|",
        )
        genlik = (
            genlik_db(self._H)
            if self._olcek.get() == M["lti_db"]
            else np.abs(self._H)
        )
        eksen_genlik.plot(omega_pi, genlik, color=renk["y"], linewidth=1.2)
        eksen_genlik.set_xlim(-1.0, 1.0)
        eksen_genlik.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])

        eksen_bicimlendir(
            eksen_faz, renk, baslik=M["lti_kanal_faz"], xlabel="ω/π", ylabel="Faz (rad)"
        )
        eksen_faz.plot(omega_pi, self._faz, color=renk["x"], linewidth=1.2)
        eksen_faz.set_xlim(-1.0, 1.0)
        eksen_faz.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])

        eksen_bicimlendir(
            eksen_gd,
            renk,
            baslik=M["lti_kanal_gd"],
            xlabel="ω/π",
            ylabel="Örnek",
        )
        eksen_gd.plot(omega_pi, self._gd, color=renk["vurgu"], linewidth=1.2)
        eksen_gd.set_xlim(-1.0, 1.0)
        eksen_gd.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])

        eksen_bicimlendir(
            eksen_cikis,
            renk,
            baslik=M["lti_kanal_cikis"],
            xlabel="n",
            ylabel="Genlik",
        )
        if self._cikis_x is not None and self._cikis_y is not None:
            for sinyal, anahtar, isaret, etiket in (
                (self._cikis_x, "x", "s", "x[n]"),
                (self._cikis_y, "y", "o", "y[n]"),
            ):
                stem_ciz(
                    eksen_cikis, sinyal.indisler, _gercek(sinyal.degerler),
                    renk[anahtar], isaret=isaret, boyut=4,
                )
                eksen_cikis.plot([], [], color=renk[anahtar], marker=isaret, label=etiket)
            eksen_cikis.legend(
                loc="upper right", fontsize=7, frameon=False, labelcolor=renk["on"]
            )
        else:
            eksen_cikis.text(
                0.5,
                0.5,
                M["lti_giris_yok"],
                transform=eksen_cikis.transAxes,
                ha="center",
                va="center",
                color=renk["soluk"],
                fontsize=8,
            )
        self._grafik.ciz()

    # ------------------------------------------------------------------
    # Tema / yaşam döngüsü
    # ------------------------------------------------------------------
    def tema_ayarla(self, tema: str) -> None:
        """Paneli yeni temayla yeniden çizer."""
        self._tema = tema
        self._grafik.tema_ayarla(tema)
        if self._h is not None:
            self._ciz()
        else:
            self._grafik.bosalt(M["lti_veri_yok"])

    def etkinles(self) -> None:
        """Sekme görünür olduğunda, girdi değiştiyse analizi tazeler."""
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi:
            self.yenile()
            return
        if not (
            ayni_sinyal(x, self._x)
            and ayni_sinyal(h, self._h)
            and self._son_kesik == self._kesik_mi()
        ):
            self.yenile()

    def destroy(self) -> None:  # noqa: D401 - Tk yaşam döngüsü
        super().destroy()
