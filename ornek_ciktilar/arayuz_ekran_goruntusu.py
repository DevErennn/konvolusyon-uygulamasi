"""Arayüzün gerçek ekran görüntüsünü alır (rapor kanıtı).

Çalıştırmak için::

    python ornek_ciktilar/arayuz_ekran_goruntusu.py

Görüntü ``ornek_ciktilar/ekran_konvolusyon.png`` dosyasına yazılır. Yakalama,
rapor üreticinin kullandığı yöntemle yapılır: Windows'ta pencere kendi
içeriğini çizer; böylece masaüstü, bildirimler veya üstteki başka pencereler
görüntüye karışmaz. Ekran görüntüsü alamayan (başsız) ortamlarda betik
anlaşılır bir hata verir.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))


def main() -> int:
    from rapor_uretici import ekran_goruntusu as eg

    if os.name == "nt":
        import ctypes

        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # type: ignore[attr-defined]
        except OSError:  # pragma: no cover - eski Windows
            ctypes.windll.user32.SetProcessDPIAware()  # type: ignore[attr-defined]

    from arayuz.ana_pencere import AnaPencere

    ayar = Path(tempfile.gettempdir()) / "konvolusyon_ekran_ayar.json"
    uygulama = AnaPencere(ayar_yolu=ayar)
    try:
        olcek = max(1.0, float(uygulama.kok.winfo_fpixels("1i")) / 96.0)
        uygulama.kok.geometry(f"{round(1200 * olcek)}x{round(740 * olcek)}+30+30")
        uygulama.kok.deiconify()
        uygulama.sekme.ornek_yukle("Sinüs * Hareketli ortalama")
        uygulama.sekme.hesapla_senkron()
        eg._bekle(uygulama, 0.8)
        eg.CIKTI = KOK / "ornek_ciktilar"
        hedef = eg._yakala(uygulama, "ekran_konvolusyon.png")
        sys.stdout.write(f"Ekran görüntüsü kaydedildi: {hedef}\n")
        return 0
    except Exception as exc:  # pragma: no cover - görüntü ortamına bağlı
        sys.stderr.write(f"Ekran görüntüsü alınamadı: {exc}\n")
        return 1
    finally:
        uygulama.kapat()


if __name__ == "__main__":
    raise SystemExit(main())
