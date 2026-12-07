"""Konvolüsyon Laboratuvarı giriş noktası.

Kullanım::

    python main.py
"""

from __future__ import annotations

import sys


def main() -> int:
    """Arayüzü başlatır; Tk bulunamazsa anlaşılır bir hata döndürür."""
    try:
        from arayuz.ana_pencere import uygulama_calistir
    except ImportError as exc:  # pragma: no cover - ortam eksikliği
        sys.stderr.write(
            "Arayüz başlatılamadı. Tkinter ve Matplotlib kurulu mu?\n"
            f"Ayrıntı: {exc}\n"
        )
        return 1
    uygulama_calistir()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
