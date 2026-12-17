"""Arayüzün gerçek ekran görüntülerini alır.

Altı ana sekme için ayrı PNG üretir. Çalıştırmak için::

    python -m rapor_uretici.ekran_goruntusu

Görüntü alınamayan ortamlarda (başsız CI) betik anlaşılır bir hata verir;
rapor üretici bu durumda mevcut görüntüleri kullanır veya temsili şekil
olduğunu açıkça belirtir.
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "ornek_ciktilar" / "rapor"


def _pencere_tutamaci(uygulama: object) -> int:
    import ctypes

    kok = uygulama.kok  # type: ignore[attr-defined]
    hwnd = int(kok.winfo_id())
    ebeveyn = ctypes.windll.user32.GetParent(hwnd)  # type: ignore[attr-defined]
    return int(ebeveyn or hwnd)


def _windows_goruntusu(hwnd: int) -> Any:
    """Pencerenin kendi içeriğini ``PrintWindow`` ile bir PIL görüntüsüne çizer.

    Ekranı kopyalamak yerine pencere kendi bitmap'ine çizdirilir; böylece
    üstüne düşen bildirimler veya başka pencereler görüntüye karışmaz.
    """
    import ctypes
    from ctypes import wintypes

    from PIL import Image

    user32 = ctypes.WinDLL("user32")  # type: ignore[attr-defined]
    gdi32 = ctypes.WinDLL("gdi32")  # type: ignore[attr-defined]
    dwmapi = ctypes.WinDLL("dwmapi")  # type: ignore[attr-defined]
    tutamac = ctypes.c_void_p
    user32.GetWindowDC.restype = tutamac
    user32.GetWindowDC.argtypes = [tutamac]
    user32.ReleaseDC.argtypes = [tutamac, tutamac]
    user32.PrintWindow.argtypes = [tutamac, tutamac, wintypes.UINT]
    user32.GetWindowRect.argtypes = [tutamac, ctypes.POINTER(wintypes.RECT)]
    gdi32.CreateCompatibleDC.restype = tutamac
    gdi32.CreateCompatibleDC.argtypes = [tutamac]
    gdi32.CreateCompatibleBitmap.restype = tutamac
    gdi32.CreateCompatibleBitmap.argtypes = [tutamac, ctypes.c_int, ctypes.c_int]
    gdi32.SelectObject.restype = tutamac
    gdi32.SelectObject.argtypes = [tutamac, tutamac]
    gdi32.DeleteObject.argtypes = [tutamac]
    gdi32.DeleteDC.argtypes = [tutamac]
    gdi32.GetDIBits.argtypes = [
        tutamac, tutamac, wintypes.UINT, wintypes.UINT, ctypes.c_void_p,
        ctypes.c_void_p, wintypes.UINT,
    ]

    pencere = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(pencere))
    genislik = pencere.right - pencere.left
    yukseklik = pencere.bottom - pencere.top

    # Windows 10/11'de GetWindowRect görünmez kenarlıkları da içerir;
    # DWMWA_EXTENDED_FRAME_BOUNDS (9) görünen sınırı verir.
    gorunen = wintypes.RECT()
    if dwmapi.DwmGetWindowAttribute(
        tutamac(hwnd), wintypes.DWORD(9), ctypes.byref(gorunen), ctypes.sizeof(gorunen)
    ) != 0:
        gorunen = pencere

    pencere_dc = user32.GetWindowDC(hwnd)
    bellek_dc = gdi32.CreateCompatibleDC(pencere_dc)
    bitmap = gdi32.CreateCompatibleBitmap(pencere_dc, genislik, yukseklik)
    eski = gdi32.SelectObject(bellek_dc, bitmap)
    try:
        # PW_RENDERFULLCONTENT (2): donanım hızlandırmalı içerik de çizilir.
        if not user32.PrintWindow(hwnd, bellek_dc, 2):
            raise RuntimeError("PrintWindow başarısız oldu.")

        class _BilgiBasligi(ctypes.Structure):
            _fields_ = [
                ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD),
            ]

        baslik = _BilgiBasligi()
        baslik.biSize = ctypes.sizeof(baslik)
        baslik.biWidth = genislik
        baslik.biHeight = -yukseklik  # yukarıdan aşağı satır sırası
        baslik.biPlanes = 1
        baslik.biBitCount = 32
        tampon = ctypes.create_string_buffer(genislik * yukseklik * 4)
        gdi32.SelectObject(bellek_dc, eski)
        if not gdi32.GetDIBits(
            bellek_dc, bitmap, 0, yukseklik, tampon, ctypes.byref(baslik), 0
        ):
            raise RuntimeError("GetDIBits başarısız oldu.")
    finally:
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(bellek_dc)
        user32.ReleaseDC(hwnd, pencere_dc)

    goruntu = Image.frombuffer(
        "RGB", (genislik, yukseklik), tampon.raw, "raw", "BGRX", 0, 1
    )
    return goruntu.crop(
        (
            gorunen.left - pencere.left,
            gorunen.top - pencere.top,
            gorunen.right - pencere.left,
            gorunen.bottom - pencere.top,
        )
    )


def _bekle(uygulama: object, saniye: float = 0.5) -> None:
    kok = uygulama.kok  # type: ignore[attr-defined]
    bitis = time.time() + saniye
    while time.time() < bitis:
        kok.update()
        time.sleep(0.04)


def _yakala(uygulama: object, ad: str) -> Path:
    _bekle(uygulama)
    CIKTI.mkdir(parents=True, exist_ok=True)
    hedef = CIKTI / ad
    if os.name == "nt":
        _windows_goruntusu(_pencere_tutamaci(uygulama)).save(hedef)
        return hedef

    import mss
    import mss.tools

    kok = uygulama.kok  # type: ignore[attr-defined]
    bolge = {
        "left": kok.winfo_rootx(),
        "top": kok.winfo_rooty(),
        "width": kok.winfo_width(),
        "height": kok.winfo_height(),
    }
    ekran_sinifi = getattr(mss, "MSS", mss.mss)
    with ekran_sinifi() as ekran:
        goruntu = ekran.grab(bolge)
        mss.tools.to_png(goruntu.rgb, goruntu.size, output=str(hedef))
    return hedef


def _hazirla(uygulama: object) -> None:
    """Her sekmede anlamlı bir görünüm oluşturur."""
    pencere = uygulama  # type: ignore[assignment]
    sekme = pencere.sekme  # type: ignore[attr-defined]
    sekme.ornek_yukle("Sinüs * Hareketli ortalama")
    sekme.hesapla_senkron()

    pencere.defter.select(pencere.animasyon)  # type: ignore[attr-defined]
    pencere.animasyon.yenile()  # type: ignore[attr-defined]
    pencere.animasyon.n_ye_git(6)  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.ozellikler)  # type: ignore[attr-defined]
    pencere.ozellikler.g_metni.set("0.3, -1.2, 0.7")  # type: ignore[attr-defined]
    pencere.ozellikler.g_baslangic.set("0")  # type: ignore[attr-defined]
    pencere.ozellikler.dogrula()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.lti)  # type: ignore[attr-defined]
    pencere.lti.yenile()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.karsilastirma)  # type: ignore[attr-defined]
    pencere.karsilastirma.matris_hesapla()  # type: ignore[attr-defined]
    pencere.karsilastirma.olcum_senkron(  # type: ignore[attr-defined]
        [16, 32, 64, 128, 256, 512], tekrar=3
    )
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.ek_araclar)  # type: ignore[attr-defined]
    pencere.ek_araclar.defter.select(pencere.ek_araclar.bloklu)  # type: ignore[attr-defined]
    pencere.ek_araclar.bloklu._blok.set("4")  # type: ignore[attr-defined]
    pencere.ek_araclar.bloklu._calistir()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)


def uret() -> dict[str, Path]:
    """Altı sekmenin ekran görüntüsünü üretir."""
    if os.name != "nt":
        try:
            import mss  # noqa: F401
            import mss.tools  # noqa: F401
        except ImportError as exc:  # pragma: no cover - ortam bağımlı
            raise RuntimeError("Ekran görüntüsü için 'mss' paketi gerekli.") from exc

    from arayuz.ana_pencere import AnaPencere

    if os.name == "nt":
        # Ölçekli ekranlarda (ör. %125) görüntünün bulanık olmaması ve
        # pencere ölçülerinin fiziksel piksel olarak okunması için süreç,
        # pencere açılmadan önce DPI farkında yapılır.
        import ctypes

        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # type: ignore[attr-defined]
        except OSError:  # pragma: no cover - eski Windows
            ctypes.windll.user32.SetProcessDPIAware()  # type: ignore[attr-defined]

    ayar = Path(tempfile.gettempdir()) / "konvolusyon_rapor_ayar.json"
    uygulama = AnaPencere(ayar_yolu=ayar)
    sonuclar: dict[str, Path] = {}
    try:
        # Ölçekli ekranlarda (ör. %125) yazılar büyüdüğü için pencere de aynı
        # oranda büyütülür; böylece düzen 1280x760'lık görünümle aynı kalır.
        olcek = max(1.0, float(uygulama.kok.winfo_fpixels("1i")) / 96.0)
        uygulama.kok.geometry(f"{round(1280 * olcek)}x{round(760 * olcek)}+20+20")
        uygulama.kok.attributes("-topmost", True)
        uygulama.kok.deiconify()
        uygulama.kok.lift()
        uygulama.kok.focus_force()
        _bekle(uygulama, 0.8)
        _hazirla(uygulama)

        for anahtar, sekme, ad in (
            ("konvolusyon", uygulama.sekme, "ekran_1_konvolusyon.png"),
            ("animasyon", uygulama.animasyon, "ekran_2_animasyon.png"),
            ("ozellikler", uygulama.ozellikler, "ekran_3_ozellikler.png"),
            ("lti", uygulama.lti, "ekran_4_lti.png"),
            ("karsilastirma", uygulama.karsilastirma, "ekran_5_karsilastirma.png"),
            ("ek_araclar", uygulama.ek_araclar, "ekran_6_ek_araclar.png"),
        ):
            uygulama.defter.select(sekme)
            _bekle(uygulama, 0.5)
            sonuclar[anahtar] = _yakala(uygulama, ad)
        return sonuclar
    finally:
        uygulama.kapat()


def main() -> int:
    """Betik giriş noktası."""
    try:
        sonuclar = uret()
    except Exception as exc:  # pragma: no cover - görüntü ortamına bağlı
        sys.stderr.write(f"Ekran görüntüsü alınamadı: {exc}\n")
        return 1
    for anahtar, yol in sonuclar.items():
        print(f"{anahtar}: {yol.relative_to(KOK)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
