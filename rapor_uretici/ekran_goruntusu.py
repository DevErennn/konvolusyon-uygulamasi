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

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "ornek_ciktilar" / "rapor"


def _pencere_dikdortgeni(uygulama: object) -> tuple[int, int, int, int]:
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


def _bekle(uygulama: object, saniye: float = 0.5) -> None:
    kok = uygulama.kok  # type: ignore[attr-defined]
    bitis = time.time() + saniye
    while time.time() < bitis:
        kok.update()
        time.sleep(0.04)


def _yakala(uygulama: object, ad: str) -> Path:
    import mss
    import mss.tools

    _bekle(uygulama)
    sol, ust, genislik, yukseklik = _pencere_dikdortgeni(uygulama)
    CIKTI.mkdir(parents=True, exist_ok=True)
    hedef = CIKTI / ad
    ekran_sinifi = getattr(mss, "MSS", mss.mss)
    with ekran_sinifi() as ekran:
        goruntu = ekran.grab(
            {"left": sol, "top": ust, "width": genislik, "height": yukseklik}
        )
        mss.tools.to_png(goruntu.rgb, goruntu.size, output=str(hedef))
    return hedef


def _hazirla(uygulama: object) -> None:
    """Her sekmede anlamlı bir görünüm oluşturur."""
    pencere = uygulama  # type: ignore[assignment]
    sekme = pencere.sekme  # type: ignore[attr-defined]
    sekme.ornek_yukle("Dikdörtgen * Dikdörtgen")
    sekme.hesapla_senkron()

    pencere.defter.select(pencere.animasyon)  # type: ignore[attr-defined]
    pencere.animasyon.yenile()  # type: ignore[attr-defined]
    pencere.animasyon.n_ye_git(2)  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.ozellikler)  # type: ignore[attr-defined]
    pencere.ozellikler.g_metni.set("1, 1, 1")  # type: ignore[attr-defined]
    pencere.ozellikler.g_baslangic.set("0")  # type: ignore[attr-defined]
    pencere.ozellikler.dogrula()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.lti)  # type: ignore[attr-defined]
    pencere.lti.yenile()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.karsilastirma)  # type: ignore[attr-defined]
    pencere.karsilastirma.matris_hesapla()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)

    pencere.defter.select(pencere.ek_araclar)  # type: ignore[attr-defined]
    pencere.ek_araclar.defter.select(pencere.ek_araclar.bloklu)  # type: ignore[attr-defined]
    pencere.ek_araclar.bloklu._calistir()  # type: ignore[attr-defined]
    _bekle(pencere, 0.3)


def uret() -> dict[str, Path]:
    """Altı sekmenin ekran görüntüsünü üretir."""
    try:
        import mss  # noqa: F401
        import mss.tools  # noqa: F401
    except ImportError as exc:  # pragma: no cover - ortam bağımlı
        raise RuntimeError("Ekran görüntüsü için 'mss' paketi gerekli.") from exc

    from arayuz.ana_pencere import AnaPencere

    ayar = Path(tempfile.gettempdir()) / "konvolusyon_rapor_ayar.json"
    uygulama = AnaPencere(ayar_yolu=ayar)
    sonuclar: dict[str, Path] = {}
    try:
        uygulama.kok.geometry("1280x760+20+20")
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
