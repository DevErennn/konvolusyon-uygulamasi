"""Word raporunu (``rapor.docx``) üretir.

Kullanım::

    python -m rapor_uretici.rapor_olustur
    python -m rapor_uretici.rapor_olustur --mevcut   # şekilleri yeniden üretme

Rapordaki tüm sayılar, tablolar ve şekiller gerçek hesaplamalardan gelir.
Belge; kapak, beyan, özet/abstract, içindekiler, şekil ve tablo listeleri,
12 bölüm, kaynakça ve dört ek içerir.
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
import time
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from konvolusyon import (
    Sinyal,
    analitik_yakinlasma,
    bindirme_saklama,
    bindirme_toplama,
    konvolusyon,
    lti_analizi,
    ortam_bilgisi,
)
from konvolusyon.sinyaller import dikdortgen, sinus

from . import ekran_goruntusu, grafik_uret, icerik

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "rapor.docx"
SEKIL_DIZINI = KOK / "ornek_ciktilar" / "rapor"

YAZI_TIPI = "Times New Roman"
KOD_TIPI = "Consolas"
MATEMATIK_TIPI = "Cambria Math"


# ----------------------------------------------------------------------
# Düşük seviyeli Word yardımcıları
# ----------------------------------------------------------------------
def _kenar_bosluklari(bolum: Any) -> None:
    bolum.top_margin = Cm(2.5)
    bolum.bottom_margin = Cm(2.5)
    bolum.left_margin = Cm(2.5)
    bolum.right_margin = Cm(2.5)


def _sayfa_numarasi(bolum: Any, bicim: str, baslangic: int | None = None) -> None:
    """Bölüme sayfa numarası alanı ve numaralandırma biçimi ekler."""
    sect_pr = bolum._sectPr
    pg = sect_pr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sect_pr.append(pg)
    pg.set(qn("w:fmt"), bicim)
    if baslangic is not None:
        pg.set(qn("w:start"), str(baslangic))

    bolum.footer.is_linked_to_previous = False
    paragraf = bolum.footer.paragraphs[0]
    paragraf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    calistir = paragraf.add_run()
    bas = OxmlElement("w:fldChar")
    bas.set(qn("w:fldCharType"), "begin")
    talimat = OxmlElement("w:instrText")
    talimat.set(qn("xml:space"), "preserve")
    talimat.text = " PAGE "
    ayir = OxmlElement("w:fldChar")
    ayir.set(qn("w:fldCharType"), "separate")
    metin = OxmlElement("w:t")
    metin.text = "1"
    son = OxmlElement("w:fldChar")
    son.set(qn("w:fldCharType"), "end")
    calistir._r.append(bas)
    calistir._r.append(talimat)
    calistir._r.append(ayir)
    calistir._r.append(metin)
    calistir._r.append(son)


def _alan_ekle(paragraf: Any, talimat: str, yer_tutucu: str = "Güncellemek için F9'a basın.") -> None:
    """Paragrafa Word alanı (TOC vb.) ekler."""
    calistir = paragraf.add_run()
    bas = OxmlElement("w:fldChar")
    bas.set(qn("w:fldCharType"), "begin")
    talimat_dugumu = OxmlElement("w:instrText")
    talimat_dugumu.set(qn("xml:space"), "preserve")
    talimat_dugumu.text = f" {talimat} "
    ayir = OxmlElement("w:fldChar")
    ayir.set(qn("w:fldCharType"), "separate")
    metin = OxmlElement("w:t")
    metin.text = yer_tutucu
    son = OxmlElement("w:fldChar")
    son.set(qn("w:fldCharType"), "end")
    for dugum in (bas, talimat_dugumu, ayir, metin, son):
        calistir._r.append(dugum)


def _hucce_arka_plani(hucre: Any, dolgu: str) -> None:
    tc_pr = hucre._tc.get_or_add_tcPr()
    golge = OxmlElement("w:shd")
    golge.set(qn("w:val"), "clear")
    golge.set(qn("w:color"), "auto")
    golge.set(qn("w:fill"), dolgu)
    tc_pr.append(golge)


def _hucce_yaz(hucre: Any, metin: str, kalin: bool = False, boyut: float = 9.0) -> None:
    hucre.text = ""
    paragraf = hucre.paragraphs[0]
    paragraf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraf.paragraph_format.space_after = Pt(0)
    paragraf.paragraph_format.line_spacing = 1.0
    calistir = paragraf.add_run(metin)
    calistir.bold = kalin
    calistir.font.name = YAZI_TIPI
    calistir.font.size = Pt(boyut)


# ----------------------------------------------------------------------
# Rapor yazıcısı
# ----------------------------------------------------------------------
class Rapor:
    """Word belgesini bölüm bölüm kurar."""

    def __init__(self) -> None:
        self.doc = Document()
        self.sekiller: list[tuple[str, str]] = []
        self.tablolar: list[tuple[str, str]] = []
        self.sekil_ankraj: Any = None
        self.tablo_ankraj: Any = None
        self._stiller()
        self._ilk_bolum()

    # -- stiller ------------------------------------------------------
    def _stiller(self) -> None:
        doc = self.doc
        normal = doc.styles["Normal"]
        normal.font.name = YAZI_TIPI
        normal.font.size = Pt(12)
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), YAZI_TIPI)
        pf = normal.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        for ad, boyut, once, sonra in (
            ("Heading 1", 16, 18, 8),
            ("Heading 2", 14, 14, 6),
            ("Heading 3", 12, 10, 4),
        ):
            stil = doc.styles[ad]
            stil.font.name = YAZI_TIPI
            stil.font.size = Pt(boyut)
            stil.font.bold = True
            stil.font.color.rgb = RGBColor(0, 0, 0)
            stil.element.rPr.rFonts.set(qn("w:eastAsia"), YAZI_TIPI)
            stil.paragraph_format.space_before = Pt(once)
            stil.paragraph_format.space_after = Pt(sonra)
            stil.paragraph_format.keep_with_next = True

        for ad, boyut, kalin, ortalama in (
            ("Sekil Altyazi", 10, False, True),
            ("Tablo Altyazi", 10, False, False),
        ):
            stil = doc.styles.add_style(ad, 1)
            stil.base_style = doc.styles["Normal"]
            stil.font.name = YAZI_TIPI
            stil.font.size = Pt(boyut)
            stil.font.italic = not kalin
            stil.element.rPr.rFonts.set(qn("w:eastAsia"), YAZI_TIPI)
            stil.paragraph_format.line_spacing = 1.0
            stil.paragraph_format.space_before = Pt(2)
            stil.paragraph_format.space_after = Pt(8)
            stil.paragraph_format.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if ortalama else WD_ALIGN_PARAGRAPH.LEFT
            )

        on = doc.styles.add_style("OnBaslik", 1)
        on.base_style = doc.styles["Normal"]
        on.font.name = YAZI_TIPI
        on.font.size = Pt(16)
        on.font.bold = True
        on.font.color.rgb = RGBColor(0, 0, 0)
        on.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        on.paragraph_format.space_before = Pt(6)
        on.paragraph_format.space_after = Pt(12)
        on.paragraph_format.keep_with_next = True

        liste = doc.styles.add_style("Liste", 1)
        liste.base_style = doc.styles["Normal"]
        liste.font.name = YAZI_TIPI
        liste.font.size = Pt(11)
        liste.paragraph_format.line_spacing = 1.15
        liste.paragraph_format.space_after = Pt(2)
        liste.paragraph_format.left_indent = Cm(0.8)
        liste.paragraph_format.first_line_indent = Cm(-0.8)

        kod = doc.styles.add_style("Kod", 1)
        kod.base_style = doc.styles["Normal"]
        kod.font.name = KOD_TIPI
        kod.font.size = Pt(7.5)
        kod.paragraph_format.line_spacing = 1.0
        kod.paragraph_format.space_after = Pt(0)
        kod.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

        denklem = doc.styles.add_style("Denklem", 1)
        denklem.base_style = doc.styles["Normal"]
        denklem.font.name = MATEMATIK_TIPI
        denklem.font.size = Pt(12)
        denklem.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        denklem.paragraph_format.space_before = Pt(4)
        denklem.paragraph_format.space_after = Pt(8)

        ayar = doc.settings.element
        guncelle = OxmlElement("w:updateFields")
        guncelle.set(qn("w:val"), "true")
        ayar.append(guncelle)

        doc.core_properties.title = "Konvolüsyon Laboratuvarı"
        doc.core_properties.subject = "Ayrık zamanlı konvolüsyon ve LTI sistem analizi"
        doc.core_properties.author = "[Ad Soyad]"
        doc.core_properties.keywords = "konvolüsyon, LTI, ayrık zaman, FFT, Toeplitz"
        doc.core_properties.comments = "Sinyaller ve Sistemler dönem projesi raporu"

    def _ilk_bolum(self) -> None:
        bolum = self.doc.sections[0]
        _kenar_bosluklari(bolum)
        bolum.different_first_page_header_footer = True

    # -- temel yazım ---------------------------------------------------
    def on_baslik(self, metin: str) -> None:
        self.doc.add_paragraph(metin, style="OnBaslik")

    def baslik(self, metin: str, seviye: int = 1) -> None:
        self.doc.add_heading(metin, level=seviye)

    def paragraf(self, metin: str) -> None:
        paragraf = self.doc.add_paragraph()
        parcalar = metin.replace("``", "`").split("`")
        for i, parca in enumerate(parcalar):
            if not parca:
                continue
            calistir = paragraf.add_run(parca)
            if i % 2 == 1:
                calistir.font.name = KOD_TIPI
                calistir.font.size = Pt(10.5)

    def metin(self, blok: str) -> None:
        for parca in blok.strip().split("\n\n"):
            parca = parca.strip()
            if not parca:
                continue
            satirlar = [satir.strip() for satir in parca.splitlines() if satir.strip()]
            if len(satirlar) > 1:
                # Tek satır sonlarıyla ayrılmış hesap/denklem blokları tek
                # paragrafta, sol hizalı ve satır sonuyla yazılır; böylece
                # iki yana yaslama satırları germez ve blok sayfa bölünebilir.
                temiz = [
                    satir[2:-2].strip()
                    if satir.startswith("``") and satir.endswith("``")
                    else satir
                    for satir in satirlar
                ]
                yeni = self.doc.add_paragraph(style="Denklem")
                yeni.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                yeni.paragraph_format.line_spacing = 1.15
                yeni.paragraph_format.space_before = Pt(2)
                yeni.paragraph_format.space_after = Pt(8)
                calistir = yeni.add_run()
                for i, satir in enumerate(temiz):
                    calistir.add_text(satir)
                    if i != len(temiz) - 1:
                        calistir.add_break(WD_BREAK.LINE)
                continue
            if parca.startswith("- "):
                self.madde(parca[2:].strip())
            else:
                self.paragraf(parca)

    def madde(self, metin: str) -> None:
        paragraf = self.doc.add_paragraph(style="List Bullet")
        parcalar = metin.replace("``", "`").split("`")
        for i, parca in enumerate(parcalar):
            if not parca:
                continue
            calistir = paragraf.add_run(parca)
            if i % 2 == 1:
                calistir.font.name = KOD_TIPI
                calistir.font.size = Pt(10.5)

    def denklem(self, metin: str) -> None:
        paragraf = self.doc.add_paragraph(metin, style="Denklem")
        paragraf.paragraph_format.keep_with_next = True

    def sayfa_sonu(self) -> None:
        self.doc.add_page_break()

    def sekil(self, yol: Path | str, numara: str, altyazi: str, genislik: float = 15.6) -> None:
        yol = Path(yol)
        if not yol.exists():
            raise FileNotFoundError(f"Şekil bulunamadı: {yol}")
        paragraf = self.doc.add_paragraph()
        paragraf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraf.paragraph_format.space_before = Pt(6)
        paragraf.paragraph_format.space_after = Pt(2)
        paragraf.add_run().add_picture(str(yol), width=Cm(genislik))
        self.doc.add_paragraph(f"Şekil {numara}: {altyazi}", style="Sekil Altyazi")
        self.sekiller.append((numara, altyazi))

    def tablo(
        self,
        numara: str,
        altyazi: str,
        basliklar: Sequence[str],
        satirlar: Iterable[Sequence[object]],
        genislikler: Sequence[float] | None = None,
        boyut: float = 9.0,
        not_: str | None = None,
    ) -> None:
        altyazi_paragraf = self.doc.add_paragraph(style="Tablo Altyazi")
        kalin = altyazi_paragraf.add_run(f"Tablo {numara}: ")
        kalin.bold = True
        altyazi_paragraf.add_run(altyazi)
        altyazi_paragraf.paragraph_format.keep_with_next = True
        self.tablolar.append((numara, altyazi))

        tablo = self.doc.add_table(rows=1, cols=len(basliklar))
        tablo.style = "Table Grid"
        tablo.alignment = WD_TABLE_ALIGNMENT.CENTER
        tablo.autofit = True
        baslik_satiri = tablo.rows[0]
        for i, baslik in enumerate(basliklar):
            _hucce_yaz(baslik_satiri.cells[i], str(baslik), kalin=True, boyut=boyut)
            _hucce_arka_plani(baslik_satiri.cells[i], "D9E2F3")
        tr_pr = baslik_satiri._tr.get_or_add_trPr()
        tekrar = OxmlElement("w:tblHeader")
        tekrar.set(qn("w:val"), "true")
        tr_pr.append(tekrar)

        for satir in satirlar:
            hucreler = tablo.add_row().cells
            for i, deger in enumerate(satir):
                metin = f"{deger:.6g}" if isinstance(deger, float) else str(deger)
                _hucce_yaz(hucreler[i], metin, boyut=boyut)

        if genislikler is not None:
            for satir in tablo.rows:
                for i, genislik in enumerate(genislikler):
                    satir.cells[i].width = Cm(genislik)

        if not_:
            not_paragraf = self.doc.add_paragraph()
            not_paragraf.paragraph_format.space_before = Pt(2)
            not_paragraf.paragraph_format.space_after = Pt(10)
            calistir = not_paragraf.add_run(not_)
            calistir.italic = True
            calistir.font.size = Pt(9)
        else:
            self.doc.add_paragraph()

    def kod_dosyasi(self, yol: Path, baslik: str | None = None) -> None:
        if baslik:
            self.baslik(baslik, 2)
        satirlar = yol.read_text(encoding="utf-8", errors="replace").splitlines()
        paragraf = self.doc.add_paragraph(style="Kod")
        calistir = paragraf.add_run()
        calistir._r.set(qn("xml:space"), "preserve")
        for i, satir in enumerate(satirlar, 1):
            calistir.add_text(f"{i:5d}  {satir.replace(chr(9), '    ')}")
            if i != len(satirlar):
                calistir.add_break(WD_BREAK.LINE)

    # -- ön bölüm ------------------------------------------------------
    def kapak(self) -> None:
        doc = self.doc
        for _ in range(2):
            doc.add_paragraph()
        self._kapak_satiri("[ÜNİVERSİTE ADI]", 15, True)
        self._kapak_satiri("[FAKÜLTE / BÖLÜM]", 13, False)
        doc.add_paragraph()
        self._kapak_satiri("SİNYALLER VE SİSTEMLER", 13, True)
        self._kapak_satiri("DÖNEM PROJESİ", 12, False)
        doc.add_paragraph()
        self._kapak_satiri("KONVOLÜSYON LABORATUVARI", 22, True)
        self._kapak_satiri(
            "Ayrık Zamanlı Konvolüsyon ve LTI Sistem Analiz Platformu", 14, False
        )
        for _ in range(2):
            doc.add_paragraph()
        self._kapak_satiri("Hazırlayan", 11, False)
        self._kapak_satiri("[Ad Soyad]", 13, True)
        self._kapak_satiri("Öğrenci No: [Öğrenci No]", 12, False)
        doc.add_paragraph()
        self._kapak_satiri("Danışman", 11, False)
        self._kapak_satiri("[Öğretim Üyesi]", 12, True)
        doc.add_paragraph()
        self._kapak_satiri("[Teslim Tarihi]", 12, False)

    def _kapak_satiri(self, metin: str, boyut: float, kalin: bool) -> None:
        paragraf = self.doc.add_paragraph()
        paragraf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraf.paragraph_format.space_after = Pt(4)
        calistir = paragraf.add_run(metin)
        calistir.font.name = YAZI_TIPI
        calistir.font.size = Pt(boyut)
        calistir.bold = kalin

    def on_bolum(self) -> None:
        self.doc.add_section(WD_SECTION.NEW_PAGE)
        bolum = self.doc.sections[-1]
        _kenar_bosluklari(bolum)
        _sayfa_numarasi(bolum, "lowerRoman", 1)

        self.on_baslik("BEYAN")
        self.metin(icerik.BEYAN)
        self.sayfa_sonu()

        self.on_baslik("YAPAY ZEKA KULLANIM BEYANI")
        self.metin(icerik.YAPAY_ZEKA)
        self.sayfa_sonu()

        self.on_baslik("ÖZET")
        self.metin(icerik.OZET)
        self.sayfa_sonu()

        self.on_baslik("ABSTRACT")
        self.metin(icerik.ABSTRACT)
        self.sayfa_sonu()

        self.on_baslik("İÇİNDEKİLER")
        paragraf = self.doc.add_paragraph()
        _alan_ekle(paragraf, 'TOC \\o "1-3" \\h \\z \\u')
        self.sayfa_sonu()

        self.on_baslik("ŞEKİLLER LİSTESİ")
        self.sekil_ankraj = self.doc.add_paragraph("")
        self.sayfa_sonu()

        self.on_baslik("TABLOLAR LİSTESİ")
        self.tablo_ankraj = self.doc.add_paragraph("")
        self.sayfa_sonu()

        self.on_baslik("SİMGELER VE KISALTMALAR")
        self._simgeler_tablosu()
        self.sayfa_sonu()

    def _simgeler_tablosu(self) -> None:
        satirlar = (
            ("x[n], h[n], y[n]", "Giriş, dürtü yanıtı ve çıkış dizileri", "—"),
            ("δ[n], u[n]", "Birim darbe ve birim basamak", "—"),
            ("N, M", "Sinyal uzunlukları", "örnek"),
            ("L", "DFT/FFT dolgu uzunluğu", "örnek"),
            ("a_x, a_h", "Başlangıç indeksleri", "indeks"),
            ("ω", "Açısal frekans", "rad/örnek"),
            ("H(e^{jω})", "DTFT frekans yanıtı", "—"),
            ("h_eq", "Eşdeğer dürtü yanıtı", "—"),
            ("FIR / IIR", "Sonlu / sonsuz dürtü yanıtlı sistem", "—"),
            ("BIBO", "Sınırlı giriş–sınırlı çıkış kararlılığı", "—"),
            ("DTFT / DFT", "Ayrık zamanlı Fourier dönüşümü / dönüşümü", "—"),
            ("FFT", "Hızlı Fourier dönüşümü", "—"),
            ("OLA / OLS", "Bindirme-toplama / bindirme-saklama", "—"),
            ("WAV", "Dalga biçimi ses dosyası", "—"),
            ("GUI", "Grafik kullanıcı arayüzü", "—"),
        )
        tablo = self.doc.add_table(rows=1, cols=3)
        tablo.style = "Table Grid"
        tablo.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, baslik in enumerate(("Simge / Kısaltma", "Anlamı", "Birim")):
            _hucce_yaz(tablo.rows[0].cells[i], baslik, kalin=True)
            _hucce_arka_plani(tablo.rows[0].cells[i], "D9E2F3")
        for satir in satirlar:
            hucreler = tablo.add_row().cells
            for i, deger in enumerate(satir):
                _hucce_yaz(hucreler[i], deger)
        for satir in tablo.rows:
            satir.cells[0].width = Cm(4.5)
            satir.cells[1].width = Cm(9.0)
            satir.cells[2].width = Cm(2.5)

    # -- listeleri doldur ----------------------------------------------
    def listeleri_doldur(self) -> None:
        if self.sekil_ankraj is not None:
            self.sekil_ankraj.text = ""
            for numara, altyazi in self.sekiller:
                self.sekil_ankraj.insert_paragraph_before(
                    f"Şekil {numara}: {altyazi}", style="Liste"
                )
        if self.tablo_ankraj is not None:
            self.tablo_ankraj.text = ""
            for numara, altyazi in self.tablolar:
                self.tablo_ankraj.insert_paragraph_before(
                    f"Tablo {numara}: {altyazi}", style="Liste"
                )

    def govdeye_gec(self) -> None:
        self.doc.add_section(WD_SECTION.NEW_PAGE)
        bolum = self.doc.sections[-1]
        _kenar_bosluklari(bolum)
        _sayfa_numarasi(bolum, "decimal", 1)

    def kaydet(self, yol: Path) -> Path:
        self.doc.save(str(yol))
        return yol


# ----------------------------------------------------------------------
# Sayısal yardımcılar
# ----------------------------------------------------------------------
def _test_ozeti() -> dict[str, Any]:
    yol = KOK / "test_sonuclari.txt"
    metin = yol.read_text(encoding="utf-8", errors="replace") if yol.exists() else ""
    sonuc: dict[str, Any] = {
        "gecti": 0,
        "atlandi": 0,
        "kapsam": None,
        "dosyalar": {},
        "moduller": [],
    }
    m = re.search(r"(\d+) passed(?:, (\d+) skipped)?", metin)
    if m:
        sonuc["gecti"] = int(m.group(1))
        sonuc["atlandi"] = int(m.group(2) or 0)
    for satir in metin.splitlines():
        m = re.match(r"^(testler[\\/][^:]+\.py)::", satir)
        if m:
            ad = Path(m.group(1)).name
            sonuc["dosyalar"][ad] = sonuc["dosyalar"].get(ad, 0) + 1
        m = re.match(
            r"^konvolusyon[\\/](\w+\.py)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)%",
            satir,
        )
        if m:
            sonuc["moduller"].append(
                {
                    "modul": m.group(1),
                    "ifade": int(m.group(2)),
                    "kacirilan": int(m.group(3)),
                    "dal": int(m.group(4)),
                    "kismi": int(m.group(5)),
                    "yuzde": int(m.group(6)),
                }
            )
        if satir.startswith("TOTAL"):
            m2 = re.search(r"(\d+)%$", satir.strip())
            if m2:
                sonuc["kapsam"] = int(m2.group(1))
    return sonuc


def _sure_olc(yontem: str, x: Sinyal, h: Sinyal, tekrar: int = 9) -> tuple[float, Sinyal]:
    sureler = []
    y = None
    for _ in range(tekrar):
        basla = time.perf_counter()
        y = konvolusyon(x, h, yontem)
        sureler.append((time.perf_counter() - basla) * 1000.0)
    assert y is not None
    return statistics.median(sureler), y


def _maks_fark(a: Sinyal, b: Sinyal) -> float:
    if a.baslangic != b.baslangic or a.uzunluk != b.uzunluk:
        return float("nan")
    return float(np.max(np.abs(a.degerler - b.degerler)))


def _basamak_yaniti_karsilastir(h: Sinyal) -> tuple[Sinyal, np.ndarray]:
    """Basamak yanıtını ``h * u`` ve kümülatif toplamla hesaplar.

    İlk ``N`` adım yanıtı için ``N`` uzunluklu birim basamak yeterlidir;
    bu, ``s[n] = Σ_{k=0}^{n} h[k]`` eşitliğini sayısal olarak doğrular.
    """
    u = Sinyal(np.ones(h.uzunluk), 0, "u")
    return konvolusyon(h, u, "vektor"), np.cumsum(h.degerler)


def _surekli_tablo() -> list[tuple[float, float]]:
    def ucgen(t: np.ndarray) -> np.ndarray:
        # rect[0,1] * rect[0,1] = ramp(t) - 2 ramp(t-1) + ramp(t-2)
        return np.asarray(
            np.maximum(t, 0.0)
            - 2.0 * np.maximum(t - 1.0, 0.0)
            + np.maximum(t - 2.0, 0.0),
            dtype=float,
        )

    sonuclar = []
    for dt in (0.5, 0.25, 0.1, 0.05, 0.02, 0.01):
        x = lambda t: ((t >= 0) & (t <= 1)).astype(float)  # noqa: E731
        h = lambda t: ((t >= 0) & (t <= 1)).astype(float)  # noqa: E731
        sonuc = analitik_yakinlasma(x, h, 0.0, 3.0, dt, ucgen)
        sonuclar.append((dt, sonuc["maksimum_hata"]))
    return sonuclar


def _blok_tablosu() -> list[tuple[object, ...]]:
    rng = np.random.default_rng(3)
    x = Sinyal(rng.normal(size=200), 0, "x")
    h = Sinyal(rng.normal(size=9), 0, "h")
    dogrudan = konvolusyon(x, h, "vektor")
    satirlar: list[tuple[object, ...]] = []
    for blok in (8, 16, 32, 64):
        for ad, fonksiyon in (("OLA", bindirme_toplama), ("OLS", bindirme_saklama)):
            sonuc = fonksiyon(x, h, blok)
            satirlar.append(
                (
                    ad,
                    sonuc.blok_boyutu,
                    sonuc.blok_sayisi,
                    sonuc.islem_sayisi,
                    _maks_fark(sonuc.sinyal, dogrudan),
                )
            )
    return satirlar


def _cekirdek_mi(yol: Path) -> bool:
    metin = yol.read_text(encoding="utf-8", errors="replace")
    return "np.convolve" in metin or "scipy.signal" in metin


# ----------------------------------------------------------------------
# Bölümler
# ----------------------------------------------------------------------
def _giris(rapor: Rapor) -> None:
    parcalar = icerik.GIRIS.strip().split("\n\n")
    rapor.baslik("1 GİRİŞ", 1)
    rapor.baslik("1.1 Problem", 2)
    rapor.metin("\n\n".join(parcalar[0:2]))
    rapor.baslik("1.2 Motivasyon", 2)
    rapor.metin(parcalar[2])
    rapor.baslik("1.3 Amaç ve kapsam", 2)
    rapor.metin(parcalar[3])
    rapor.baslik("1.4 Katkılar", 2)
    rapor.metin(parcalar[4])
    rapor.baslik("1.5 Raporun organizasyonu", 2)
    rapor.metin(parcalar[5])


def _kuram(rapor: Rapor) -> None:
    rapor.baslik("2 KURAMSAL ALTYAPI", 1)
    p1 = icerik.KURAM_1.strip().split("\n\n")
    p2 = icerik.KURAM_2.strip().split("\n\n")
    p3 = icerik.KURAM_3.strip().split("\n\n")
    p4 = icerik.KURAM_4.strip().split("\n\n")

    rapor.baslik("2.1 Ayrık zamanlı sinyaller ve temel diziler", 2)
    rapor.metin("\n\n".join(p1[0:2]))
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_temel_sinyaller.png",
        "2.1",
        "Temel ayrık zamanlı diziler: birim darbe, birim basamak, rampa, üstel, sinüs ve testere dişi.",
        genislik=14.5,
    )
    rapor.baslik("2.2 Sinyal dönüşümleri, enerji ve güç", 2)
    rapor.metin("\n\n".join(p1[2:4]))

    rapor.baslik("2.3 Sistemler ve sınıflandırma", 2)
    rapor.metin(p2[0])
    rapor.baslik("2.4 Nedensellik, bellek ve kararlılık", 2)
    rapor.metin(p2[1])
    rapor.baslik("2.5 FIR, IIR ve sonlu kesme", 2)
    rapor.metin(p2[2])

    rapor.baslik("2.6 LTI sistemler ve konvolüsyonun türetilmesi", 2)
    rapor.metin(p3[0])
    rapor.denklem("y[n] = Σ_{k=-∞}^{∞} x[k] h[n-k] = x[n] * h[n]")
    rapor.baslik("2.7 Cebirsel özellikler ve kanıt özetleri", 2)
    rapor.metin("\n\n".join(p3[1:3]))
    rapor.baslik("2.8 Nedensellik ve BIBO kararlılığı için gerek ve yeter koşullar", 2)
    rapor.metin(p3[3])

    rapor.baslik("2.9 Konvolüsyonun alternatif yorumları", 2)
    rapor.metin(p4[0])
    rapor.baslik("2.10 DTFT, DFT ve dairesel konvolüsyon", 2)
    rapor.metin("\n\n".join(p4[1:3]))
    rapor.denklem("Y(e^{jω}) = X(e^{jω}) H(e^{jω})")
    rapor.baslik("2.11 Fark denklemleri ve dürtü yanıtı", 2)
    rapor.metin(p4[3])
    rapor.baslik("2.12 Sürekli zaman konvolüsyonu ve ayrık yaklaşım", 2)
    rapor.metin(p4[4])
    rapor.denklem("y(t) = ∫ x(τ) h(t-τ) dτ  ≈  Δ · Σ_i x[i] h[k-i]")


def _algoritma(rapor: Rapor) -> None:
    rapor.baslik("3 ALGORİTMA TASARIMI", 1)
    p = icerik.ALGORITMA.strip().split("\n\n")
    rapor.metin(p[0])

    rapor.baslik("3.1 Doğrudan toplam", 2)
    rapor.metin(p[1])
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_akis_dogrudan.png",
        "3.1",
        "Doğrudan toplam algoritmasının akış diyagramı.",
        genislik=11.0,
    )
    rapor.baslik("3.2 Vektörleştirilmiş toplam", 2)
    rapor.metin(p[2])
    rapor.baslik("3.3 Toeplitz matrisi", 2)
    rapor.metin(p[3])
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_akis_toeplitz.png",
        "3.2",
        "Toeplitz matris yönteminin akış diyagramı.",
        genislik=11.0,
    )
    rapor.baslik("3.4 Dairesel konvolüsyon", 2)
    rapor.metin(p[4])
    rapor.baslik("3.5 FFT tabanlı konvolüsyon", 2)
    rapor.metin(p[5])
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_akis_fft.png",
        "3.3",
        "FFT tabanlı konvolüsyonun akış diyagramı.",
        genislik=11.0,
    )
    rapor.baslik("3.6 Zaman ekseni ve destek hesabı", 2)
    rapor.metin(p[6])
    rapor.baslik("3.7 Sayısal kararlılık ve yuvarlama", 2)
    rapor.metin(p[7])
    rapor.baslik("3.8 Yöntem seçim rehberi", 2)
    rapor.metin(p[8])
    rapor.tablo(
        "3.1",
        "Beş konvolüsyon yönteminin karmaşıklık ve bellek karşılaştırması.",
        ("Yöntem", "Zaman karmaşıklığı", "Bellek", "Kullanım"),
        (
            ("Doğrudan", "O(N·M)", "O(N+M)", "Eğitim, referans"),
            ("Vektörleştirilmiş", "O(N·M)", "O(N+M)", "Küçük/orta sinyaller"),
            ("Toeplitz", "O(N·(N+M)) kurulum + çarpım", "O(N·(N+M))", "Doğrusal cebir gösterimi"),
            ("Dairesel", "O(L²)", "O(L)", "DFT/aliasing gösterimi"),
            ("FFT", "O(L log L)", "O(L)", "Büyük sinyaller"),
        ),
        genislikler=(3.2, 4.2, 3.2, 5.0),
        boyut=9,
    )


def _yazilim(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("4 YAZILIM TASARIMI", 1)
    p = icerik.YAZILIM.strip().split("\n\n")
    basliklar = (
        "4.1 Katmanlı mimari",
        "4.2 Sinyal veri modeli",
        "4.3 Hesaplama modülleri",
        "4.4 Arayüz tasarımı",
        "4.5 Arka plan işleri ve iptal",
        "4.6 Güvenli ifade değerlendirici",
        "4.7 Hata yönetimi ve günlükleme",
        "4.8 Test stratejisi",
    )
    for baslik, metin in zip(basliklar, p, strict=False):
        rapor.baslik(baslik, 2)
        rapor.metin(metin)

    rapor.baslik("4.9 Arayüz sekmeleri", 2)
    rapor.paragraf(
        "Aşağıdaki ekran görüntüleri, uygulamanın gerçek Tkinter penceresinden "
        "alınmıştır. Her görüntüde ilgili sekme, örnek bir sinyal çiftiyle "
        "çalıştırılmış ve sonuçlar grafiklerle gösterilmiştir."
    )
    ekranlar = (
        ("ekran_1_konvolusyon.png", "4.1", "Sekme 1: iki sinyal girişi, yöntem seçimi, üç grafik, sonuç tablosu ve durum çubuğu."),
        ("ekran_2_animasyon.png", "4.2", "Sekme 2: flip-and-slide animasyonu, çarpım terimleri ve adım dökümü."),
        ("ekran_3_ozellikler.png", "4.3", "Sekme 3: on bir özelliğin doğrulama tablosu ve kanıt paneli."),
        ("ekran_4_lti.png", "4.4", "Sekme 4: LTI özeti, dürtü/basamak yanıtı ve DTFT grafikleri."),
        ("ekran_5_karsilastirma.png", "4.5", "Sekme 5: yöntemlerin ikili fark matrisi."),
        ("ekran_6_ek_araclar.png", "4.6", "Sekme 6: Ek Araçlar alt sekmeleri ve bloklu konvolüsyon sonucu."),
    )
    for dosya, numara, altyazi in ekranlar:
        rapor.sekil(SEKIL_DIZINI / dosya, numara, altyazi, genislik=15.8)

    rapor.tablo(
        "4.1",
        "Projenin ana modülleri ve sorumlulukları.",
        ("Modül", "Sorumluluk"),
        (
            ("konvolusyon/sinyal.py", "Değişmez Sinyal modeli ve temel işlemler"),
            ("konvolusyon/cekirdek.py", "Beş konvolüsyon yöntemi ve sarmalayıcı"),
            ("konvolusyon/sinyaller.py", "Hazır sinyal üreteçleri"),
            ("konvolusyon/ifade.py", "AST tabanlı güvenli ifade değerlendirici"),
            ("konvolusyon/dogrulama.py", "Metin → Sinyal ayrıştırma ve doğrulama"),
            ("konvolusyon/ozellikler.py", "Cebirsel özellik doğrulama ve kanıtlar"),
            ("konvolusyon/lti.py", "Nedensellik, BIBO, DTFT ve filtre analizi"),
            ("konvolusyon/performans.py", "Süre ölçümü ve uzunluk taraması"),
            ("konvolusyon/bloklu.py", "Bindirme-toplama ve bindirme-saklama"),
            ("konvolusyon/fark_denklemi.py", "Yinelemeli fark denklemi çözücü"),
            ("konvolusyon/baglanti.py", "Seri, paralel ve geri besleme bağlantıları"),
            ("konvolusyon/dekonvolusyon.py", "Ters konvolüsyon"),
            ("konvolusyon/korelasyon.py", "Çapraz ve öz korelasyon"),
            ("konvolusyon/sureklizaman.py", "Sürekli zaman yaklaşımı"),
            ("konvolusyon/ses.py", "FIR filtreleme ve WAV işleme"),
            ("konvolusyon/konvolusyon2b.py", "2B konvolüsyon ve ayrılabilir çekirdekler"),
            ("arayuz/", "Tkinter arayüzü ve altı sekme"),
            ("rapor_uretici/", "Şekil, ekran görüntüsü ve Word raporu üretimi"),
        ),
        genislikler=(5.0, 11.0),
        boyut=8.5,
    )


def _ornekler(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("5 ÖRNEK ÇALIŞMALAR", 1)
    rapor.metin(icerik.ORNEKLER_GIRIS)

    # 5.1 Dikdörtgen * dikdörtgen
    rapor.baslik("5.1 Dikdörtgen * dikdörtgen = üçgen", 2)
    rapor.metin(icerik.ORNEK_DIKDORTGEN)
    y = bilgi["dikdortgen_y"]
    assert isinstance(y, Sinyal)
    beklenen = [1, 2, 3, 4, 3, 2, 1]
    rapor.tablo(
        "5.1",
        "Dikdörtgen örneğinde yazılım çıktısı ile elle hesaplanan değerlerin karşılaştırması.",
        ("n", "Beklenen y[n]", "Yazılım y[n]", "|Fark|"),
        (
            (int(n), b, float(v), abs(b - float(v)))
            for n, b, v in zip(y.indisler, beklenen, y.degerler, strict=False)
        ),
        genislikler=(2.5, 4.0, 4.0, 4.0),
    )
    rapor.sekil(
        bilgi["dikdortgen"],
        "5.1",
        "Dikdörtgen * dikdörtgen örneğinde x[n], h[n] ve y[n].",
    )

    # 5.2 Üstel * basamak
    rapor.baslik("5.2 a^n u[n] * u[n] ve kapalı form", 2)
    rapor.metin(icerik.ORNEK_USTEL)
    satirlar = []
    for i in range(8):
        satirlar.append(
            (
                i,
                float(bilgi["ustel_sonuc"]["0.5"].degerler[i]),
                float(bilgi["ustel_kapali"]["0.5"][i]),
                float(bilgi["ustel_sonuc"]["0.9"].degerler[i]),
                float(bilgi["ustel_kapali"]["0.9"][i]),
            )
        )
    rapor.tablo(
        "5.2",
        "a = 0,5 ve a = 0,9 için yazılım sonuçları ile kapalı form karşılaştırması.",
        ("n", "a=0,5 yazılım", "a=0,5 kapalı form", "a=0,9 yazılım", "a=0,9 kapalı form"),
        satirlar,
        genislikler=(1.5, 3.4, 3.6, 3.4, 3.6),
        boyut=8.5,
    )
    rapor.sekil(
        bilgi["ustel"],
        "5.2",
        "a = 0,5 ve a = 0,9 için yazılım ve kapalı form eğrileri.",
    )

    # 5.3 Sinüs * dikdörtgen
    rapor.baslik("5.3 Sinüs * dikdörtgen (hareketli ortalama)", 2)
    rapor.metin(icerik.ORNEK_SINUS)
    genlik = bilgi["sinus_genlik"]
    rapor.tablo(
        "5.3",
        "10 örnekli hareketli ortalamanın iki farklı frekanstaki ölçülen genlik oranı.",
        ("Normalize frekans f", "Ölçülen genlik oranı"),
        ((float(f), float(g)) for f, g in genlik.items()),
        genislikler=(6.0, 6.0),
    )
    rapor.sekil(
        bilgi["sinus"],
        "5.3",
        "Sinüs girişlerin hareketli ortalama çıkışı ve normalize genlik yanıtı.",
    )

    # 5.4 Rastgele
    rapor.baslik("5.4 Farklı uzunlukta rastgele sinyaller", 2)
    rapor.metin(icerik.ORNEK_RASTGELE)
    rapor.sekil(
        bilgi["rastgele"],
        "5.4",
        "Dokuz ve beş örnek uzunluğunda rastgele sinyallerin konvolüsyonu (tohum = 2024).",
    )

    # 5.5 Kaymış indeksler
    rapor.baslik("5.5 Negatif ve kaymış başlangıç indeksleri", 2)
    rapor.metin(icerik.ORNEK_KAYMIS)
    y_kaymis = bilgi["kaymis_y"]
    assert isinstance(y_kaymis, Sinyal)
    rapor.tablo(
        "5.4",
        "Negatif başlangıç indeksli örnekte y[n] değerleri.",
        ("n", "y[n]"),
        ((int(n), float(v)) for n, v in zip(y_kaymis.indisler, y_kaymis.degerler, strict=False)),
        genislikler=(2.5, 3.5),
    )
    rapor.sekil(
        bilgi["kaymis"],
        "5.5",
        "Başlangıç indeksleri -3 ve +2 olan sinyallerin konvolüsyonu; sonuç [-1, 5] desteğindedir.",
    )

    # 5.6 Yankı
    rapor.baslik("5.6 Gecikmiş darbelerle yankı sistemi", 2)
    rapor.metin(icerik.ORNEK_YANKI)
    rapor.sekil(
        bilgi["yanki"],
        "5.6",
        "h[n] = δ[n] + 0,5δ[n-6] + 0,25δ[n-12] yankı sisteminin dürtü ve çıkış yanıtı.",
    )

    # 5.7 Basamak yanıtı
    rapor.baslik("5.7 Dürtü yanıtı ile basamak yanıtı ilişkisi", 2)
    rapor.metin(icerik.ORNEK_BASAMAK)
    h = Sinyal([1.0, 1.0, 1.0], 0, "h")
    # Birim basamak u[n]; ilk N adım yanıtı için N uzunluklu kesit yeterlidir.
    s_konv, s_kum = _basamak_yaniti_karsilastir(h)
    rapor.tablo(
        "5.5",
        "Basamak yanıtının konvolüsyon ve kümülatif toplamla karşılaştırması.",
        ("n", "Konvolüsyon s[n]", "Kümülatif toplam", "|Fark|"),
        (
            (i, float(s_konv.degerler[i]), float(s_kum[i]), abs(float(s_konv.degerler[i]) - float(s_kum[i])))
            for i in range(len(s_kum))
        ),
        genislikler=(2.5, 4.0, 4.0, 4.0),
    )

    # 5.8 Yöntem karşılaştırması
    rapor.baslik("5.8 Aynı sinyallerin beş yöntemle hesabı", 2)
    rapor.metin(icerik.ORNEK_YONTEM)
    x = dikdortgen(0, 4)
    h = dikdortgen(0, 4)
    dogrudan = konvolusyon(x, h, "dogrudan")
    yontem_satirlari: list[tuple[object, ...]] = []
    for ad, anahtar in (
        ("Doğrudan toplam", "dogrudan"),
        ("Vektörleştirilmiş", "vektor"),
        ("Toeplitz matris", "toeplitz"),
        ("Dairesel", "dairesel"),
        ("FFT tabanlı", "fft"),
    ):
        sure, sonuc = _sure_olc(anahtar, x, h)
        yontem_satirlari.append((ad, _maks_fark(sonuc, dogrudan), sure))
    rapor.tablo(
        "5.6",
        "Beş yöntemin doğrudan sonuca göre maksimum farkı ve ölçülen medyan süresi (9 tekrar).",
        ("Yöntem", "Maks |fark|", "Medyan süre (ms)"),
        yontem_satirlari,
        genislikler=(6.0, 4.0, 5.0),
    )


def _lti(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("6 LTI SİSTEM ANALİZİ", 1)
    rapor.metin(icerik.LTI_BOLUM)
    lti = bilgi["lti"]
    assert isinstance(lti, dict)
    satirlar = []
    for anahtar, ad in (
        ("hareketli_ortalama", "Hareketli ortalama"),
        ("iir", "0,8^n u[n] (kesik)"),
        ("fark_alici", "Fark alıcı"),
    ):
        ozet = lti[anahtar]
        satirlar.append(
            (
                ad,
                "Evet" if ozet["nedensel"] else "Hayır",
                "Evet" if ozet["kararli"] else "Hayır",
                f"{float(ozet['sum_abs_h']):.4g}",
                "FIR" if ozet["fir"] else "IIR*",
                "Evet" if ozet["belleksiz"] else "Hayır",
                f"{complex(ozet['dc_kazanci']).real:.4g}",
                f"{complex(ozet['nyquist_kazanci']).real:.4g}",
                str(ozet["filtre_turu"]),
            )
        )
    rapor.tablo(
        "6.1",
        "Üç LTI sistemin analiz özeti (* kesik dizi nedeniyle FIR gibi temsil edilir).",
        ("Sistem", "Nedensel", "Kararlı", "Σ|h|", "Tür", "Belleksiz", "DC", "Nyquist", "Filtre türü"),
        satirlar,
        genislikler=(3.0, 1.6, 1.6, 1.8, 1.4, 1.8, 1.5, 1.7, 3.0),
        boyut=7.8,
    )
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_lti_hareketli_ortalama.png",
        "6.1",
        "Beş örnekli hareketli ortalamanın dürtü, basamak, genlik ve faz yanıtları.",
    )
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_lti_iir.png",
        "6.2",
        "0,8^n u[n] kesik üstel sistemin dürtü, basamak, genlik ve faz yanıtları.",
    )
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_lti_fark_alici.png",
        "6.3",
        "Birinci fark alıcının dürtü, basamak, genlik ve faz yanıtları.",
    )
    rapor.sekil(
        bilgi["lti_giris_cikis"],
        "6.4",
        "Hareketli ortalama sisteminin giriş-çıkış benzetimi.",
    )
    rapor.paragraf(
        "Şekil 6.4'te, iki farklı frekans bileşeni içeren bir giriş sinyali "
        "beş örnekli hareketli ortalamaya uygulanmıştır. Yüksek frekanslı "
        "bileşenin genliği belirgin biçimde azalırken düşük frekanslı bileşen "
        "korunmuştur. Bu gözlem, sistemin alçak geçiren karakterini zaman "
        "alanında doğrulamaktadır."
    )


def _ozellikler(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("7 ÖZELLİK DOĞRULAMA SONUÇLARI", 1)
    rapor.metin(icerik.OZELLIK_BOLUM)
    sonuclar = bilgi["ozellik_sonuc"]
    assert isinstance(sonuclar, list)
    rapor.tablo(
        "7.1",
        "On bir cebirsel özelliğin maksimum farkı ve geçme durumu.",
        ("Özellik", "Maksimum fark", "Durum"),
        ((ad, float(sonuc.maksimum_fark), "GEÇTİ" if sonuc.gecti else "KALDI") for ad, sonuc in sonuclar),
        genislikler=(8.5, 5.0, 3.0),
    )
    rapor.sekil(
        bilgi["ozellik_fark"],
        "7.1",
        "On bir özelliğin doğrulama farklarının logaritmik ölçekte dağılımı.",
    )
    rapor.sekil(
        bilgi["ozellik_karsilastirma"],
        "7.2",
        "Birleşme özelliğinde iki tarafın üst üste çizimi ve farkı.",
    )


def _performans(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("8 PERFORMANS ANALİZİ", 1)
    rapor.metin(icerik.PERFORMANS_BOLUM)
    satirlar = bilgi["performans_satir"]
    assert isinstance(satirlar, list)
    yontemler = ("dogrudan", "vektor", "toeplitz", "dairesel", "fft")
    uzunluklar = sorted({int(s["n"]) for s in satirlar})
    tablo_satirlari = []
    for n in uzunluklar:
        satir: list[float] = [float(n)]
        for yontem in yontemler:
            deger = next(
                float(s["medyan_ms"])
                for s in satirlar
                if int(s["n"]) == n and s["yontem"] == yontem
            )
            satir.append(deger)
        tablo_satirlari.append(tuple(satir))
    rapor.tablo(
        "8.1",
        "L = N = M için beş yöntemin medyan süreleri (ms, 5 tekrar).",
        ("L", "Doğrudan", "Vektör", "Toeplitz", "Dairesel", "FFT"),
        tablo_satirlari,
        genislikler=(2.2, 2.9, 2.9, 2.9, 2.9, 2.9),
        boyut=8.5,
        not_="Süreler duvar saati ölçümüdür; donanım ve yazılım sürümlerine bağlıdır.",
    )
    rapor.sekil(
        bilgi["performans"],
        "8.1",
        "Beş yöntemin log-log ölçekte ölçülen süreleri ve teorik kılavuz eğriler.",
    )
    rapor.paragraf(
        f"Ölçülen verilerde FFT'nin doğrudan toplamı geçtiği eşik yaklaşık "
        f"{bilgi['kesisim']:.0f} örnek olarak bulunmuştur. Bu değer, kullanılan "
        "donanıma ve uygulama ayrıntılarına göre değişebilir; ancak eğilim, "
        "FFT'nin büyük sinyallerde neden tercih edildiğini açıkça gösterir."
    )
    ortam = ortam_bilgisi()
    rapor.tablo(
        "8.2",
        "Performans ölçümlerinin alındığı ortam.",
        ("Özellik", "Değer"),
        (
            ("Platform", ortam["platform"]),
            ("Python", ortam["python"]),
            ("NumPy", ortam["numpy"]),
            ("İşlemci", ortam["islemci"]),
            ("Makine", ortam["makine"]),
        ),
        genislikler=(5.0, 11.0),
        boyut=8.5,
    )


def _testler(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("9 TEST VE DOĞRULAMA", 1)
    rapor.metin(icerik.TEST_BOLUM)
    ozet = _test_ozeti()
    rapor.paragraf(
        f"Son çalıştırmada {ozet['gecti']} test geçmiş, {ozet['atlandi']} test "
        f"atlanmıştır. Ölçülen toplam dal kapsamı %{ozet['kapsam']} düzeyindedir."
    )
    dosyalar = sorted(ozet["dosyalar"].items())
    rapor.tablo(
        "9.1",
        "Test dosyaları ve çalıştırılan test sayıları.",
        ("Test dosyası", "Test sayısı"),
        dosyalar,
        genislikler=(9.0, 4.0),
        boyut=8.5,
    )
    if ozet["moduller"]:
        rapor.tablo(
            "9.2",
            "Hesaplama katmanı modüllerinin dal kapsamı.",
            ("Modül", "İfade", "Kaçırılan", "Dal", "Kısmi", "Kapsam (%)"),
            (
                (
                    m["modul"],
                    m["ifade"],
                    m["kacirilan"],
                    m["dal"],
                    m["kismi"],
                    m["yuzde"],
                )
                for m in ozet["moduller"]
            ),
            genislikler=(4.3, 2.0, 2.2, 1.6, 1.6, 2.6),
            boyut=8.0,
        )


def _katman_c(rapor: Rapor, bilgi: dict[str, Any]) -> None:
    rapor.baslik("10 KATMAN C ÇALIŞMALARI", 1)
    p = icerik.KATMAN_C.strip().split("\n\n")
    basliklar = (
        "10.1 Bloklu konvolüsyon",
        "10.2 Fark denklemi çözücü",
        "10.3 Sistem bağlantıları",
        "10.4 Ters konvolüsyon",
        "10.5 Korelasyon",
        "10.6 Sürekli zaman yaklaşımı",
        "10.7 Ses filtreleme",
        "10.8 2B görüntü konvolüsyonu",
    )
    for baslik, metin in zip(basliklar, p[1:], strict=False):
        rapor.baslik(baslik, 2)
        rapor.metin(metin)

    rapor.baslik("10.9 Bloklu konvolüsyon sonuçları", 2)
    rapor.tablo(
        "10.1",
        "Bindirme-toplama ve bindirme-saklama yöntemlerinin blok boyutuna göre sonuçları.",
        ("Yöntem", "Blok", "Blok sayısı", "İşlem", "Maks |fark|"),
        _blok_tablosu(),
        genislikler=(2.5, 2.0, 3.0, 3.0, 4.0),
        boyut=8.5,
    )
    rapor.sekil(
        bilgi["bloklu"],
        "10.1",
        "Bloklu konvolüsyon sonucu ve doğrudan sonuca göre fark.",
    )
    rapor.sekil(
        grafik_uret.CIKTI / "sekil_akis_bloklu.png",
        "10.2",
        "Bindirme-toplama algoritmasının akış diyagramı.",
        genislik=11.0,
    )
    rapor.sekil(
        bilgi["fark"],
        "10.3",
        "Birinci derece fark denkleminin dürtü ve basamak yanıtı.",
    )
    rapor.sekil(
        bilgi["baglanti"],
        "10.4",
        "Seri, paralel ve geri besleme bağlantılarının eşdeğer dürtü yanıtları.",
    )
    rapor.sekil(
        bilgi["dekonvolusyon"],
        "10.5",
        "Ters konvolüsyonla x[n]'in geri bulunması ve artık hata.",
    )
    rapor.sekil(
        bilgi["korelasyon"],
        "10.6",
        "Çapraz ve öz korelasyon.",
    )
    rapor.sekil(
        bilgi["surekli"],
        "10.7",
        "Sürekli zaman yaklaşımı ve Δt küçüldükçe maksimum hatanın azalması.",
    )
    rapor.tablo(
        "10.2",
        "Örnekleme adımına göre sürekli zaman yaklaşımının maksimum hatası.",
        ("Δt", "Maksimum hata"),
        _surekli_tablo(),
        genislikler=(5.0, 6.0),
    )
    rapor.sekil(
        bilgi["ses"],
        "10.8",
        "Ses dalga formu ve spektrumu: 9 örnekli hareketli ortalama öncesi/sonrası.",
    )
    rapor.sekil(
        bilgi["iki_b"],
        "10.9",
        "2B konvolüsyon: giriş, bulanıklaştırma ve keskinleştirme.",
    )


def _tartisma_sonuc(rapor: Rapor) -> None:
    rapor.baslik("11 TARTIŞMA", 1)
    rapor.metin(icerik.TARTISMA)
    rapor.baslik("12 SONUÇ VE GELECEK ÇALIŞMALAR", 1)
    rapor.metin(icerik.SONUC)


def _kaynakca(rapor: Rapor) -> None:
    rapor.baslik("KAYNAKÇA", 1)
    kaynaklar = (
        "Oppenheim, A. V., & Willsky, A. S. (1997). Signals and Systems (2nd ed.). Prentice Hall.",
        "Oppenheim, A. V., & Schafer, R. W. (2010). Discrete-Time Signal Processing (3rd ed.). Pearson.",
        "Proakis, J. G., & Manolakis, D. G. (2007). Digital Signal Processing: Principles, Algorithms, and Applications (4th ed.). Pearson.",
        "Python Software Foundation. (2026). Python 3 Documentation. https://docs.python.org/3/",
        "NumPy Developers. (2026). NumPy Documentation (Version 2.5). https://numpy.org/doc/",
        "Matplotlib Development Team. (2026). Matplotlib Documentation (Version 3.11). https://matplotlib.org/stable/",
        "python-docx Developers. (2026). python-docx Documentation. https://python-docx.readthedocs.io/",
        "IEEE. (2026). IEEE Editorial Style Manual for Authors. https://journals.ieeeauthorcenter.ieee.org/",
    )
    for kaynak in kaynaklar:
        paragraf = rapor.doc.add_paragraph(kaynak)
        paragraf.paragraph_format.left_indent = Cm(1.0)
        paragraf.paragraph_format.first_line_indent = Cm(-1.0)
        paragraf.paragraph_format.line_spacing = 1.15


def _ekler(rapor: Rapor) -> None:
    rapor.sayfa_sonu()
    rapor.baslik("EK-A: KAYNAK KOD", 1)
    rapor.paragraf(
        "Bu ekte projenin gerçek kaynak dosyaları, satır numaralarıyla ve "
        "değiştirilmeden verilmiştir. Dosyalar; hesaplama katmanı, arayüz, "
        "testler, rapor üretici ve giriş noktasını kapsar."
    )
    dosyalar: list[Path] = []
    for klasor in ("konvolusyon", "arayuz", "testler", "rapor_uretici"):
        dosyalar.extend(sorted((KOK / klasor).glob("*.py")))
    dosyalar.append(KOK / "main.py")
    for yol in dosyalar:
        rapor.kod_dosyasi(yol, baslik=str(yol.relative_to(KOK)).replace("\\", "/"))

    rapor.sayfa_sonu()
    rapor.baslik("EK-B: TAM TEST ÇIKTISI", 1)
    rapor.paragraf(
        "Aşağıdaki çıktı, ``python -m pytest -v --cov=konvolusyon --cov-branch "
        "--cov-report=term-missing`` komutunun gerçek çıktısıdır."
    )
    test_metni = (KOK / "test_sonuclari.txt").read_text(encoding="utf-8", errors="replace")
    paragraf = rapor.doc.add_paragraph(style="Kod")
    calistir = paragraf.add_run(test_metni)
    calistir._r.set(qn("xml:space"), "preserve")
    calistir.font.size = Pt(6.5)

    rapor.sayfa_sonu()
    rapor.baslik("EK-C: KULLANICI KILAVUZU", 1)
    rapor.metin(KULLANIM_KILAVUZU)

    rapor.sayfa_sonu()
    rapor.baslik("EK-D: EK SAYISAL TABLOLAR", 1)
    rapor.paragraf(
        "Bu ekte, raporun ana metninde özetlenen bazı sayısal sonuçların tam "
        "dökümü verilmiştir. Değerler, rapor üretimi sırasında yeniden "
        "hesaplanmıştır."
    )
    x = dikdortgen(0, 4)
    h = dikdortgen(0, 4)
    dogrudan = konvolusyon(x, h, "dogrudan")
    rapor.tablo(
        "D.1",
        "Dikdörtgen örneğinin tam sayısal dökümü.",
        ("n", "x[n]", "h[n]", "y[n]"),
        (
            (int(n), 1, 1, float(v))
            for n, v in zip(dogrudan.indisler, dogrudan.degerler, strict=False)
        ),
        genislikler=(2.0, 3.0, 3.0, 3.0),
    )
    satirlar = []
    for yontem in ("dogrudan", "vektor", "toeplitz", "dairesel", "fft"):
        sure, sonuc = _sure_olc(yontem, x, h, tekrar=15)
        satirlar.append((yontem, float(np.max(np.abs(sonuc.degerler - dogrudan.degerler))), sure))
    rapor.tablo(
        "D.2",
        "Beş yöntemin aynı girdi üzerindeki farkı ve süresi (15 tekrar).",
        ("Yöntem", "Maks |fark|", "Medyan süre (ms)"),
        satirlar,
        genislikler=(4.0, 4.0, 5.0),
    )
    rapor.paragraf(
        "Tüm sayısal değerler, ``rapor_uretici/rapor_olustur.py`` betiği "
        "çalıştırıldığında yeniden üretilir. Şekiller 200 dpi çözünürlükte, "
        "ekran görüntüleri ise gerçek Tkinter penceresinden alınmıştır."
    )


KULLANIM_KILAVUZU = """
Uygulamayı çalıştırmak için proje dizininde ``python main.py`` komutu kullanılır. Uygulama açıldığında altı ana sekme görülür. İlk sekmede iki sinyalin kaynağı seçilir: "Elle", "Hazır sinyal", "İfade" veya "Dosyadan". Elle girişte değerler virgül, noktalı virgül, boşluk veya satır sonuyla ayrılabilir. Ondalık ayırıcı olarak nokta veya virgül kullanılabilir; ``1,5; 2,5`` iki değer, ``1.5`` tek değerdir. Orijin işareti için ``{1, 2, [3], 4}`` biçimi kullanılabilir; burada ``[3]`` n=0 konumunu belirtir.

Sinyal girişinin altındaki başlangıç indeksi ve uzunluk alanları, hazır sinyaller için destek aralığını belirler. "Hazır sinyal" seçildiğinde sinyal türüne göre parametre alanları görünür. "İfade" seçildiğinde ``n`` değişkeni ve ``sin, cos, exp, log, sqrt, abs, sign, floor, ceil, where`` fonksiyonları kullanılabilir; ``pi``, ``e`` ve ``j`` sabitleri tanımlıdır. Örnek: ``0.5**n * (n >= 0)``.

Yöntem açılır listesinden beş yöntemden biri veya "Otomatik" seçilir. "Hesapla" düğmesine basıldığında sonuç üç grafikte ve sonuç tablosunda gösterilir. Durum çubuğunda yöntem, süre, uzunluklar, başlangıç/bitiş indeksleri, maksimum değer ve konumu, toplam ve enerji yer alır. Uzun hesaplamalarda "İptal" düğmesi kullanılabilir. "Temizle" girişleri ve sonuçları sıfırlar; "x ↔ h" iki sinyali yer değiştirir.

Adım Adım sekmesi, flip-and-slide animasyonunu gösterir. "Oynat/Duraklat", "İleri", "Geri", "Sıfırla" düğmeleri ve hız kaydırıcısı ile animasyon denetlenir. Belirli bir n değerine atlamak için ilgili alan kullanılır. Üst grafikte x[k] ve h[n-k], orta grafikte çarpım terimleri, alt grafikte tamamlanan y[n] noktaları görülür. Sayısal döküm, her adımda toplamı adım adım gösterir.

Özellikler sekmesinde üçüncü sinyal ``g`` girilir ve "Hepsini Doğrula" düğmesine basılır. On bir özellik için maksimum fark ve geçme durumu tabloda listelenir. Bir satır seçildiğinde iki tarafın karşılaştırması ve fark grafiği çizilir; sağdaki panelde kısa kanıt özeti görünür.

LTI Analizi sekmesi, ana sekmedeki ``h`` sinyalini sistem dürtü yanıtı olarak alır. "Yenile" düğmesi özeti ve grafikleri günceller. Giriş sinyali alanına bir dizi girilerek sistem çıkışı konvolüsyonla hesaplanır ve girişle birlikte çizilir. Nedensellik, kararlılık, FIR/IIR, belleksizlik, DC/Nyquist kazancı ve filtre türü özet kutusunda görünür.

Karşılaştırma sekmesi, beş yöntemin ikili fark matrisini gösterir. "Tara" düğmesi, seçilen uzunluk aralığında performans taraması başlatır; sonuçlar tablo ve log-log grafikte gösterilir. Tarama sırasında "İptal" düğmesi kullanılabilir. Ölçümler makineye bağlıdır.

Ek Araçlar sekmesinde sekiz alt sekme bulunur: Bloklu, Fark Denklemi, Bağlantılar, Ters Konvolüsyon, Korelasyon, Sürekli Zaman, Ses ve 2B Görüntü. Bloklu alt sekmesi ana ekrandaki sinyalleri kullanır; diğerleri kendi giriş alanlarına sahiptir. Ses alt sekmesinde bir WAV dosyası seçilir, çekirdek ve parametre belirlenir, "Filtrele" ile sonuç çizilir, "Kaydet" ile yeni WAV yazılır.

Kısayollar: ``Ctrl+Enter`` hesapla, ``Ctrl+L`` temizle, ``Ctrl+S`` oturum kaydet, ``Ctrl+O`` oturum aç, ``Space`` animasyon oynat/duraklat, ``F1`` yardım. Görünüm menüsünden açık/koyu tema ve yazı boyutu değiştirilebilir; bu ayarlar kullanıcı ayar dosyasında saklanır.

Sorun giderme: Geçersiz girişlerde Türkçe uyarı penceresi çıkar ve ayrıntı günlük dosyasına yazılır. WAV dosyası okunamıyorsa dosyanın PCM kodlamalı olduğundan emin olun. Ekran görüntüsü alınamıyorsa ``mss`` paketinin kurulu olduğunu kontrol edin.
"""


def _rapor_olustur(mevcut: bool) -> Path:
    if mevcut:
        bilgi = _mevcut_bilgi()
    else:
        bilgi = grafik_uret.uret()
        try:
            ekran_goruntusu.uret()
        except Exception as exc:  # pragma: no cover - görüntü ortamına bağlı
            sys.stderr.write(f"Uyarı: ekran görüntüleri yenilenemedi: {exc}\n")

    rapor = Rapor()
    rapor.kapak()
    rapor.on_bolum()
    rapor.govdeye_gec()

    _giris(rapor)
    _kuram(rapor)
    _algoritma(rapor)
    _yazilim(rapor, bilgi)
    _ornekler(rapor, bilgi)
    _lti(rapor, bilgi)
    _ozellikler(rapor, bilgi)
    _performans(rapor, bilgi)
    _testler(rapor, bilgi)
    _katman_c(rapor, bilgi)
    _tartisma_sonuc(rapor)
    _kaynakca(rapor)
    _ekler(rapor)
    rapor.listeleri_doldur()
    return rapor.kaydet(CIKTI)


def _sinus_genlik_hesapla() -> dict[str, float]:
    """10 örnekli hareketli ortalamanın iki frekanstaki genlik oranını ölçer.

    Returns:
        Normalize frekans anahtarlarıyla genlik oranları; örneğin
        ``{"0.02": 0.98, "0.20": 0.62}``.
    """
    h = dikdortgen(0, 10)
    genlikler: dict[str, float] = {}
    for frekans in (0.02, 0.20):
        x = sinus(frekans=frekans, uzunluk=80)
        y = konvolusyon(x, h, "vektor")
        genlikler[f"{frekans:.2f}"] = float(
            np.max(np.abs(y.degerler)) / np.max(np.abs(x.degerler))
        )
    return genlikler


def _kesisim_noktasi(
    satirlar: Sequence[dict[str, Any]], uzunluklar: Sequence[int]
) -> float:
    """FFT'nin doğrudan toplamı geçtiği ilk uzunluğu (çift katlama) bulur.

    Args:
        satirlar: ``tarama`` çıktısı.
        uzunluklar: Artan sıradaki taranan uzunluklar.

    Returns:
        Kesişim uzunluğu; bulunamazsa en büyük uzunluk.
    """
    fft = {int(s["n"]): float(s["medyan_ms"]) for s in satirlar if s["yontem"] == "fft"}
    dogrudan = {
        int(s["n"]): float(s["medyan_ms"])
        for s in satirlar
        if s["yontem"] == "dogrudan"
    }
    sirali = sorted(int(n) for n in uzunluklar)
    for n in sirali[:-1]:
        if n in fft and n * 2 in fft and n in dogrudan and n * 2 in dogrudan:
            if fft[n] < dogrudan[n] and fft[n * 2] >= dogrudan[n * 2]:
                return float(n * 2)
    return float(sirali[-1])


def _mevcut_bilgi() -> dict[str, Any]:
    """Şekilleri yeniden üretmeden, mevcut dosyalarla gerekli bilgiyi kurar."""
    from konvolusyon import (
        hepsini_dogrula,
    )
    from konvolusyon.performans import tarama
    from konvolusyon.sinyaller import ustel

    y = konvolusyon(dikdortgen(0, 4), dikdortgen(0, 4), "dogrudan")
    a = 0.5
    b = 0.9
    y05 = konvolusyon(ustel(a, 0, 40), Sinyal(np.ones(12), 0), "vektor")
    y09 = konvolusyon(ustel(b, 0, 40), Sinyal(np.ones(12), 0), "vektor")
    n05 = y05.indisler[:40]
    n09 = y09.indisler[:40]
    h_lti = {
        "hareketli_ortalama": lti_analizi(Sinyal(np.ones(5) / 5.0, 0)),
        "iir": lti_analizi(ustel(0.8, 0, 40)),
        "fark_alici": lti_analizi(Sinyal([1.0, -1.0], 0)),
    }
    performans_uzunluklari = [16, 32, 64, 128, 256, 512]
    performans_satir = tarama(performans_uzunluklari, tekrar=5, tohum=7)
    return {
        "dikdortgen_y": y,
        "ustel_sonuc": {"0.5": y05, "0.9": y09},
        "ustel_kapali": {
            "0.5": (1 - a ** (n05 + 1)) / (1 - a),
            "0.9": (1 - b ** (n09 + 1)) / (1 - b),
        },
        "sinus_genlik": _sinus_genlik_hesapla(),
        "kaymis_y": konvolusyon(
            Sinyal([1, 2, 3, 2, 1], -3), Sinyal([0.5, 1.0, 0.5], 2), "dogrudan"
        ),
        "yanki": grafik_uret.CIKTI / "sekil_ornek_yanki.png",
        "rastgele": grafik_uret.CIKTI / "sekil_ornek_rastgele.png",
        "kaymis": grafik_uret.CIKTI / "sekil_ornek_kaymis.png",
        "dikdortgen": grafik_uret.CIKTI / "sekil_ornek_dikdortgen.png",
        "ustel": grafik_uret.CIKTI / "sekil_ornek_ustel.png",
        "sinus": grafik_uret.CIKTI / "sekil_ornek_sinus.png",
        "ozellik_fark": grafik_uret.CIKTI / "sekil_ozellik_fark.png",
        "ozellik_karsilastirma": grafik_uret.CIKTI / "sekil_ozellik_karsilastirma.png",
        "ozellik_sonuc": hepsini_dogrula(
            Sinyal([1.0, 2.0, 3.0], 0), Sinyal([0.5, 1.0, 0.5], 0), Sinyal([1.0, -1.0, 1.0], 0)
        ),
        "lti": h_lti,
        "lti_giris_cikis": grafik_uret.CIKTI / "sekil_lti_giris_cikis.png",
        "performans": grafik_uret.CIKTI / "sekil_performans.png",
        "performans_satir": performans_satir,
        "kesisim": _kesisim_noktasi(performans_satir, performans_uzunluklari),
        "bloklu": grafik_uret.CIKTI / "sekil_katman_c_bloklu.png",
        "fark": grafik_uret.CIKTI / "sekil_katman_c_fark.png",
        "baglanti": grafik_uret.CIKTI / "sekil_katman_c_baglanti.png",
        "dekonvolusyon": grafik_uret.CIKTI / "sekil_katman_c_dekonvolusyon.png",
        "korelasyon": grafik_uret.CIKTI / "sekil_katman_c_korelasyon.png",
        "surekli": grafik_uret.CIKTI / "sekil_katman_c_surekli.png",
        "ses": grafik_uret.CIKTI / "sekil_katman_c_ses.png",
        "iki_b": grafik_uret.CIKTI / "sekil_katman_c_2b.png",
    }


def main(argv: Sequence[str] | None = None) -> int:
    """Betik giriş noktası."""
    ayristirici = argparse.ArgumentParser(description="Word raporunu üretir.")
    ayristirici.add_argument(
        "--mevcut",
        action="store_true",
        help="Şekilleri ve ekran görüntülerini yeniden üretmeden mevcut dosyaları kullan.",
    )
    secim = ayristirici.parse_args(argv)
    yol = _rapor_olustur(secim.mevcut)
    print(f"Rapor üretildi: {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
