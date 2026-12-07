"""Tkinter tabanlı arayüz katmanı.

Alt modüller doğrudan içe aktarılabilir; paket kökü ağır (Matplotlib)
bağımlılıkları yalnızca gerektiğinde yükler.
"""

from __future__ import annotations

from typing import Any

__all__ = ["AnaPencere", "uygulama_calistir"]


def __getattr__(ad: str) -> Any:
    """Ağır arayüz modüllerini yalnızca istendiğinde yükler."""
    if ad in __all__:
        from .ana_pencere import AnaPencere, uygulama_calistir

        return {"AnaPencere": AnaPencere, "uygulama_calistir": uygulama_calistir}[ad]
    raise AttributeError(f"'{__name__}' modülünde '{ad}' yok.")
