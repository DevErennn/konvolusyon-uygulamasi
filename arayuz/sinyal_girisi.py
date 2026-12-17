"""Yeniden kullanılabilir sinyal giriş paneli.

Panel dört kaynağı destekler: elle değer listesi, hazır sinyal, güvenli
ifade ve dosya. Her değişiklikte isteğe bağlı bir geri çağırma tetiklenir;
ana sekme bu sayede anlık önizleme çizer.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, ttk

from konvolusyon.dogrulama import metinden_sinyal
from konvolusyon.dosya_io import sinyal_oku
from konvolusyon.hatalar import GirdiAyristirmaHatasi, KonvolusyonHatasi
from konvolusyon.sinyal import Sinyal
from konvolusyon.sinyaller import (
    birim_basamak,
    birim_darbe,
    blackman,
    darbe_katarı,
    dikdortgen,
    gauss,
    hamming,
    hanning,
    ifadeden,
    kare_dalga,
    kosinus,
    rampa,
    rastgele_gauss,
    rastgele_uniform,
    sinc,
    sinus,
    sonumlu_sinus,
    testere_disi,
    ucgen,
    ustel,
)
from konvolusyon.yardimci import sayi_metni

from .metinler import METINLER as M
from .ortak import ondalik_oku, tamsayi_oku


@dataclass(frozen=True)
class Parametre:
    """Hazır sinyal üretecinin sayısal parametresi."""

    anahtar: str
    etiket: str
    varsayilan: str
    tamsayi: bool = False


HAZIR_TANIMLAR: dict[str, tuple[Callable[..., Sinyal], tuple[Parametre, ...]]] = {
    "Birim darbe δ[n−k]": (
        birim_darbe,
        (Parametre("k", "k", "0", True), Parametre("genlik", "Genlik", "1")),
    ),
    "Birim basamak u[n−k]": (
        birim_basamak,
        (Parametre("k", "k", "0", True), Parametre("genlik", "Genlik", "1")),
    ),
    "Dikdörtgen": (dikdortgen, (Parametre("genlik", "Genlik", "1"),)),
    "Üçgen": (ucgen, (Parametre("genlik", "Genlik", "1"),)),
    "Rampa": (rampa, (Parametre("egim", "Eğim", "1"),)),
    "Üstel aⁿ": (ustel, (Parametre("a", "a", "0.8"),)),
    "Sinüs": (
        sinus,
        (
            Parametre("genlik", "Genlik", "1"),
            Parametre("frekans", "Frekans", "0.1"),
            Parametre("faz", "Faz", "0"),
        ),
    ),
    "Kosinüs": (
        kosinus,
        (
            Parametre("genlik", "Genlik", "1"),
            Parametre("frekans", "Frekans", "0.1"),
            Parametre("faz", "Faz", "0"),
        ),
    ),
    "Sönümlü sinüs": (
        sonumlu_sinus,
        (
            Parametre("genlik", "Genlik", "1"),
            Parametre("frekans", "Frekans", "0.1"),
            Parametre("sonum", "Sönüm", "0.05"),
            Parametre("faz", "Faz", "0"),
        ),
    ),
    "Kare dalga": (
        kare_dalga,
        (
            Parametre("genlik", "Genlik", "1"),
            Parametre("frekans", "Frekans", "0.1"),
            Parametre("faz", "Faz", "0"),
        ),
    ),
    "Testere dişi": (
        testere_disi,
        (
            Parametre("genlik", "Genlik", "1"),
            Parametre("frekans", "Frekans", "0.1"),
            Parametre("faz", "Faz", "0"),
        ),
    ),
    "Darbe katarı": (
        darbe_katarı,
        (Parametre("periyot", "Periyot", "5", True), Parametre("genlik", "Genlik", "1")),
    ),
    "Gauss": (
        gauss,
        (
            Parametre("ortalama", "Ortalama", "0"),
            Parametre("standart_sapma", "Std. sapma", "1"),
        ),
    ),
    "Sinc": (
        sinc,
        (Parametre("kesim", "Kesim", "1"), Parametre("merkez", "Merkez", "0")),
    ),
    "Hamming penceresi": (hamming, ()),
    "Hanning penceresi": (hanning, ()),
    "Blackman penceresi": (blackman, ()),
    "Rastgele (düzgün)": (
        rastgele_uniform,
        (
            Parametre("alt", "Alt", "-1"),
            Parametre("ust", "Üst", "1"),
            Parametre("tohum", "Tohum", "0", True),
        ),
    ),
    "Rastgele (Gauss)": (
        rastgele_gauss,
        (
            Parametre("ortalama", "Ortalama", "0"),
            Parametre("standart_sapma", "Std. sapma", "1"),
            Parametre("tohum", "Tohum", "0", True),
        ),
    ),
}

SONSUZ_SINYALLER = frozenset(
    {
        "Birim basamak u[n−k]",
        "Rampa",
        "Üstel aⁿ",
        "Sinüs",
        "Kosinüs",
        "Sönümlü sinüs",
        "Kare dalga",
        "Testere dişi",
        "Darbe katarı",
        "Sinc",
    }
)
"""Tanımı gereği sonsuz uzun olan, uygulamada pencereyle kesilen sinyaller."""

KAYNAKLAR = ("Elle", "Hazır sinyal", "İfade", "Dosyadan")


def sinyal_metni(sinyal: Sinyal) -> str:
    """Bir sinyali elle giriş kutusuna yazılabilecek kayıpsız metne çevirir."""
    return ", ".join(sayi_metni(deger) for deger in sinyal.degerler.tolist())


class SinyalGirisPaneli(ttk.LabelFrame):
    """Tek bir sinyal için kaynak seçimi ve değer girişi paneli."""

    def __init__(
        self,
        master: tk.Misc,
        ad: str,
        baslangic: int = 0,
        uzunluk: int = 10,
        metin: str = "",
        on_degisim: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(master, text=ad, padding=6)
        self.ad = ad
        self.on_degisim = on_degisim
        self._zamanlayici: str | None = None
        self._yuklenen_yol: str = ""

        self._kaynak = tk.StringVar(value=KAYNAKLAR[0])
        self._baslangic = tk.StringVar(value=str(baslangic))
        self._uzunluk = tk.StringVar(value=str(uzunluk))
        self._metin = tk.StringVar(value=metin)
        self._ifade = tk.StringVar(value="0.5**n * (n >= 0)")
        self._dosya = tk.StringVar(value="")
        self._hazir = tk.StringVar(value=next(iter(HAZIR_TANIMLAR)))
        self._parametreler: dict[str, tk.StringVar] = {}
        self._hata = tk.StringVar(value="")

        ust = ttk.Frame(self)
        ust.pack(fill="x")
        ttk.Label(ust, text=M["kaynak"] + ":").pack(side="left")
        self._kaynak_kutusu = ttk.Combobox(
            ust,
            textvariable=self._kaynak,
            values=KAYNAKLAR,
            state="readonly",
            width=13,
        )
        self._kaynak_kutusu.pack(side="left", padx=(4, 0))
        self._kaynak_kutusu.bind("<<ComboboxSelected>>", self._kaynak_degisti)

        self._dinamik = ttk.Frame(self)
        self._dinamik.pack(fill="x", pady=(5, 0))

        alt = ttk.Frame(self)
        alt.pack(fill="x", pady=(5, 0))
        ttk.Label(alt, text=M["baslangic"] + ":").pack(side="left")
        ttk.Entry(alt, textvariable=self._baslangic, width=5).pack(
            side="left", padx=(3, 8)
        )
        ttk.Label(alt, text=M["uzunluk"] + ":").pack(side="left")
        self._uzunluk_kutusu = ttk.Entry(alt, textvariable=self._uzunluk, width=5)
        self._uzunluk_kutusu.pack(side="left", padx=(3, 0))

        self._hata_etiketi = ttk.Label(
            self, textvariable=self._hata, style="Hata.TLabel", wraplength=360
        )
        self._hata_etiketi.pack(fill="x", pady=(3, 0))

        for degisken in (
            self._kaynak,
            self._baslangic,
            self._uzunluk,
            self._metin,
            self._ifade,
            self._dosya,
            self._hazir,
        ):
            degisken.trace_add("write", self._bildir)

        self._kaynak_degisti()

    # ------------------------------------------------------------------
    # Dinamik içerik
    # ------------------------------------------------------------------
    def _temizle_dinamik(self) -> None:
        for cocuk in self._dinamik.winfo_children():
            cocuk.destroy()

    def _kaynak_degisti(self, *_olay: object) -> None:
        self._temizle_dinamik()
        kaynak = self._kaynak.get()
        if kaynak == "Elle":
            ttk.Label(self._dinamik, text=M["degerler"] + ":").pack(anchor="w")
            giris = ttk.Entry(self._dinamik, textvariable=self._metin)
            giris.pack(fill="x", pady=(2, 0))
            ttk.Label(
                self._dinamik, text=M["degerler_ipucu"], style="Soluk.TLabel"
            ).pack(anchor="w")
        elif kaynak == "Hazır sinyal":
            secim = ttk.Combobox(
                self._dinamik,
                textvariable=self._hazir,
                values=list(HAZIR_TANIMLAR),
                state="readonly",
            )
            secim.pack(fill="x")
            secim.bind("<<ComboboxSelected>>", self._hazir_degisti)
            self._parametre_cercevesi = ttk.Frame(self._dinamik)
            self._parametre_cercevesi.pack(fill="x", pady=(4, 0))
            self._hazir_degisti()
        elif kaynak == "İfade":
            ttk.Label(self._dinamik, text=M["ifade"] + ":").pack(anchor="w")
            ttk.Entry(self._dinamik, textvariable=self._ifade).pack(
                fill="x", pady=(2, 0)
            )
            ttk.Label(
                self._dinamik, text=M["ifade_ipucu"], style="Soluk.TLabel"
            ).pack(anchor="w")
        else:  # Dosyadan
            satir = ttk.Frame(self._dinamik)
            satir.pack(fill="x")
            ttk.Button(
                satir, text=M["dosya_sec"], command=self.dosya_sec
            ).pack(side="left")
            ttk.Label(
                satir,
                textvariable=self._dosya,
                style="Soluk.TLabel",
                wraplength=240,
            ).pack(side="left", padx=(6, 0))

        self._uzunluk_kutusu.configure(
            state="normal" if kaynak in ("Hazır sinyal", "İfade") else "disabled"
        )
        self._bildir()

    def _hazir_degisti(self, *_olay: object) -> None:
        for cocuk in self._parametre_cercevesi.winfo_children():
            cocuk.destroy()
        _, parametreler = HAZIR_TANIMLAR[self._hazir.get()]
        self._parametreler = {}
        if not parametreler:
            ttk.Label(
                self._parametre_cercevesi,
                text="Bu sinyalin ek parametresi yok.",
                style="Soluk.TLabel",
            ).grid(row=0, column=0, sticky="w")
            return
        for sira, parametre in enumerate(parametreler):
            satir, sutun = divmod(sira, 2)
            degisken = tk.StringVar(value=parametre.varsayilan)
            degisken.trace_add("write", self._bildir)
            self._parametreler[parametre.anahtar] = degisken
            ttk.Label(self._parametre_cercevesi, text=parametre.etiket + ":").grid(
                row=satir, column=sutun * 2, sticky="e", padx=(0, 2), pady=1
            )
            ttk.Entry(
                self._parametre_cercevesi, textvariable=degisken, width=8
            ).grid(row=satir, column=sutun * 2 + 1, sticky="w", padx=(0, 10), pady=1)

    # ------------------------------------------------------------------
    # Bildirim / önizleme
    # ------------------------------------------------------------------
    def _bildir(self, *_olay: object) -> None:
        if self.on_degisim is None:
            return
        if self._zamanlayici is not None:
            try:
                self.after_cancel(self._zamanlayici)
            except tk.TclError:  # pragma: no cover - pencere kapanırken
                pass
        self._zamanlayici = self.after(350, self._bildir_gecikmeli)

    def _bildir_gecikmeli(self) -> None:
        self._zamanlayici = None
        if self.on_degisim is not None:
            self.on_degisim()

    # ------------------------------------------------------------------
    # Üretim
    # ------------------------------------------------------------------
    def _baslangic_degeri(self) -> int:
        return tamsayi_oku(self._baslangic.get(), M["baslangic"])

    def _uzunluk_degeri(self) -> int:
        uzunluk = tamsayi_oku(self._uzunluk.get(), M["uzunluk"])
        if uzunluk < 1:
            raise GirdiAyristirmaHatasi(M["uzunluk"] + " en az 1 olmalı.")
        return uzunluk

    def _elle_sinyal(self) -> Sinyal:
        return metinden_sinyal(
            self._metin.get(), baslangic=self._baslangic_degeri(), ad=self.ad
        )

    def _ifade_sinyal(self) -> Sinyal:
        ifade = self._ifade.get().strip()
        if not ifade:
            raise GirdiAyristirmaHatasi(M["ifade"] + " boş olamaz.")
        return ifadeden(
            ifade,
            baslangic=self._baslangic_degeri(),
            uzunluk=self._uzunluk_degeri(),
            ad=self.ad,
        )

    def _hazir_sinyal(self) -> Sinyal:
        islev, parametreler = HAZIR_TANIMLAR[self._hazir.get()]
        kwargs: dict[str, float | int] = {}
        for parametre in parametreler:
            metin = self._parametreler[parametre.anahtar].get()
            if parametre.tamsayi:
                kwargs[parametre.anahtar] = tamsayi_oku(metin, parametre.etiket)
            else:
                kwargs[parametre.anahtar] = ondalik_oku(metin, parametre.etiket)
        return islev(
            baslangic=self._baslangic_degeri(),
            uzunluk=self._uzunluk_degeri(),
            **kwargs,
        )

    def _dosya_sinyal(self) -> Sinyal:
        if not self._yuklenen_yol:
            raise GirdiAyristirmaHatasi("Önce bir dosya seçin.")
        return sinyal_oku(self._yuklenen_yol, baslangic=self._baslangic_degeri())

    def sinyal_uret(self) -> Sinyal:
        """Seçili kaynaktan sinyal üretir.

        Raises:
            GirdiAyristirmaHatasi: Girdi ayrıştırılamıyorsa.
            GecersizSinyalHatasi: Üretilen sinyal geçersizse.
        """
        self._hata.set("")
        try:
            kaynak = self._kaynak.get()
            if kaynak == "Elle":
                sinyal = self._elle_sinyal()
            elif kaynak == "Hazır sinyal":
                sinyal = self._hazir_sinyal()
            elif kaynak == "İfade":
                sinyal = self._ifade_sinyal()
            else:
                sinyal = self._dosya_sinyal()
        except KonvolusyonHatasi as exc:
            self._hata.set(str(exc))
            raise
        self._hata.set("")
        if sinyal.ad != self.ad:
            # Hazır üreteçler ve dosya okuyucu kendi adlarını verir; grafik ve
            # dışa aktarılan dosyalarda panelin adı (x[n]/h[n]) görünmelidir.
            sinyal = Sinyal(sinyal.degerler, sinyal.baslangic, self.ad)
        return sinyal

    def sinyal_uret_veya_none(self) -> Sinyal | None:
        """Hata durumunda uyarı etiketini güncelleyip ``None`` döndürür.

        Boş panel (ör. Temizle'den sonra) henüz hata sayılmaz.
        """
        if self.bos_mu:
            self._hata.set("")
            return None
        try:
            return self.sinyal_uret()
        except KonvolusyonHatasi:
            return None

    # ------------------------------------------------------------------
    # Yardımcılar
    # ------------------------------------------------------------------
    @property
    def bos_mu(self) -> bool:
        """Kullanıcı henüz veri girmedi mi?"""
        kaynak = self._kaynak.get()
        if kaynak == "Elle":
            return not self._metin.get().strip()
        return kaynak == "Dosyadan" and not self._yuklenen_yol

    @property
    def kesik_mi(self) -> bool:
        """Sinyal, sonsuz bir tanımın pencereyle kesilmiş hâli olabilir mi?"""
        kaynak = self._kaynak.get()
        return kaynak == "İfade" or (
            kaynak == "Hazır sinyal" and self._hazir.get() in SONSUZ_SINYALLER
        )

    def durum_al(self) -> dict[str, object]:
        """Panelin tüm girdisini (kaynak türü dâhil) sözlük olarak döndürür."""
        return {
            "kaynak": self._kaynak.get(),
            "baslangic": self._baslangic.get(),
            "uzunluk": self._uzunluk.get(),
            "metin": self._metin.get(),
            "ifade": self._ifade.get(),
            "dosya": self._dosya.get(),
            "yol": self._yuklenen_yol,
            "hazir": self._hazir.get(),
            "parametreler": {a: d.get() for a, d in self._parametreler.items()},
        }

    def durum_yukle(self, durum: dict[str, object]) -> None:
        """:meth:`durum_al` ile alınan girdiyi panele geri yükler."""
        self._yuklenen_yol = str(durum["yol"])
        for anahtar, degisken in (
            ("kaynak", self._kaynak),
            ("baslangic", self._baslangic),
            ("uzunluk", self._uzunluk),
            ("metin", self._metin),
            ("ifade", self._ifade),
            ("dosya", self._dosya),
            ("hazir", self._hazir),
        ):
            degisken.set(str(durum[anahtar]))
        self._parametreler = {}
        self._kaynak_degisti()
        parametreler = durum["parametreler"]
        assert isinstance(parametreler, dict)
        for anahtar, deger in parametreler.items():
            if anahtar in self._parametreler:
                self._parametreler[anahtar].set(str(deger))

    def dosya_sec(self) -> None:
        """Dosya seçme penceresini açar ve seçilen sinyali hatırlar."""
        yol = filedialog.askopenfilename(
            title=M["dosya_sec_penceresi"],
            filetypes=[
                ("Sinyal dosyaları", "*.csv *.txt *.json"),
                (M["dosya_sec_penceresi_tum"], "*.*"),
            ],
        )
        if not yol:
            return
        self._yuklenen_yol = yol
        self._dosya.set(Path(yol).name)
        try:
            sinyal_oku(yol, baslangic=self._baslangic_degeri())
        except KonvolusyonHatasi as exc:
            self._hata.set(str(exc))
            return
        self._hata.set("")
        self._bildir()

    def ayarla(
        self,
        metin: str,
        baslangic: int = 0,
        kaynak: str = "Elle",
    ) -> None:
        """Paneli programatik olarak doldurur (örnek/oturum yüklemede)."""
        if kaynak not in KAYNAKLAR:
            kaynak = "Elle"
        if self._kaynak.get() != kaynak:
            self._kaynak.set(kaynak)
            self._kaynak_degisti()
        self._baslangic.set(str(baslangic))
        if kaynak == "Elle":
            self._metin.set(metin)
        elif kaynak == "İfade":
            self._ifade.set(metin)
        self._bildir()

    def set_metin(self, metin: str, baslangic: int | None = None) -> None:
        """Elle giriş metnini ayarlar (testler ve örnekler için)."""
        self._kaynak.set("Elle")
        self._kaynak_degisti()
        if baslangic is not None:
            self._baslangic.set(str(baslangic))
        self._metin.set(metin)

    def temizle(self) -> None:
        """Paneli başlangıç durumuna döndürür."""
        self._kaynak.set("Elle")
        self._kaynak_degisti()
        self._metin.set("")
        self._ifade.set("0.5**n * (n >= 0)")
        self._baslangic.set("0")
        self._uzunluk.set("10")
        self._dosya.set("")
        self._yuklenen_yol = ""
        self._hata.set("")

    def destroy(self) -> None:  # noqa: D401 - Tk arayüzü
        if self._zamanlayici is not None:
            try:
                self.after_cancel(self._zamanlayici)
            except tk.TclError:  # pragma: no cover
                pass
            self._zamanlayici = None
        super().destroy()
