"""Kullanıcı ayarlarının (tema, yöntem, son dizin) kalıcı saklanması.

Ayarlar kullanıcı ev dizinindeki ``.konvolusyon_lab/ayarlar.json`` dosyasında
tutulur. Dosya bozuksa veya okunamıyorsa sessizce varsayılanlara dönülür;
böylece ayar hatası uygulamayı açılmaz hale getirmez.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .metinler import METINLER

VARSAYILAN_AYARLAR: dict[str, Any] = {
    "tema": "acik",
    "yazi_boyutu": 10,
    "yontem": "otomatik",
    "son_dizin": "",
}


def varsayilan_yol() -> Path:
    """Ayarlar dosyasının varsayılan konumunu döndürür."""
    return Path.home() / ".konvolusyon_lab" / "ayarlar.json"


def ayarlari_yukle(yol: str | Path | None = None) -> dict[str, Any]:
    """Ayarları okur; eksik/bozuk alanları varsayılanlarla tamamlar."""
    hedef = Path(yol) if yol is not None else varsayilan_yol()
    ayarlar = dict(VARSAYILAN_AYARLAR)
    try:
        veri = json.loads(hedef.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ayarlar
    if not isinstance(veri, dict):
        return ayarlar
    for anahtar, varsayilan in VARSAYILAN_AYARLAR.items():
        deger = veri.get(anahtar, varsayilan)
        if isinstance(varsayilan, int) and not isinstance(varsayilan, bool):
            if isinstance(deger, bool) or not isinstance(deger, int):
                deger = varsayilan
        elif isinstance(varsayilan, str) and not isinstance(deger, str):
            deger = varsayilan
        ayarlar[anahtar] = deger
    return ayarlar


def ayarlari_kaydet(ayarlar: dict[str, Any], yol: str | Path | None = None) -> None:
    """Ayarları diske yazar; yazma hatası sessizce yutulur."""
    hedef = Path(yol) if yol is not None else varsayilan_yol()
    try:
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(
            json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except OSError:
        return


def yardim_metni() -> str:
    """Kullanım kılavuzu metnini döndürür."""
    return METINLER["yardim_metni"]
