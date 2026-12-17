"""Serbest metinden ayrık zamanlı sinyal ayrıştırma.

Desteklenen biçimler:
    * Virgül, noktalı virgül, boşluk ve satır sonu ayırıcıları.
    * Ondalık nokta (``1.5``) ve ondalık virgül (``1,5``).
    * Kesirler (``1/3``), bilimsel gösterim (``1e-3``), karmaşık sayılar
      (``1+2j``).
    * Ders kitaplarındaki orijin işareti: ``{1, 2, [3], 4}`` → ``n=0``
      konumu köşeli parantezle belirtilir; başlangıç indeksi otomatik
      hesaplanır (burada ``-2``).

Ondalık virgül kuralı (belirsizlik çözümü):
    Virgül, yalnızca iki rakam arasında **ve** metinde bağımsız bir ayırıcı
    (noktalı virgül veya virgüle bitişik olmayan boşluk/satır sonu)
    varsa ondalık ayırıcı sayılır. Aksi halde liste ayırıcısıdır. Örnekler:

    * ``"1,5; 2,5"`` → ``[1.5, 2.5]`` (noktalı virgül bağımsız ayırıcı)
    * ``"1,5 2,5"`` → ``[1.5, 2.5]`` (aradaki boşluk bağımsız ayırıcı)
    * ``"1,5"`` → ``[1, 5]`` (bağımsız ayırıcı yok; virgül listedir)
    * ``"1, 2, 3"`` → ``[1, 2, 3]`` (boşluk virgüle bitişik)
    * ``"1,2,3 ,4"`` → ``[1, 2, 3, 4]`` (boşluk virgüle bitişik)

Word/PDF'ten yapıştırılan tipografik eksi işaretleri (``−``, ``–``) normal
eksiye çevrilir.
"""

from __future__ import annotations

import math
import re

import numpy as np

from .hatalar import GirdiAyristirmaHatasi
from .sinyal import Sinyal
from .yardimci import MAKS_GIRIS_UZUNLUGU, MAKS_SINYAL_UZUNLUGU

MAKS_METIN_UZUNLUGU = MAKS_GIRIS_UZUNLUGU
MAKS_ORNEK_SAYISI = MAKS_SINYAL_UZUNLUGU

_KESIR_DESENI = re.compile(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))/([+-]?(?:\d+(?:\.\d*)?|\.\d+))")
_ORIJIN_DESENI = re.compile(r"\[([^\[\]]*)\]")
_ONDALIK_VIRGUL_DESENI = re.compile(r"(?<=\d),(?=\d)")
_AYIRAC_DESENI = re.compile(r"[,;\s]+")
_BAGIMSIZ_BOSLUK_DESENI = re.compile(r"(?<![,\s])\s+(?![,\s])")
_COKLU_VIRGUL_DESENI = re.compile(r"\d,\d+,\d")
_TIPOGRAFIK_EKSI = str.maketrans({"\u2212": "-", "\u2013": "-"})


def _virgul_ondalik_mi(metin: str) -> bool:
    """Virgülün ondalık ayırıcı olarak yorumlanıp yorumlanmayacağını belirler."""
    if _ONDALIK_VIRGUL_DESENI.search(metin) is None:
        return False
    return ";" in metin or _BAGIMSIZ_BOSLUK_DESENI.search(metin) is not None


def _belirtecleyici(metin: str, virgul_ondalik: bool) -> list[str]:
    """Metni sayı belirteçlerine ayırır."""
    if virgul_ondalik:
        metin = _ONDALIK_VIRGUL_DESENI.sub(".", metin)
    return [parca for parca in _AYIRAC_DESENI.split(metin.strip()) if parca]


def _sayi_coz(belirtec: str, konum: int) -> float | complex:
    """Tek bir belirteci sayıya çevirir; hata mesajı konum içerir."""
    metin = belirtec.strip()
    if not metin:
        raise GirdiAyristirmaHatasi(f"{konum}. değer boş.")

    if metin.endswith(("j", "J")):
        try:
            deger = complex(metin)
        except ValueError as exc:
            raise GirdiAyristirmaHatasi(
                f"{konum}. değer '{belirtec}' karmaşık sayıya çevrilemedi."
            ) from exc
        if not (math.isfinite(deger.real) and math.isfinite(deger.imag)):
            raise GirdiAyristirmaHatasi(f"{konum}. değer sonlu değil: '{belirtec}'.")
        return deger

    kesir = _KESIR_DESENI.fullmatch(metin)
    if kesir is not None:
        pay = float(kesir.group(1))
        payda = float(kesir.group(2))
        if payda == 0.0:
            raise GirdiAyristirmaHatasi(f"{konum}. değerde sıfıra bölme: '{belirtec}'.")
        return pay / payda

    if "/" in metin:
        raise GirdiAyristirmaHatasi(
            f"{konum}. değer geçerli bir kesir değil: '{belirtec}'."
        )

    try:
        deger = float(metin)
    except ValueError as exc:
        raise GirdiAyristirmaHatasi(
            f"{konum}. değer '{belirtec}' sayıya çevrilemedi."
        ) from exc
    if not math.isfinite(deger):
        raise GirdiAyristirmaHatasi(f"{konum}. değer sonlu değil: '{belirtec}'.")
    return deger


def sayi_listesi_ayristir(
    metin: str,
    baslangic: int = 0,
    maks_uzunluk: int = MAKS_ORNEK_SAYISI,
) -> tuple[np.ndarray, int]:
    """Serbest metni sayı dizisine ve başlangıç indeksine çevirir.

    Args:
        metin: Kullanıcının girdiği sayı listesi.
        baslangic: Orijin işareti yoksa kullanılacak başlangıç indeksi.
        maks_uzunluk: İzin verilen en fazla örnek sayısı.

    Returns:
        ``(degerler, baslangic)`` çifti. ``degerler`` gerçek ya da karmaşık
        ``float64``/``complex128`` dizisidir.

    Raises:
        GirdiAyristirmaHatasi: Giriş boş, sayıya çevrilemeyen belirteç var,
            köşeli parantezler dengesiz veya uzunluk sınırı aşılmışsa.

    Example:
        >>> dizi, bas = sayi_listesi_ayristir("{1, 2, [3], 4}")
        >>> dizi.tolist(), bas
        ([1.0, 2.0, 3.0, 4.0], -2)
        >>> sayi_listesi_ayristir("1/3, 1e-3")[0].round(4).tolist()
        [0.3333, 0.001]
    """
    if not isinstance(metin, str):
        raise GirdiAyristirmaHatasi("Giriş metin olmalı.")
    if isinstance(baslangic, bool) or not isinstance(baslangic, (int, np.integer)):
        raise GirdiAyristirmaHatasi("Başlangıç indeksi tamsayı olmalı.")
    if maks_uzunluk < 1:
        raise GirdiAyristirmaHatasi("Maksimum uzunluk pozitif olmalı.")

    temiz = metin.strip().translate(_TIPOGRAFIK_EKSI)
    if not temiz:
        raise GirdiAyristirmaHatasi(
            "Giriş boş. Örnek: '1, 2, 3' veya '{1, 2, [3], 4}'."
        )
    if len(temiz) > MAKS_METIN_UZUNLUGU:
        raise GirdiAyristirmaHatasi(
            f"Giriş çok uzun ({len(temiz)} > {MAKS_METIN_UZUNLUGU} karakter)."
        )

    if temiz.startswith("{") or temiz.endswith("}"):
        if not (temiz.startswith("{") and temiz.endswith("}")):
            raise GirdiAyristirmaHatasi("Süslü parantezler dengesiz.")
        temiz = temiz[1:-1].strip()
        if not temiz:
            raise GirdiAyristirmaHatasi("Süslü parantezler arası boş.")

    virgul_ondalik = _virgul_ondalik_mi(temiz)
    if virgul_ondalik and _COKLU_VIRGUL_DESENI.search(temiz):
        raise GirdiAyristirmaHatasi(
            "Virgül hem ondalık hem liste ayırıcısı gibi kullanılmış. Değerleri "
            "tek tür ayırıcıyla yazın; örnek: '1, 2, 3' veya '1,5; 2,5'."
        )

    orijin_metni: str | None = None
    if "[" in temiz or "]" in temiz:
        if temiz.count("[") != 1 or temiz.count("]") != 1:
            raise GirdiAyristirmaHatasi(
                "Orijin işareti için tek bir '[...]' çifti kullanılmalı."
            )
        eslesme = _ORIJIN_DESENI.search(temiz)
        if eslesme is None:
            raise GirdiAyristirmaHatasi("Köşeli parantezler dengesiz.")
        orijin_metni = eslesme.group(1).strip()
        if not orijin_metni:
            raise GirdiAyristirmaHatasi("Orijin işaretinin içi boş: '[]'.")
        if len(_belirtecleyici(orijin_metni, virgul_ondalik)) > 1:
            raise GirdiAyristirmaHatasi(
                "Köşeli parantez yalnızca n=0 örneğini işaretler: '1, [2], 3'. "
                "Listeyi parantezsiz yazın."
            )
        if virgul_ondalik:
            orijin_metni = _ONDALIK_VIRGUL_DESENI.sub(".", orijin_metni)
        temiz = f"{temiz[: eslesme.start()]} ORIJIN {temiz[eslesme.end():]}"

    belirtecler = _belirtecleyici(temiz, virgul_ondalik)
    if not belirtecler:
        raise GirdiAyristirmaHatasi("Girişte sayı bulunamadı.")

    orijin_konumu: int | None = None
    if orijin_metni is not None:
        if belirtecler.count("ORIJIN") != 1:
            raise GirdiAyristirmaHatasi("Orijin işareti birden fazla kez kullanılamaz.")
        orijin_konumu = belirtecler.index("ORIJIN")

    if len(belirtecler) > maks_uzunluk:
        raise GirdiAyristirmaHatasi(
            f"Örnek sayısı sınırı aşıldı ({len(belirtecler)} > {maks_uzunluk})."
        )

    degerler: list[float | complex] = []
    karmasik = False
    for sira, belirtec in enumerate(belirtecler, start=1):
        if belirtec == "ORIJIN":
            if orijin_metni is None:  # pragma: no cover - savunma amaçlı
                raise GirdiAyristirmaHatasi("Beklenmeyen orijin işareti.")
            deger = _sayi_coz(orijin_metni, sira)
        else:
            deger = _sayi_coz(belirtec, sira)
        karmasik = karmasik or isinstance(deger, complex)
        degerler.append(deger)

    dizi = np.array(degerler, dtype=np.complex128 if karmasik else np.float64)
    if not np.all(np.isfinite(dizi)):  # pragma: no cover - _sayi_coz zaten denetler
        raise GirdiAyristirmaHatasi("Giriş NaN veya sonsuz değer içeriyor.")

    sonuc_baslangic = -orijin_konumu if orijin_konumu is not None else int(baslangic)
    return dizi, sonuc_baslangic


def metinden_sinyal(
    metin: str,
    baslangic: int = 0,
    ad: str = "sinyal",
    maks_uzunluk: int = MAKS_ORNEK_SAYISI,
) -> Sinyal:
    """Serbest metni doğrudan :class:`Sinyal` nesnesine dönüştürür.

    Example:
        >>> metinden_sinyal("1, 2, 3", baslangic=-1).indisler.tolist()
        [-1, 0, 1]
    """
    dizi, bas = sayi_listesi_ayristir(metin, baslangic, maks_uzunluk)
    return Sinyal(dizi, bas, ad)
