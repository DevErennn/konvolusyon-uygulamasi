"""Sinyal ve oturum dosyalarının okunması/yazılması.

Desteklenen biçimler:

* **CSV/TXT:** İki sütun (``n``, ``deger``), tek sütun (yalnızca değer) veya
  ikiden çok değer içeren tek satır (``1 2 3 4``; yalnızca değerler).
  Başlık satırı isteğe bağlıdır; ``#`` ile başlayan satırlar yorum sayılır.
* **JSON:** Tek sinyal (``{"baslangic": ..., "degerler": [...]}``) veya
  oturum (``{"x": {...}, "h": {...}, "y": {...}}``).

Modül Tkinter ve Matplotlib'e bağımlı değildir; arayüz, testler ve rapor
üretici tarafından aynı biçimde kullanılabilir.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

from .hatalar import DosyaHatasi, GecersizSinyalHatasi
from .sinyal import Sinyal
from .yardimci import MAKS_SINYAL_UZUNLUGU, sayi_metni

SURUM = 1
"""Dosya biçimi sürümü."""

_CSV_AYIRICI = ","
_YORUM_ONEKI = "#"


def _sayi_oku(metin: str) -> float | complex:
    """Tek bir belirteci sayıya çevirir; Türkçe ondalık virgülü destekler."""
    temiz = metin.strip().replace(" ", "")
    if not temiz:
        raise DosyaHatasi("Boş sayı alanı.")
    if temiz.lower().endswith("j"):
        try:
            return complex(temiz)
        except ValueError as exc:
            raise DosyaHatasi(f"'{metin}' karmaşık sayıya çevrilemedi.") from exc
    if temiz.count(",") == 1 and "." not in temiz:
        temiz = temiz.replace(",", ".")
    try:
        return float(temiz)
    except ValueError as exc:
        raise DosyaHatasi(f"'{metin}' sayıya çevrilemedi.") from exc


def _sinyal_sozluk(sinyal: Sinyal) -> dict[str, Any]:
    """Bir sinyali JSON'a yazılabilir sözlüğe dönüştürür."""
    veri: dict[str, Any] = {
        "surum": SURUM,
        "baslangic": int(sinyal.baslangic),
        "ad": sinyal.ad,
        "uzunluk": int(sinyal.uzunluk),
    }
    if np.iscomplexobj(sinyal.degerler):
        veri["gercek"] = [float(v) for v in sinyal.degerler.real]
        veri["sanal"] = [float(v) for v in sinyal.degerler.imag]
    else:
        veri["degerler"] = [float(v) for v in sinyal.degerler]
    return veri


def _sozlukten_sinyal(sozluk: Any, varsayilan_ad: str = "sinyal") -> Sinyal:
    """JSON sözlüğünü doğrulanmış :class:`Sinyal` nesnesine çevirir."""
    if not isinstance(sozluk, dict):
        raise DosyaHatasi("JSON sinyal verisi bir nesne (sözlük) olmalı.")
    baslangic = sozluk.get("baslangic", 0)
    ad = sozluk.get("ad", varsayilan_ad)
    try:
        if "gercek" in sozluk and "sanal" in sozluk:
            gercek = np.asarray(sozluk["gercek"], dtype=float)
            sanal = np.asarray(sozluk["sanal"], dtype=float)
            if gercek.shape != sanal.shape:
                raise DosyaHatasi("Gerçek ve sanal kısımların uzunluğu eşit değil.")
            degerler = gercek + 1j * sanal
        elif "degerler" in sozluk:
            degerler = np.asarray(sozluk["degerler"])
            if np.iscomplexobj(degerler):
                degerler = degerler.astype(np.complex128)
            else:
                degerler = degerler.astype(np.float64)
        else:
            raise DosyaHatasi("JSON içinde 'degerler' ya da 'gercek'/'sanal' yok.")
        return Sinyal(degerler, int(baslangic), str(ad))
    except GecersizSinyalHatasi as exc:
        raise DosyaHatasi(f"JSON sinyal verisi geçersiz: {exc}") from exc
    except (TypeError, ValueError, OverflowError) as exc:
        raise DosyaHatasi(f"JSON sinyal verisi okunamadı: {exc}") from exc


def sinyal_json_yaz(sinyal: Sinyal, yol: str | Path) -> Path:
    """Bir sinyali JSON dosyasına yazar ve yolu döndürür.

    Example:
        >>> import tempfile, pathlib
        >>> yol = pathlib.Path(tempfile.gettempdir()) / "ornek_sinyal.json"
        >>> sinyal_json_yaz(Sinyal([1, 2], -1), yol).exists()
        True
    """
    hedef = Path(yol)
    try:
        hedef.write_text(
            json.dumps(_sinyal_sozluk(sinyal), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as exc:
        raise DosyaHatasi(f"'{hedef}' dosyasına yazılamadı: {exc}") from exc
    return hedef


def sinyal_json_oku(yol: str | Path) -> Sinyal:
    """JSON dosyasından tek bir sinyal okur."""
    kaynak = Path(yol)
    try:
        veri = json.loads(kaynak.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise DosyaHatasi(f"'{kaynak}' dosyası okunamadı: {exc}") from exc
    except ValueError as exc:
        raise DosyaHatasi(f"'{kaynak}' geçerli JSON değil: {exc}") from exc
    return _sozlukten_sinyal(veri)


def oturum_json_yaz(
    x: Sinyal,
    h: Sinyal,
    y: Sinyal | None,
    yol: str | Path,
) -> Path:
    """Sinyalleri ve varsa sonucu tek bir oturum JSON dosyasına yazar."""
    hedef = Path(yol)
    veri: dict[str, Any] = {
        "surum": SURUM,
        "x": _sinyal_sozluk(x),
        "h": _sinyal_sozluk(h),
    }
    if y is not None:
        veri["y"] = _sinyal_sozluk(y)
    try:
        hedef.write_text(
            json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except OSError as exc:
        raise DosyaHatasi(f"'{hedef}' dosyasına yazılamadı: {exc}") from exc
    return hedef


def oturum_json_oku(yol: str | Path) -> dict[str, Sinyal]:
    """Oturum JSON dosyasını okur; ``x``, ``h`` ve varsa ``y`` döndürür."""
    kaynak = Path(yol)
    try:
        veri = json.loads(kaynak.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise DosyaHatasi(f"'{kaynak}' dosyası okunamadı: {exc}") from exc
    except ValueError as exc:
        raise DosyaHatasi(f"'{kaynak}' geçerli JSON değil: {exc}") from exc
    if not isinstance(veri, dict) or "x" not in veri or "h" not in veri:
        raise DosyaHatasi("Oturum dosyasında 'x' ve 'h' sinyalleri bulunmalı.")
    sonuc = {
        "x": _sozlukten_sinyal(veri["x"], "x"),
        "h": _sozlukten_sinyal(veri["h"], "h"),
    }
    if "y" in veri:
        sonuc["y"] = _sozlukten_sinyal(veri["y"], "y")
    return sonuc


def sinyal_csv_yaz(
    sinyal: Sinyal,
    yol: str | Path,
    ayirici: str = _CSV_AYIRICI,
) -> Path:
    """Bir sinyali ``n,deger`` sütunlarıyla CSV/TXT dosyasına yazar."""
    hedef = Path(yol)
    try:
        with hedef.open("w", encoding="utf-8", newline="") as dosya:
            yazici = csv.writer(dosya, delimiter=ayirici)
            yazici.writerow(["n", "deger"])
            for n, deger in zip(sinyal.indisler, sinyal.degerler, strict=False):
                yazici.writerow([int(n), sayi_metni(deger.item())])
    except OSError as exc:
        raise DosyaHatasi(f"'{hedef}' dosyasına yazılamadı: {exc}") from exc
    return hedef


def _satirlari_ayir(satir: str) -> list[str]:
    """Bir CSV satırını noktalı virgül, virgül veya boşluğa göre ayırır.

    Noktalı virgül önceliklidir; böylece ondalık virgül içeren dosyalar
    (``0;1,5``) doğru ayrıştırılır.
    """
    if ";" in satir:
        return [parca.strip() for parca in satir.split(";")]
    if _CSV_AYIRICI in satir:
        return [parca.strip() for parca in satir.split(_CSV_AYIRICI)]
    return satir.split()


def sinyal_csv_oku(
    yol: str | Path,
    baslangic: int = 0,
    ayirici: str = _CSV_AYIRICI,
) -> Sinyal:
    """CSV/TXT dosyasından sinyal okur.

    İki sütun varsa ilk sütun zaman indeksi ``n``, ikincisi değer kabul edilir;
    indeksler ardışık değilse aradaki boşluklar sıfırla doldurulur. Tek sütun
    varsa değerler ``baslangic`` indeksinden başlatılır. İkiden çok değer içeren
    tek satırlık dosya değer listesi sayılır; çok satırda ikiden çok sütun hatadır.

    Args:
        yol: Okunacak dosya.
        baslangic: Tek sütunlu dosyalarda kullanılacak başlangıç indeksi.
        ayirici: Virgül yerine kullanılacak ayırıcı.

    Raises:
        DosyaHatasi: Dosya yoksa, boşsa veya sayıya çevrilemeyen alan varsa.
    """
    kaynak = Path(yol)
    if not kaynak.exists():
        raise DosyaHatasi(f"'{kaynak}' dosyası bulunamadı.")
    try:
        # utf-8-sig: Excel'in eklediği BOM ilk satırın atlanmasına yol açmasın.
        satirlar = kaynak.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise DosyaHatasi(f"'{kaynak}' dosyası okunamadı: {exc}") from exc

    ham: list[list[str]] = []
    for satir in satirlar:
        temiz = satir.strip()
        if not temiz or temiz.startswith(_YORUM_ONEKI):
            continue
        parcalar = _satirlari_ayir(temiz) if ayirici == _CSV_AYIRICI else temiz.split(ayirici)
        ham.append([p.strip() for p in parcalar if p.strip()])

    if not ham:
        raise DosyaHatasi(f"'{kaynak}' dosyasında okunacak veri yok.")

    if len(ham) == 1 and len(ham[0]) > 2:
        ham = [[parca] for parca in ham[0]]

    ilk = ham[0]
    iki_sutun = len(ilk) >= 2
    # Başlık satırı: ilk alan sayıya çevrilemiyorsa atla.
    try:
        _sayi_oku(ilk[0])
    except DosyaHatasi:
        ham = ham[1:]
        if not ham:
            raise DosyaHatasi(
                f"'{kaynak}' dosyasında başlıktan başka veri yok."
            ) from None

    if iki_sutun:
        indeksler: list[int] = []
        degerler: list[float | complex] = []
        for sira, parca in enumerate(ham, start=1):
            if len(parca) < 2:
                raise DosyaHatasi(
                    f"{sira}. satırda iki sütun bekleniyordu, {len(parca)} bulundu."
                )
            if len(parca) > 2:
                raise DosyaHatasi(
                    f"{sira}. satırda iki sütun bekleniyordu, {len(parca)} bulundu. "
                    "Ondalık virgül kullanıyorsanız sütunları ';' ile ayırın."
                )
            try:
                indeks = float(parca[0])
                if not indeks.is_integer():
                    raise ValueError("indeks tamsayı değil")
            except ValueError as exc:
                raise DosyaHatasi(
                    f"{sira}. satırın indeksi '{parca[0]}' tamsayıya çevrilemedi."
                ) from exc
            indeksler.append(int(indeks))
            degerler.append(_sayi_oku(parca[1]))
        if len(set(indeksler)) != len(indeksler):
            raise DosyaHatasi("Dosyada yinelenen zaman indeksi var.")
        bas = min(indeksler)
        son = max(indeksler)
        if son - bas + 1 > MAKS_SINYAL_UZUNLUGU:
            raise DosyaHatasi(
                f"İndeks aralığı çok geniş ({son - bas + 1} > {MAKS_SINYAL_UZUNLUGU})."
            )
        dizi: np.ndarray = np.zeros(
            son - bas + 1,
            dtype=complex if any(isinstance(v, complex) for v in degerler) else float,
        )
        for n, deger in zip(indeksler, degerler, strict=False):
            dizi[n - bas] = deger
        return Sinyal(dizi, bas, kaynak.stem)

    degerler = [_sayi_oku(parca[0]) for parca in ham]
    dizi = np.asarray(degerler)
    return Sinyal(dizi, int(baslangic), kaynak.stem)


def sinyal_oku(yol: str | Path, baslangic: int = 0) -> Sinyal:
    """Uzantıya göre CSV/TXT veya JSON sinyal dosyası okur."""
    kaynak = Path(yol)
    if kaynak.suffix.lower() == ".json":
        return sinyal_json_oku(kaynak)
    return sinyal_csv_oku(kaynak, baslangic=baslangic)


def wav_oku(yol: str | Path) -> tuple[np.ndarray, int]:
    """Mono PCM WAV dosyasını ``[-1, 1]`` aralığında float diziye okur.

    Args:
        yol: Okunacak ``.wav`` dosyası.

    Returns:
        ``(ornekler, ornekleme_hizi)`` çifti. Çok kanallı dosyalarda kanalların
        ortalaması alınır.

    Raises:
        DosyaHatasi: Dosya yoksa, PCM dışı bir kodlama varsa veya okunamazsa.

    Example:
        >>> import tempfile, pathlib
        >>> yol = pathlib.Path(tempfile.gettempdir()) / "ornek.wav"
        >>> _ = wav_yaz(yol, [0.0, 0.5, -0.5], 8000)
        >>> dizi, hiz = wav_oku(yol)
        >>> hiz, dizi.shape
        (8000, (3,))
    """
    import wave

    kaynak = Path(yol)
    if not kaynak.exists():
        raise DosyaHatasi(f"'{kaynak}' dosyası bulunamadı.")
    try:
        with wave.open(str(kaynak), "rb") as dosya:
            kanal = dosya.getnchannels()
            genislik = dosya.getsampwidth()
            hiz = dosya.getframerate()
            kare = dosya.readframes(dosya.getnframes())
    except (OSError, EOFError, wave.Error) as exc:
        raise DosyaHatasi(f"'{kaynak}' WAV dosyası okunamadı: {exc}") from exc

    if genislik == 1:
        veri = np.frombuffer(kare, dtype=np.uint8).astype(float)
        veri = (veri - 128.0) / 128.0
    elif genislik == 2:
        veri = np.frombuffer(kare, dtype="<i2").astype(float) / 32768.0
    elif genislik == 4:
        veri = np.frombuffer(kare, dtype="<i4").astype(float) / 2147483648.0
    else:
        raise DosyaHatasi(
            f"Desteklenmeyen WAV örnek genişliği: {genislik * 8} bit."
        )
    if kanal > 1:
        veri = veri[: veri.size - veri.size % kanal].reshape(-1, kanal).mean(axis=1)
    if veri.size == 0:
        raise DosyaHatasi("WAV dosyası hiç örnek içermiyor.")
    return veri, int(hiz)


def wav_yaz(
    yol: str | Path,
    ornekler: Sequence[float] | np.ndarray,
    ornekleme_hizi: int = 8000,
) -> Path:
    """Örnekleri 16-bit mono PCM WAV dosyasına yazar.

    Args:
        yol: Yazılacak dosya.
        ornekler: ``[-1, 1]`` aralığında (veya bu aralığa kırpılacak) değerler.
        ornekleme_hizi: Saniyedeki örnek sayısı (pozitif).

    Returns:
        Yazılan dosyanın yolu.

    Raises:
        DosyaHatasi: Örnekler boş/geçersizse veya dosya yazılamazsa.
    """
    import wave

    dizi = np.asarray(ornekler, dtype=float).ravel()
    if dizi.size == 0:
        raise DosyaHatasi("WAV dosyasına yazılacak örnek yok.")
    if not np.all(np.isfinite(dizi)):
        raise DosyaHatasi("WAV örnekleri NaN/sonsuz içeremez.")
    if isinstance(ornekleme_hizi, bool) or not isinstance(
        ornekleme_hizi, (int, np.integer)
    ):
        raise DosyaHatasi("Örnekleme hızı tamsayı olmalı.")
    if int(ornekleme_hizi) < 1:
        raise DosyaHatasi("Örnekleme hızı pozitif olmalı.")

    hedef = Path(yol)
    veri = np.clip(dizi, -1.0, 1.0)
    pcm = np.round(veri * 32767.0).astype("<i2")
    try:
        with wave.open(str(hedef), "wb") as dosya:
            dosya.setnchannels(1)
            dosya.setsampwidth(2)
            dosya.setframerate(int(ornekleme_hizi))
            dosya.writeframes(pcm.tobytes())
    except OSError as exc:
        raise DosyaHatasi(f"'{hedef}' WAV dosyasına yazılamadı: {exc}") from exc
    return hedef
