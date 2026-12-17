"""Ses (WAV) filtreleme yardımcıları.

Kısa bir mono WAV dosyası, kullanıcı tanımlı bir FIR çekirdeğiyle konvolve
edilerek filtrelenir. Çalma işlemi platforma bağlı olduğundan bu modülün
kapsamında değildir; yalnızca okuma, filtreleme ve kaydetme sunulur.

Modül Tkinter/Matplotlib'den bağımsızdır.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .cekirdek import konvolusyon
from .dosya_io import wav_oku, wav_yaz
from .hatalar import GecersizSinyalHatasi
from .sinyal import Sinyal


def hareketli_ortalama_cekirdegi(uzunluk: int = 5) -> Sinyal:
    """Genliği ``1/uzunluk`` olan dikdörtgen FIR çekirdeği üretir.

    Example:
        >>> hareketli_ortalama_cekirdegi(4).degerler.tolist()
        [0.25, 0.25, 0.25, 0.25]
    """
    if isinstance(uzunluk, bool) or not isinstance(uzunluk, (int, np.integer)):
        raise GecersizSinyalHatasi("Pencere uzunluğu tamsayı olmalı.")
    if int(uzunluk) < 1:
        raise GecersizSinyalHatasi("Pencere uzunluğu en az 1 olmalı.")
    return Sinyal(np.full(int(uzunluk), 1.0 / int(uzunluk)), 0, "ortalama")


def yanki_cekirdegi(gecikme: int = 4, kazanc: float = 0.5) -> Sinyal:
    """``h = δ[n] + kazanc·δ[n-gecikme]`` yankı çekirdeğini üretir.

    Example:
        >>> yanki_cekirdegi(3, 0.5).degerler.tolist()
        [1.0, 0.0, 0.0, 0.5]
    """
    if isinstance(gecikme, bool) or not isinstance(gecikme, (int, np.integer)):
        raise GecersizSinyalHatasi("Yankı gecikmesi tamsayı olmalı.")
    if int(gecikme) < 0:
        raise GecersizSinyalHatasi("Yankı gecikmesi negatif olamaz.")
    if not np.isfinite(kazanc):
        raise GecersizSinyalHatasi("Yankı kazancı sonlu olmalı.")
    dizi = np.zeros(int(gecikme) + 1)
    dizi[0] = 1.0
    dizi[-1] += float(kazanc)
    return Sinyal(dizi, 0, "yanki")


def fir_filtrele(ornekler: np.ndarray, h: Sinyal) -> Sinyal:
    """Örnekleri verilen FIR çekirdeğiyle konvolve eder.

    Args:
        ornekler: ``[-1, 1]`` aralığında ses örnekleri.
        h: FIR dürtü yanıtı.

    Returns:
        Tam konvolüsyon çıktısı; uzunluk ``len(ornekler) + len(h) - 1``.

    Raises:
        GecersizSinyalHatasi: Örnekler boş/geçersizse veya ``h`` Sinyal değilse.
    """
    dizi = np.asarray(ornekler, dtype=float)
    if dizi.ndim != 1 or dizi.size == 0:
        raise GecersizSinyalHatasi("Ses örnekleri boş olmayan 1B dizi olmalı.")
    if not np.all(np.isfinite(dizi)):
        raise GecersizSinyalHatasi("Ses örnekleri NaN/sonsuz içeremez.")
    if not isinstance(h, Sinyal):
        raise GecersizSinyalHatasi("FIR çekirdeği Sinyal olmalı.")
    return konvolusyon(Sinyal(dizi, 0, "ses"), h, "otomatik")


def wav_filtrele(
    girdi: str | Path,
    cikti: str | Path,
    h: Sinyal,
) -> tuple[int, int]:
    """Bir WAV dosyasını FIR çekirdeğiyle filtreleyip yeni WAV yazar.

    Args:
        girdi: Kaynak WAV dosyası.
        cikti: Yazılacak WAV dosyası.
        h: FIR dürtü yanıtı.

    Returns:
        ``(giris_ornek_sayisi, cikis_ornek_sayisi)`` çifti.

    Raises:
        DosyaHatasi: Okuma/yazma başarısızsa.
        GecersizSinyalHatasi: Çekirdek geçersizse.
    """
    ornekler, hiz = wav_oku(girdi)
    y = fir_filtrele(ornekler, h)
    wav_yaz(cikti, y.degerler, hiz)
    return int(ornekler.size), int(y.uzunluk)
