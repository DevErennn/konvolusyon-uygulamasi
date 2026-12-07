"""Arayüzün gerçek ekran görüntüsünü alır (rapor kanıtı).

Çalıştırmak için::

    python ornek_ciktilar/arayuz_ekran_goruntusu.py

Görüntü ``ornek_ciktilar/ekran_konvolusyon.png`` dosyasına yazılır. Ekran
görüntüsü alamayan (başsız) ortamlarda betik anlaşılır bir hata verir.
"""

from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))


def _pencere_dikdortgeni(uygulama: object) -> tuple[int, int, int, int]:
    """Pencere çerçevesi dahil ekran dikdörtgenini döndürür."""
    import os

    kok = uygulama.kok  # type: ignore[attr-defined]
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        hwnd = kok.winfo_id()
        ebeveyn = ctypes.windll.user32.GetParent(hwnd)  # type: ignore[attr-defined]
        hedef = ebeveyn or hwnd
        dikdortgen = wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(  # type: ignore[attr-defined]
            hedef, ctypes.byref(dikdortgen)
        )
        return (
            dikdortgen.left,
            dikdortgen.top,
            dikdortgen.right - dikdortgen.left,
            dikdortgen.bottom - dikdortgen.top,
        )
    return (
        kok.winfo_rootx(),
        kok.winfo_rooty(),
        kok.winfo_width(),
        kok.winfo_height(),
    )


def main() -> int:
    try:
        import mss
        import mss.tools
    except ImportError:
        sys.stderr.write("Ekran görüntüsü için 'mss' paketi gerekli.\n")
        return 1

    from arayuz.ana_pencere import AnaPencere

    ayar = Path(tempfile.gettempdir()) / "konvolusyon_ekran_ayar.json"
    uygulama = AnaPencere(ayar_yolu=ayar)
    try:
        uygulama.sekme.ornek_yukle("Dikdörtgen * Dikdörtgen")
        uygulama.sekme.hesapla_senkron()
        uygulama.kok.geometry("+30+30")
        uygulama.kok.attributes("-topmost", True)
        uygulama.kok.deiconify()
        uygulama.kok.lift()
        uygulama.kok.focus_force()
        for _ in range(12):
            uygulama.kok.update()
            time.sleep(0.12)
        sol, ust, genislik, yukseklik = _pencere_dikdortgeni(uygulama)
        hedef = KOK / "ornek_ciktilar" / "ekran_konvolusyon.png"
        ekran_sinifi = getattr(mss, "MSS", mss.mss)
        with ekran_sinifi() as ekran:
            goruntu = ekran.grab(
                {
                    "left": sol,
                    "top": ust,
                    "width": genislik,
                    "height": yukseklik,
                }
            )
            mss.tools.to_png(goruntu.rgb, goruntu.size, output=str(hedef))
        sys.stdout.write(f"Ekran görüntüsü kaydedildi: {hedef}\n")
        return 0
    finally:
        uygulama.kapat()


if __name__ == "__main__":
    raise SystemExit(main())
