"""Sekme 2: flip-and-slide konvolüsyon animasyonu.

``x[k]`` ile kaydırılıp ters çevrilmiş ``h[n-k]`` üst üste çizilir; altta
çarpım terimleri ve ``y[n]``'in adım adım dolan değerleri gösterilir. Zamanlayıcı
``after`` tabanlıdır; pencere kapanırken iptal edilir.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np

from konvolusyon.cekirdek import konvolusyon
from konvolusyon.hatalar import KonvolusyonHatasi
from konvolusyon.sinyal import Sinyal

from .grafik_panelleri import GrafikPaneli, eksen_bicimlendir, stem_ciz
from .metinler import METINLER as M
from .ortak import SinyalSaglayici, ayni_sinyal, kisa_sayi
from .temalar import metin_kutusu_renklendir

MAKS_ANIMASYON_ORNEK = 2000
"""Animasyon için sinyal başına izin verilen en fazla örnek sayısı."""

MAKS_TABLO_ORNEK = 400
"""Tabloyla konvolüsyon görünümü için en fazla ``N*M`` çarpımı."""

VARSAYILAN_HIZ_MS = 650
MIN_HIZ_MS = 150
MAKS_HIZ_MS = 1600


def _gorunen(degerler: np.ndarray) -> tuple[np.ndarray, bool]:
    """Karmaşık dizide gerçek kısmı döndürür; ikinci öğe karmaşıklık bayrağı."""
    if np.iscomplexobj(degerler):
        return np.asarray(degerler.real, dtype=float), True
    return np.asarray(degerler, dtype=float), False


class AnimasyonSekmesi(ttk.Frame):
    """Adım adım konvolüsyon sekmesi."""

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
        self._y: Sinyal | None = None
        self._adim = 0
        self._oynatiliyor = False
        self._zamanlayici: str | None = None
        self._hiz = VARSAYILAN_HIZ_MS
        self._tablo_penceresi: tk.Toplevel | None = None
        self._insa_et()

    # ------------------------------------------------------------------
    # Arayüz
    # ------------------------------------------------------------------
    def _insa_et(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        kontrol = ttk.Frame(self)
        kontrol.grid(row=0, column=0, sticky="ew")
        ttk.Button(
            kontrol, text=M["anim_sinyalleri_al"], command=self.yenile
        ).pack(side="left", padx=(0, 6))

        self._oynat_dugme = ttk.Button(
            kontrol, text=M["anim_oynat"], style="Vurgu.TButton", command=self.oynat_duraklat
        )
        self._oynat_dugme.pack(side="left", padx=3)
        ttk.Button(kontrol, text=M["anim_sifirla"], command=self.sifirla).pack(
            side="left", padx=3
        )
        ttk.Button(kontrol, text=M["anim_geri"], command=self.geri).pack(
            side="left", padx=3
        )
        ttk.Button(kontrol, text=M["anim_ileri"], command=self.ilerle).pack(
            side="left", padx=3
        )

        ttk.Label(kontrol, text="n =").pack(side="left", padx=(10, 2))
        self._n_degiskeni = tk.StringVar(value="0")
        self._n_kutusu = ttk.Spinbox(
            kontrol,
            from_=0,
            to=0,
            width=6,
            textvariable=self._n_degiskeni,
            command=self._n_kutusundan_git,
        )
        self._n_kutusu.pack(side="left")
        self._n_kutusu.bind("<Return>", lambda _olay: self._n_kutusundan_git())

        ttk.Label(kontrol, text=M["anim_hiz"] + ":").pack(side="left", padx=(10, 2))
        self._hiz_olcegi = ttk.Scale(
            kontrol,
            from_=MIN_HIZ_MS,
            to=MAKS_HIZ_MS,
            value=MIN_HIZ_MS + MAKS_HIZ_MS - VARSAYILAN_HIZ_MS,
            command=self._hiz_degisti,  # sağa çekmek hızlandırır
            length=110,
        )
        self._hiz_olcegi.pack(side="left")

        self._carpim_gorunur = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            kontrol,
            text=M["anim_carpim"],
            variable=self._carpim_gorunur,
            command=self._ciz,
        ).pack(side="left", padx=(10, 3))
        ttk.Button(kontrol, text=M["anim_tablo"], command=self.tablo_goster).pack(
            side="left", padx=3
        )

        self._bilgi = tk.StringVar(value=M["anim_veri_yok"])
        ttk.Label(
            self, textvariable=self._bilgi, style="Soluk.TLabel", wraplength=1200
        ).grid(row=1, column=0, sticky="ew", pady=(4, 2))

        self._grafik = GrafikPaneli(
            self, satir=3, sutun=1, tema=self._tema, yukseklik=5.0, genislik=6.0
        )
        self._grafik.grid(row=2, column=0, sticky="nsew")

        dokum = ttk.LabelFrame(self, text=M["anim_dokum_baslik"], padding=4)
        dokum.grid(row=3, column=0, sticky="ew", pady=(6, 0))
        dokum.columnconfigure(0, weight=1)
        self._dokum = tk.Text(dokum, height=3, wrap="word", state="disabled")
        self._dokum.grid(row=0, column=0, sticky="ew")
        metin_kutusu_renklendir(self._dokum, self._tema)

        self._grafik.bosalt(M["anim_veri_yok"])

    # ------------------------------------------------------------------
    # Veri yükleme
    # ------------------------------------------------------------------
    def yenile(self) -> None:
        """Ana sekmedeki x ve h sinyallerini alıp animasyonu sıfırlar."""
        self.durdur()
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi as exc:
            self._temizle_veri()
            self._bilgi.set(str(exc))
            self._grafik.bosalt(M["anim_veri_yok"])
            return
        if x.uzunluk > MAKS_ANIMASYON_ORNEK or h.uzunluk > MAKS_ANIMASYON_ORNEK:
            self._temizle_veri()
            self._bilgi.set(M["anim_cok_uzun"].format(maks=MAKS_ANIMASYON_ORNEK))
            self._grafik.bosalt(M["anim_veri_yok"])
            return
        self._x, self._h = x, h
        self._y = konvolusyon(x, h, "vektor")
        self._adim = 0
        self._n_degiskeni.set(str(self._y.baslangic))
        self._n_kutusu.configure(from_=int(self._y.baslangic), to=int(self._y.bitis))
        self._bilgi.set(
            M["anim_bilgi"].format(
                n=x.uzunluk,
                m=h.uzunluk,
                uzunluk=self._y.uzunluk,
                bas=self._y.baslangic,
                son=self._y.bitis,
            )
        )
        self._ciz()

    def _temizle_veri(self) -> None:
        self._x = self._h = self._y = None
        self._adim = 0
        self._oynatiliyor = False

    # ------------------------------------------------------------------
    # Adım denetimi
    # ------------------------------------------------------------------
    @property
    def adim_sayisi(self) -> int:
        """Animasyondaki toplam adım sayısı (``N+M-1``)."""
        return 0 if self._y is None else self._y.uzunluk

    @property
    def adim(self) -> int:
        """Geçerli adım indeksi (0 tabanlı)."""
        return self._adim

    @property
    def dokum(self) -> str:
        """Geçerli adımın sayısal döküm metni."""
        return self._dokum.get("1.0", "end").strip()

    def _n_kutusundan_git(self) -> None:
        if self._y is None:
            return
        try:
            n = int(self._n_degiskeni.get())
        except ValueError:
            self._n_degiskeni.set(str(int(self._y.indisler[self._adim])))
            return
        konum = int(np.searchsorted(self._y.indisler, n))
        self._adim_ayarla(konum)

    def n_ye_git(self, n: int) -> None:
        """Belirtilen zaman indeksine atlar (destek dışındaysa sınırlar)."""
        if self._y is None:
            return
        konum = int(np.searchsorted(self._y.indisler, int(n)))
        self._adim_ayarla(konum)

    def ilerle(self) -> None:
        """Bir adım ilerler."""
        if self._y is None:
            return
        if self._adim >= self._y.uzunluk - 1:
            self._duraklat()
            return
        self._adim_ayarla(self._adim + 1)

    def geri(self) -> None:
        """Bir adım geriler."""
        if self._y is None:
            return
        self._adim_ayarla(self._adim - 1)

    def sifirla(self) -> None:
        """Animasyonu ilk adıma döndürür."""
        if self._y is None:
            return
        self._duraklat()
        self._adim_ayarla(0)

    def oynat_duraklat(self) -> None:
        """Oynatmayı başlatır veya duraklatır."""
        if self._y is None:
            return
        if self._oynatiliyor:
            self._duraklat()
            return
        if self._adim >= self._y.uzunluk - 1:
            self._adim_ayarla(0)
        self._oynatiliyor = True
        self._oynat_dugme.configure(text=M["anim_duraklat"])
        self._zamanlayici = self.after(self._hiz, self._oynat_adimi)

    def _oynat_adimi(self) -> None:
        self._zamanlayici = None
        if not self._oynatiliyor or self._y is None:
            return
        if self._adim >= self._y.uzunluk - 1:
            self._duraklat()
            self._bilgi.set(M["anim_bitti"])
            return
        self._adim_ayarla(self._adim + 1)
        self._zamanlayici = self.after(self._hiz, self._oynat_adimi)

    def _duraklat(self) -> None:
        self._oynatiliyor = False
        self._oynat_dugme.configure(text=M["anim_oynat"])
        if self._zamanlayici is not None:
            try:
                self.after_cancel(self._zamanlayici)
            except tk.TclError:  # pragma: no cover - pencere kapanırken
                pass
            self._zamanlayici = None

    def _hiz_degisti(self, deger: str) -> None:
        try:
            self._hiz = MIN_HIZ_MS + MAKS_HIZ_MS - int(float(deger))
        except (TypeError, ValueError):
            self._hiz = VARSAYILAN_HIZ_MS

    def _adim_ayarla(self, konum: int) -> None:
        if self._y is None:
            return
        self._adim = max(0, min(self._y.uzunluk - 1, int(konum)))
        self._n_degiskeni.set(str(int(self._y.indisler[self._adim])))
        self._ciz()

    # ------------------------------------------------------------------
    # Çizim
    # ------------------------------------------------------------------
    def _ciz(self) -> None:
        if self._y is None or self._x is None or self._h is None:
            return
        renk = self._grafik.renk()
        n = int(self._y.indisler[self._adim])
        eksen_x, eksen_carpim, eksen_y = self._grafik.eksenler

        # Üst: x[k] ve h[n-k]
        eksen_x.clear()
        eksen_bicimlendir(
            eksen_x,
            renk,
            baslik=M["anim_ust_baslik"].format(n=n),
            xlabel="k",
            ylabel="Genlik",
        )
        x_deger, x_karmasik = _gorunen(self._x.degerler)
        stem_ciz(eksen_x, self._x.indisler, x_deger, renk["x"], MAKS_ANIMASYON_ORNEK)
        h_kaydirilmis = self._h.ters_cevir().kaydir(n)
        h_deger, h_karmasik = _gorunen(h_kaydirilmis.degerler)
        stem_ciz(
            eksen_x,
            h_kaydirilmis.indisler,
            h_deger,
            renk["h"],
            MAKS_ANIMASYON_ORNEK,
            isaret="s",
        )
        eksen_x.plot([], [], color=renk["x"], marker="o", label="x[k]")
        eksen_x.plot([], [], color=renk["h"], marker="s", label="h[n−k]")
        eksen_x.legend(
            loc="best", fontsize=7, frameon=False, labelcolor=renk["on"]
        )
        if x_karmasik or h_karmasik:
            eksen_x.text(
                0.01,
                0.95,
                "(gerçek kısım)",
                transform=eksen_x.transAxes,
                color=renk["soluk"],
                fontsize=7,
                va="top",
            )

        # Orta: x[k] h[n-k] çarpım terimleri
        eksen_carpim.clear()
        urun = self._urun_terimleri(n)
        if self._carpim_gorunur.get():
            eksen_carpim.set_visible(True)
            eksen_bicimlendir(
                eksen_carpim,
                renk,
                baslik=M["anim_orta_baslik"],
                xlabel="k",
                ylabel="Çarpım",
            )
            stem_ciz(
                eksen_carpim,
                urun[0],
                urun[1],
                renk["vurgu"],
                MAKS_ANIMASYON_ORNEK,
            )
        else:
            eksen_carpim.set_visible(False)

        # Alt: y[n] ilerlemesi
        eksen_y.clear()
        eksen_bicimlendir(
            eksen_y,
            renk,
            baslik=M["anim_alt_baslik"].format(adim=self._adim + 1, toplam=self._y.uzunluk),
            xlabel="n",
            ylabel="y[n]",
        )
        y_deger, y_karmasik = _gorunen(self._y.degerler)
        bitis = self._adim + 1
        stem_ciz(
            eksen_y,
            self._y.indisler[:bitis],
            y_deger[:bitis],
            renk["y"],
            MAKS_ANIMASYON_ORNEK,
        )
        if bitis < y_deger.size:
            eksen_y.plot(
                self._y.indisler[bitis:],
                y_deger[bitis:],
                linestyle="none",
                marker="o",
                markersize=3,
                color=renk["soluk"],
                alpha=0.35,
            )
        if y_deger.size:
            eksen_y.plot(
                [self._y.indisler[self._adim]],
                [y_deger[self._adim]],
                marker="D",
                markersize=7,
                color=renk["vurgu"],
            )
            eksen_y.text(
                0.02,
                0.92,
                f"y[{n}] = {kisa_sayi(self._y.degerler[self._adim])}",
                transform=eksen_y.transAxes,
                color=renk["vurgu"],
                fontsize=8,
                va="top",
            )
        if y_karmasik:
            eksen_y.text(
                0.98,
                0.92,
                "(gerçek kısım)",
                transform=eksen_y.transAxes,
                ha="right",
                color=renk["soluk"],
                fontsize=7,
                va="top",
            )

        self._dokum_yaz(n)
        self._grafik.ciz()

    def _urun_terimleri(self, n: int) -> tuple[np.ndarray, np.ndarray]:
        """``k`` indeksleri ve ``x[k] h[n-k]`` çarpımlarını döndürür."""
        if self._x is None or self._h is None:
            return np.array([], dtype=int), np.array([])
        indisler = self._x.indisler
        h_degerleri = np.array([self._h[int(n - k)] for k in indisler])
        urun = np.asarray(self._x.degerler) * h_degerleri
        if np.iscomplexobj(urun):
            urun = urun.real
        return indisler, np.asarray(urun, dtype=float)

    def _dokum_yaz(self, n: int) -> None:
        if self._x is None or self._h is None or self._y is None:
            return
        terimler: list[tuple[int, complex | float, complex | float]] = []
        for k in self._x.indisler:
            xk = self._x[int(k)]
            hk = self._h[int(n - k)]
            if abs(complex(xk)) == 0.0 or abs(complex(hk)) == 0.0:
                continue
            terimler.append((int(k), xk, hk))

        if not terimler:
            ifade = "tüm çarpımlar sıfır"
        else:
            parcalar = [f"({kisa_sayi(xk)})·({kisa_sayi(hk)})" for _, xk, hk in terimler]
            if len(parcalar) > 10:
                parcalar = parcalar[:5] + ["…"] + parcalar[-4:]
            ifade = " + ".join(parcalar)
        metin = (
            M["anim_dokum_satiri"].format(n=n, ifade=ifade)
            + "  =  "
            + kisa_sayi(self._y.degerler[self._adim])
        )
        self._dokum.configure(state="normal")
        self._dokum.delete("1.0", "end")
        self._dokum.insert("1.0", metin)
        self._dokum.configure(state="disabled")

    # ------------------------------------------------------------------
    # Tabloyla konvolüsyon
    # ------------------------------------------------------------------
    def tablo_goster(self) -> None:
        """Küçük sinyaller için çarpım tablosu ve köşegen toplamlarını açar."""
        if self._x is None or self._h is None or self._y is None:
            messagebox.showwarning(M["uyari"], M["anim_veri_yok"], parent=self)
            return
        if self._x.uzunluk * self._h.uzunluk > MAKS_TABLO_ORNEK:
            messagebox.showwarning(
                M["uyari"],
                M["anim_tablo_cok_buyuk"].format(maks=MAKS_TABLO_ORNEK),
                parent=self,
            )
            return
        if self._tablo_penceresi is not None and self._tablo_penceresi.winfo_exists():
            self._tablo_penceresi.lift()
            return

        pencere = tk.Toplevel(self)
        self._tablo_penceresi = pencere
        pencere.title(M["anim_tablo_baslik"].format(ad=self._y.ad))
        cerceve = ttk.Frame(pencere, padding=8)
        cerceve.pack(fill="both", expand=True)

        ttk.Label(cerceve, text=M["anim_polinom"], style="Soluk.TLabel").pack(
            anchor="w", pady=(0, 6)
        )
        kolonlar = ["x[k]\\h[j]"] + [str(int(j)) for j in self._h.indisler]
        tablo = ttk.Treeview(
            cerceve, columns=kolonlar, show="headings", height=min(12, self._x.uzunluk)
        )
        for kolon in kolonlar:
            tablo.heading(kolon, text=kolon)
            tablo.column(kolon, width=64, anchor="center", stretch=False)
        for k in self._x.indisler:
            degerler = [str(int(k))] + [
                kisa_sayi(self._x[int(k)] * self._h[int(j)]) for j in self._h.indisler
            ]
            tablo.insert("", "end", values=degerler)
        tablo.pack(fill="both", expand=True)

        ttk.Label(cerceve, text=M["anim_kosegen"], style="Soluk.TLabel").pack(
            anchor="w", pady=(6, 2)
        )
        ozet = tk.Text(cerceve, height=5, wrap="word", state="disabled")
        satirlar: list[str] = []
        for n in self._y.indisler:
            parcalar = [
                f"x[{int(k)}]h[{int(n - k)}]"
                for k in self._x.indisler
                if abs(complex(self._x[int(k)] * self._h[int(n - k)])) > 0.0
            ]
            satirlar.append(
                f"y[{int(n)}] = " + (" + ".join(parcalar) if parcalar else "0")
                + f" = {kisa_sayi(self._y.degerler[int(n) - int(self._y.baslangic)])}"
            )
        ozet.configure(state="normal")
        ozet.insert("1.0", "\n".join(satirlar))
        ozet.configure(state="disabled")
        ozet.pack(fill="x")
        ttk.Button(cerceve, text=M["kapat"], command=pencere.destroy).pack(
            anchor="e", pady=(6, 0)
        )

    # ------------------------------------------------------------------
    # Tema / yaşam döngüsü
    # ------------------------------------------------------------------
    def tema_ayarla(self, tema: str) -> None:
        """Paneli yeni temayla yeniden çizer."""
        self._tema = tema
        self._grafik.tema_ayarla(tema)
        metin_kutusu_renklendir(self._dokum, tema)
        if self._y is None:
            self._grafik.bosalt(M["anim_veri_yok"])
        self._ciz()

    def etkinles(self) -> None:
        """Sekme görünür olduğunda, girdi değiştiyse sinyalleri tazeler."""
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi:
            self.yenile()
            return
        if not (ayni_sinyal(x, self._x) and ayni_sinyal(h, self._h)):
            self.yenile()

    def durdur(self) -> None:
        """Zamanlayıcıyı ve tablo penceresini kapatır."""
        self._duraklat()
        if self._tablo_penceresi is not None:
            try:
                self._tablo_penceresi.destroy()
            except tk.TclError:  # pragma: no cover
                pass
            self._tablo_penceresi = None

    def destroy(self) -> None:  # noqa: D401 - Tk yaşam döngüsü
        self.durdur()
        super().destroy()
