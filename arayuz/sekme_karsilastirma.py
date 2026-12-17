"""Sekme 5: yöntem karşılaştırması ve performans taraması.

İki bölüm vardır:

* **Matris:** Aynı sinyal çifti üzerinde 5 yöntemin ikili maksimum farkları.
* **Tarama:** Uzunluk değişirken her yöntemin medyan süresi (log-log).

Tarama arka planda çalışır; bloklar arasında iptal edilebilir. İşlem sayısı
güvenlik sınırını aşan döngülü yöntemler atlanır ve bu durum raporlanır.
"""

from __future__ import annotations

import math
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import cast

import numpy as np

from konvolusyon.cekirdek import YONTEMLER, konvolusyon
from konvolusyon.hatalar import KonvolusyonHatasi
from konvolusyon.performans import olc, ortam_bilgisi
from konvolusyon.sinyal import Sinyal

from .grafik_panelleri import GrafikPaneli, eksen_bicimlendir
from .metinler import METINLER as M
from .ortak import SinyalSaglayici, ayni_sinyal, hata_goster, hizala_cift

YONTEM_ADLARI: dict[str, str] = {
    "dogrudan": "Doğrudan",
    "vektor": "Vektör",
    "toeplitz": "Toeplitz",
    "dairesel": "Dairesel",
    "fft": "FFT",
}

MAKS_MATRIS_ORNEK = 512
"""Matris karşılaştırmasında sinyal başına en fazla örnek."""

MAKS_TARAMA_NOKTASI = 40
"""Tek taramada ölçülecek en fazla uzunluk sayısı."""

_ISLEM_SINIRLARI: dict[str, int | None] = {
    "dogrudan": 1_000_000,
    "vektor": 8_000_000,
    "toeplitz": 4_000_000,
    "dairesel": 4_000_000,
    "fft": None,
}


def _islem_sayisi(yontem: str, uzunluk: int) -> int:
    """Yöntemin kaba işlem sayısı tahmini (tek ölçüm için)."""
    if yontem in ("dogrudan", "vektor", "toeplitz"):
        return uzunluk * uzunluk
    if yontem == "dairesel":
        L = 2 * uzunluk - 1
        return L * L
    L = 2 * uzunluk - 1
    return 3 * L * max(1, int(math.ceil(math.log2(max(2, L)))))


def _sinir(yontem: str) -> int | None:
    return _ISLEM_SINIRLARI.get(yontem)


class KarsilastirmaSekmesi(ttk.Frame):
    """Yöntem karşılaştırma ve performans sekmesi."""

    def __init__(
        self,
        master: tk.Misc,
        sinyal_saglayici: SinyalSaglayici,
        tema: str = "acik",
    ) -> None:
        super().__init__(master, padding=6)
        self._saglayici = sinyal_saglayici
        self._tema = tema
        self.matris: dict[str, dict[str, float]] | None = None
        self._matris_girdisi: tuple[Sinyal, Sinyal] | None = None
        self._satirlar: list[dict[str, object]] = []
        self._kuyruk: queue.Queue[tuple[str, object]] | None = None
        self._iptal: threading.Event | None = None
        self._calisiyor = False
        self._tamamlanan = 0
        self._atlanan = 0
        self._toplam = 0
        self._tekrar = 1
        self._yok_edildi = False
        self._insa_et()

    # ------------------------------------------------------------------
    # Arayüz
    # ------------------------------------------------------------------
    def _insa_et(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        matris_cerceve = ttk.LabelFrame(self, text=M["kars_matris"], padding=4)
        matris_cerceve.grid(row=0, column=0, sticky="ew")
        matris_cerceve.columnconfigure(0, weight=1)
        ttk.Button(
            matris_cerceve,
            text=M["kars_matris_hesapla"],
            style="Vurgu.TButton",
            command=self.matris_hesapla,
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            matris_cerceve, text=M["kars_matris_bilgi"], style="Soluk.TLabel"
        ).grid(row=0, column=1, sticky="w", padx=(8, 0))

        kolonlar = ("yontem", *YONTEMLER)
        self.tablo = ttk.Treeview(
            matris_cerceve, columns=kolonlar, show="headings", height=6
        )
        self.tablo.heading("yontem", text=M["kars_sutun_yontem"])
        self.tablo.column("yontem", width=110, anchor="w", stretch=False)
        for yontem in YONTEMLER:
            self.tablo.heading(yontem, text=YONTEM_ADLARI[yontem])
            self.tablo.column(yontem, width=100, anchor="center")
        self.tablo.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))

        tarama = ttk.LabelFrame(self, text=M["kars_tarama"], padding=4)
        tarama.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        alanlar = (
            ("baslangic", M["kars_baslangic"], "16"),
            ("bitis", M["kars_bitis"], "4096"),
            ("adim", M["kars_adim"], "512"),
            ("tekrar", M["kars_tekrar"], "5"),
        )
        self._tarama_degiskenleri: dict[str, tk.StringVar] = {}
        for sutun, (anahtar, etiket, varsayilan) in enumerate(alanlar):
            ttk.Label(tarama, text=etiket + ":").grid(
                row=0, column=sutun * 2, sticky="e", padx=(4, 2)
            )
            degisken = tk.StringVar(value=varsayilan)
            self._tarama_degiskenleri[anahtar] = degisken
            ttk.Entry(tarama, textvariable=degisken, width=8).grid(
                row=0, column=sutun * 2 + 1, sticky="w", padx=(0, 8)
            )
        self._baslat_dugme = ttk.Button(
            tarama, text=M["kars_baslat"], command=self.olcum_baslat
        )
        self._baslat_dugme.grid(row=0, column=8, padx=(6, 2))
        self._iptal_dugme = ttk.Button(
            tarama, text=M["kars_iptal"], command=self.iptal_et, state="disabled"
        )
        self._iptal_dugme.grid(row=0, column=9, padx=2)
        self.ilerleme = ttk.Progressbar(
            tarama, mode="determinate", maximum=100.0, length=180
        )
        self.ilerleme.grid(row=0, column=10, padx=(6, 0))
        ttk.Label(
            tarama, text=M["kars_tarama_uyari"], style="Soluk.TLabel"
        ).grid(row=1, column=0, columnspan=11, sticky="w", pady=(3, 0))

        orta = ttk.Frame(self)
        orta.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        orta.columnconfigure(0, weight=1)
        self._ortam = tk.StringVar(value=self._ortam_metni())
        ttk.Label(
            orta,
            textvariable=self._ortam,
            style="Soluk.TLabel",
            wraplength=1000,
        ).grid(row=0, column=0, sticky="w")
        ttk.Button(orta, text=M["kars_kopyala"], command=self.ortam_kopyala).grid(
            row=0, column=1, padx=(6, 0)
        )

        self._grafik = GrafikPaneli(
            self, satir=1, sutun=1, tema=self._tema, yukseklik=3.2, genislik=6.0
        )
        self._grafik.grid(row=3, column=0, sticky="nsew", pady=(6, 0))
        self._grafik.bosalt(M["kars_grafik_veri_yok"])

        self._durum = tk.StringVar(value=M["kars_hazir"])
        ttk.Label(
            self, textvariable=self._durum, style="Soluk.TLabel", wraplength=1200
        ).grid(row=4, column=0, sticky="ew", pady=(4, 0))

    # ------------------------------------------------------------------
    # Matris
    # ------------------------------------------------------------------
    def matris_hesapla(self) -> dict[str, dict[str, float]]:
        """Aynı sinyal çiftinde 5 yöntemin ikili fark matrisini doldurur."""
        ornek_kullanildi = False
        self._matris_girdisi = None
        try:
            x, h = self._saglayici()
            self._matris_girdisi = (x, h)
        except KonvolusyonHatasi:
            x = Sinyal(np.array([1.0, 2.0, 3.0]), 0, "x")
            h = Sinyal(np.array([1.0, 1.0, 1.0]), 0, "h")
            ornek_kullanildi = True
        kirpildi = False
        if x.uzunluk > MAKS_MATRIS_ORNEK:
            x = Sinyal(x.degerler[:MAKS_MATRIS_ORNEK], x.baslangic, x.ad)
            kirpildi = True
        if h.uzunluk > MAKS_MATRIS_ORNEK:
            h = Sinyal(h.degerler[:MAKS_MATRIS_ORNEK], h.baslangic, h.ad)
            kirpildi = True

        sonuclar: dict[str, Sinyal] = {}
        try:
            for yontem in YONTEMLER:
                sonuclar[yontem] = konvolusyon(x, h, yontem)
        except KonvolusyonHatasi as exc:
            hata_goster(self, exc)
            return {}

        matris: dict[str, dict[str, float]] = {}
        for sol in YONTEMLER:
            matris[sol] = {}
            for sag in YONTEMLER:
                if sol == sag:
                    matris[sol][sag] = 0.0
                    continue
                _, a_deger, b_deger = hizala_cift(sonuclar[sol], sonuclar[sag])
                matris[sol][sag] = float(np.max(np.abs(a_deger - b_deger)))
        self.matris = matris

        self.tablo.delete(*self.tablo.get_children())
        for sol in YONTEMLER:
            degerler = [YONTEM_ADLARI[sol]]
            for sag in YONTEMLER:
                deger = matris[sol][sag]
                degerler.append("0" if sol == sag else f"{deger:.3g}")
            self.tablo.insert("", "end", values=degerler)
        if ornek_kullanildi:
            self._durum.set(M["kars_sinyal_yok"])
        elif kirpildi:
            self._durum.set(M["kars_matris_kirp"].format(maks=MAKS_MATRIS_ORNEK))
        else:
            self._durum.set(M["kars_matris_hazir"])
        return matris

    # ------------------------------------------------------------------
    # Tarama
    # ------------------------------------------------------------------
    def _uzunluklari_oku(self) -> list[int] | None:
        try:
            bas = int(self._tarama_degiskenleri["baslangic"].get().strip())
            son = int(self._tarama_degiskenleri["bitis"].get().strip())
            adim = int(self._tarama_degiskenleri["adim"].get().strip())
            tekrar = int(self._tarama_degiskenleri["tekrar"].get().strip())
        except ValueError:
            messagebox.showerror(M["hata"], M["kars_gecersiz"], parent=self)
            return None
        if bas < 2 or son < bas or adim < 1 or tekrar < 1:
            messagebox.showerror(M["hata"], M["kars_gecersiz"], parent=self)
            return None
        adet = (son - bas) // adim + 1
        if adet > MAKS_TARAMA_NOKTASI:
            messagebox.showerror(
                M["hata"],
                M["kars_cok_nokta"].format(maks=MAKS_TARAMA_NOKTASI),
                parent=self,
            )
            return None
        self._tekrar = tekrar
        return list(range(bas, son + 1, adim))

    def olcum_baslat(self) -> None:
        """Uzunluk taramasını arka planda başlatır."""
        if self._calisiyor:
            return
        uzunluklar = self._uzunluklari_oku()
        if uzunluklar is None:
            return
        self._satirlar = []
        self._grafik.bosalt(M["kars_grafik_veri_yok"])
        self._tamamlanan = 0
        self._atlanan = 0
        self._toplam = len(uzunluklar) * len(YONTEMLER)
        self._kuyruk = queue.Queue()
        self._iptal = threading.Event()
        self._calisiyor = True
        self._baslat_dugme.configure(state="disabled")
        self._iptal_dugme.configure(state="normal")
        self.ilerleme.configure(value=0)
        self._durum.set(M["kars_olcuyor"].format(oran=0.0))
        threading.Thread(
            target=self._tarama_worker, args=(uzunluklar, self._tekrar), daemon=True
        ).start()
        self.after(80, self._kuyruk_kontrol)

    def _tarama_worker(self, uzunluklar: list[int], tekrar: int) -> None:
        assert self._kuyruk is not None and self._iptal is not None
        try:
            for uzunluk in uzunluklar:
                for yontem in YONTEMLER:
                    if self._iptal.is_set():
                        self._kuyruk.put(("bitti", True))
                        return
                    sinir = _sinir(yontem)
                    if sinir is not None and _islem_sayisi(yontem, uzunluk) > sinir:
                        self._kuyruk.put(("atlandi", (uzunluk, yontem)))
                        continue
                    sonuc = olc(yontem, uzunluk, uzunluk, tekrar=tekrar)
                    self._kuyruk.put(("satir", sonuc))
            self._kuyruk.put(("bitti", False))
        except Exception as exc:  # noqa: BLE001 - arayüze raporlanacak
            self._kuyruk.put(("hata", exc))

    def _kuyruk_kontrol(self) -> None:
        if self._yok_edildi or self._kuyruk is None:
            return
        while True:
            try:
                tur, veri = self._kuyruk.get_nowait()
            except queue.Empty:
                break
            if tur == "satir":
                self._satirlar.append(veri)  # type: ignore[arg-type]
                self._tamamlanan += 1
            elif tur == "atlandi":
                self._tamamlanan += 1
                self._atlanan += 1
            elif tur == "bitti":
                self._bitir(bool(veri))
                return
            elif tur == "hata":
                self._bitir(False)
                hata_goster(self, cast(BaseException, veri))
                return
        oran = 100.0 * self._tamamlanan / max(1, self._toplam)
        self.ilerleme.configure(value=oran)
        self._durum.set(M["kars_olcuyor"].format(oran=oran))
        self.after(80, self._kuyruk_kontrol)

    def _bitir(self, iptal: bool) -> None:
        self._calisiyor = False
        self._baslat_dugme.configure(state="normal")
        self._iptal_dugme.configure(state="disabled")
        if not iptal:
            self.ilerleme.configure(value=100)
        self._grafik_ciz()
        if iptal:
            self._durum.set(M["kars_iptal_edildi"])
        else:
            self._durum.set(
                M["kars_bitti"].format(n=len(self._satirlar), atlanan=self._atlanan)
            )

    def iptal_et(self) -> None:
        """Çalışan taramayı iptal eder."""
        if self._iptal is not None and self._calisiyor:
            self._iptal.set()
            self._durum.set(M["kars_iptal_edildi"])

    def olcum_senkron(self, uzunluklar: list[int], tekrar: int = 1) -> list[dict[str, object]]:
        """Testler ve hızlı denemeler için taramayı ana iş parçacığında yapar."""
        self._satirlar = []
        for uzunluk in uzunluklar:
            for yontem in YONTEMLER:
                sinir = _sinir(yontem)
                if sinir is not None and _islem_sayisi(yontem, uzunluk) > sinir:
                    continue
                self._satirlar.append(olc(yontem, uzunluk, uzunluk, tekrar=tekrar))
        self._grafik_ciz()
        return list(self._satirlar)

    # ------------------------------------------------------------------
    # Grafik / ortam
    # ------------------------------------------------------------------
    def _grafik_ciz(self) -> None:
        if not self._satirlar:
            self._grafik.bosalt(M["kars_grafik_veri_yok"])
            return
        renk = self._grafik.renk()
        eksen = self._grafik.eksenler[0]
        eksen.clear()
        eksen_bicimlendir(
            eksen,
            renk,
            baslik=M["kars_grafik"],
            xlabel="Uzunluk (N = M = L)",
            ylabel="Medyan süre (ms)",
        )

        noktalar: dict[str, list[tuple[int, float]]] = {}
        for yontem in YONTEMLER:
            noktalar[yontem] = sorted(
                (int(cast(int, s["n"])), float(cast(float, s["medyan_ms"])))
                for s in self._satirlar
                if s["yontem"] == yontem
            )
        for yontem in YONTEMLER:
            seri = noktalar[yontem]
            if not seri:
                continue
            eksen.plot(
                [n for n, _ in seri],
                [s for _, s in seri],
                marker="o",
                markersize=3.5,
                linewidth=1.2,
                label=YONTEM_ADLARI[yontem],
            )

        tum_uzunluklar = sorted({n for seri in noktalar.values() for n, _ in seri})
        if tum_uzunluklar:
            izgara = np.asarray(tum_uzunluklar, dtype=float)
            for referans, etiket in (("vektor", "O(L²)"), ("fft", "O(L log L)")):
                seri = noktalar.get(referans, [])
                if not seri:
                    continue
                L0, y0 = seri[0]
                if referans == "fft":
                    egri = y0 * (izgara * np.log2(np.maximum(izgara, 2))) / (
                        L0 * math.log2(max(L0, 2))
                    )
                else:
                    egri = y0 * (izgara / L0) ** 2
                eksen.plot(
                    izgara,
                    egri,
                    linestyle="--",
                    linewidth=1.0,
                    alpha=0.55,
                    label=etiket,
                )
        # Eksenler ancak veri çizildikten sonra logaritmik yapılır; boş bir
        # eksende varsayılan (0, 1) aralığı log ölçeğinde uyarı üretir.
        eksen.set_xscale("log")
        # Çok küçük sinyallerde süre 0'a yuvarlanabilir; log eksen yalnızca
        # en az bir pozitif ölçüm varsa kullanılır.
        pozitif_var = any(
            float(cast(float, satir["medyan_ms"])) > 0.0 for satir in self._satirlar
        )
        eksen.set_yscale("log" if pozitif_var else "linear")
        eksen.legend(
            loc="upper left", fontsize=7, frameon=False, labelcolor=renk["on"]
        )
        self._grafik.ciz()

    def _ortam_metni(self) -> str:
        bilgi = ortam_bilgisi()
        return " | ".join(f"{anahtar}: {deger}" for anahtar, deger in bilgi.items())

    def ortam_kopyala(self) -> None:
        """Ölçüm ortamı bilgisini panoya kopyalar."""
        self.clipboard_clear()
        self.clipboard_append(self._ortam.get())
        self._durum.set(M["kars_ortam_kopyalandi"])

    # ------------------------------------------------------------------
    # Tema / yaşam döngüsü
    # ------------------------------------------------------------------
    def tema_ayarla(self, tema: str) -> None:
        """Paneli yeni temayla yeniden çizer."""
        self._tema = tema
        self._grafik.tema_ayarla(tema)
        if self._satirlar:
            self._grafik_ciz()
        else:
            self._grafik.bosalt(M["kars_grafik_veri_yok"])

    def etkinles(self) -> None:
        """Matris hesaplanmışsa ve sinyaller değiştiyse matrisi tazeler."""
        if self.matris is None or self._calisiyor:
            return
        try:
            x, h = self._saglayici()
        except KonvolusyonHatasi:
            return
        if self._matris_girdisi is None or not (
            ayni_sinyal(x, self._matris_girdisi[0])
            and ayni_sinyal(h, self._matris_girdisi[1])
        ):
            self.matris_hesapla()

    def durdur(self) -> None:
        """Çalışan taramayı durdurur ve pencere kapanışını hazırlar."""
        self._yok_edildi = True
        if self._iptal is not None:
            self._iptal.set()

    def destroy(self) -> None:  # noqa: D401 - Tk yaşam döngüsü
        self.durdur()
        super().destroy()
