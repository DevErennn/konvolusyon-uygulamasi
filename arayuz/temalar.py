"""Açık/koyu tema ve yazı boyutu yönetimi.

Renk paletleri renk körü dostu olacak biçimde seçilmiştir; x, h ve y
grafikleri hem renk hem işaretçi biçimiyle ayrılır. Tk temaları ``clam``
tabanlıdır; böylece Windows/macOS/Linux'ta tutarlı görünür.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any

TEMALAR: dict[str, dict[str, str]] = {
    "acik": {
        "arka": "#f4f5f7",
        "panel": "#ffffff",
        "on": "#1b1b1b",
        "soluk": "#5a5a5a",
        "vurgu": "#0d47a1",
        "vurgu_on": "#ffffff",
        "sinir": "#c9ccd1",
        "izgara": "#d6d9de",
        "x": "#b3261e",
        "h": "#1b6e2f",
        "y": "#0d47a1",
        "hata": "#b3261e",
        "secim": "#d7e3f7",
    },
    "koyu": {
        "arka": "#1e1f22",
        "panel": "#2b2d31",
        "on": "#ececec",
        "soluk": "#b0b0b0",
        "vurgu": "#64b5f6",
        "vurgu_on": "#0b0b0b",
        "sinir": "#45484d",
        "izgara": "#3a3d42",
        "x": "#ef9a9a",
        "h": "#a5d6a7",
        "y": "#90caf9",
        "hata": "#ef9a9a",
        "secim": "#3a4a63",
    },
}

VARSAYILAN_TEMA = "acik"
VARSAYILAN_YAZI_BOYUTU = 10
MIN_YAZI_BOYUTU = 8
MAKS_YAZI_BOYUTU = 16


def palet(tema: str) -> dict[str, str]:
    """Tema adına karşılık gelen renk paletini döndürür (bilinmeyende açık)."""
    return TEMALAR.get(tema, TEMALAR[VARSAYILAN_TEMA])


def metin_kutusu_renklendir(kutu: tk.Text, tema: str) -> None:
    """Klasik Tk metin kutusunu (ttk stili almaz) temaya uydurur."""
    renk = palet(tema)
    kutu.configure(
        background=renk["panel"],
        foreground=renk["on"],
        insertbackground=renk["on"],
        highlightthickness=0,
    )


def _varsayilan_yazi_tipi() -> str:
    """Platformdan bağımsız olarak Tk'nin varsayılan yazı tipi ailesini verir."""
    try:
        return str(tkfont.nametofont("TkDefaultFont").actual("family"))
    except tk.TclError:  # pragma: no cover - Tk yoksa
        return "TkDefaultFont"


def stil_uygula(kok: tk.Misc, tema: str, yazi_boyutu: int) -> dict[str, Any]:
    """Tk/ttk stillerini seçilen tema ve yazı boyutuna göre yapılandırır.

    Args:
        kok: Kök pencere (veya herhangi bir Tk bileşeni).
        tema: ``"acik"`` veya ``"koyu"``.
        yazi_boyutu: Punto cinsinden taban yazı boyutu.

    Returns:
        Kullanılan palet sözlüğü (grafik panelleri de bunu kullanır).
    """
    renk = palet(tema)
    boyut = max(MIN_YAZI_BOYUTU, min(MAKS_YAZI_BOYUTU, int(yazi_boyutu)))
    aile = _varsayilan_yazi_tipi()

    try:
        stil = ttk.Style(kok)
        if "clam" in stil.theme_names():
            stil.theme_use("clam")
        stil.configure(
            ".",
            background=renk["arka"],
            foreground=renk["on"],
            fieldbackground=renk["panel"],
            font=(aile, boyut),
        )
        stil.configure("TFrame", background=renk["arka"])
        stil.configure("Panel.TFrame", background=renk["panel"])
        stil.configure("TLabel", background=renk["arka"], foreground=renk["on"])
        stil.configure("Panel.TLabel", background=renk["panel"], foreground=renk["on"])
        stil.configure("Soluk.TLabel", background=renk["arka"], foreground=renk["soluk"])
        stil.configure(
            "Hata.TLabel", background=renk["arka"], foreground=renk["hata"]
        )
        stil.configure(
            "TLabelframe",
            background=renk["arka"],
            bordercolor=renk["sinir"],
            relief="solid",
        )
        stil.configure(
            "TLabelframe.Label",
            background=renk["arka"],
            foreground=renk["vurgu"],
            font=(aile, boyut, "bold"),
        )
        stil.configure(
            "TButton",
            background=renk["panel"],
            foreground=renk["on"],
            bordercolor=renk["sinir"],
            padding=(8, 4),
        )
        stil.map(
            "TButton",
            background=[("active", renk["secim"]), ("disabled", renk["arka"])],
            foreground=[("disabled", renk["soluk"])],
        )
        stil.configure(
            "Vurgu.TButton",
            background=renk["vurgu"],
            foreground=renk["vurgu_on"],
            padding=(10, 5),
        )
        stil.map(
            "Vurgu.TButton",
            background=[("active", renk["vurgu"]), ("disabled", renk["sinir"])],
            foreground=[("disabled", renk["soluk"])],
        )
        stil.configure(
            "TEntry",
            fieldbackground=renk["panel"],
            foreground=renk["on"],
            insertcolor=renk["on"],
            bordercolor=renk["sinir"],
        )
        stil.configure(
            "TCombobox",
            fieldbackground=renk["panel"],
            foreground=renk["on"],
            background=renk["panel"],
            arrowcolor=renk["on"],
            bordercolor=renk["sinir"],
        )
        stil.map(
            "TCombobox",
            fieldbackground=[("readonly", renk["panel"])],
            foreground=[("readonly", renk["on"])],
        )
        stil.configure(
            "TCheckbutton",
            background=renk["arka"],
            foreground=renk["on"],
            indicatorbackground=renk["panel"],
            indicatorforeground=renk["on"],
        )
        stil.configure(
            "TSpinbox",
            fieldbackground=renk["panel"],
            foreground=renk["on"],
            background=renk["panel"],
            arrowcolor=renk["on"],
            bordercolor=renk["sinir"],
            insertcolor=renk["on"],
        )
        stil.configure(
            "Horizontal.TScale",
            background=renk["panel"],
            troughcolor=renk["sinir"],
            bordercolor=renk["sinir"],
        )
        stil.configure(
            "TRadiobutton", background=renk["arka"], foreground=renk["on"]
        )
        stil.configure(
            "Treeview",
            background=renk["panel"],
            fieldbackground=renk["panel"],
            foreground=renk["on"],
            bordercolor=renk["sinir"],
        )
        stil.configure(
            "Treeview.Heading",
            background=renk["arka"],
            foreground=renk["on"],
            font=(aile, boyut, "bold"),
        )
        stil.map(
            "Treeview",
            background=[("selected", renk["secim"])],
            foreground=[("selected", renk["on"])],
        )
        stil.configure("TNotebook", background=renk["arka"], bordercolor=renk["sinir"])
        stil.configure(
            "TNotebook.Tab",
            background=renk["arka"],
            foreground=renk["soluk"],
            padding=(12, 6),
        )
        stil.map(
            "TNotebook.Tab",
            background=[("selected", renk["panel"])],
            foreground=[("selected", renk["vurgu"])],
        )
        stil.configure(
            "Horizontal.TProgressbar",
            background=renk["vurgu"],
            troughcolor=renk["arka"],
        )
        stil.configure("TSeparator", background=renk["sinir"])
        if isinstance(kok, (tk.Tk, tk.Toplevel)):
            kok.configure(bg=renk["arka"])
    except tk.TclError:  # pragma: no cover - Tk yoksa
        pass
    return renk
