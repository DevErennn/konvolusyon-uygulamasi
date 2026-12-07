"""Günlükleme yardımcıları testleri."""

from __future__ import annotations

import logging
from pathlib import Path

from konvolusyon.yardimci import gunluk_ayarla


def _temizle(gunluk: logging.Logger) -> None:
    for islec in list(gunluk.handlers):
        islec.close()
        gunluk.removeHandler(islec)


def test_dosyaya_gunluk_yazilir(tmp_path: Path) -> None:
    yol = tmp_path / "alt" / "konvolusyon.log"
    gunluk = gunluk_ayarla(yol, seviye=logging.INFO)
    try:
        gunluk.info("deneme kaydı")
        for islec in gunluk.handlers:
            islec.flush()
        metin = yol.read_text(encoding="utf-8")
        assert "deneme kaydı" in metin
        assert "INFO" in metin
    finally:
        _temizle(gunluk)


def test_dosyasiz_gunluk() -> None:
    gunluk = gunluk_ayarla(dosya=None, seviye=logging.DEBUG)
    try:
        assert gunluk.level == logging.DEBUG
        assert any(isinstance(h, logging.StreamHandler) for h in gunluk.handlers)
    finally:
        _temizle(gunluk)
