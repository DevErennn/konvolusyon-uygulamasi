"""Aşama 1 uçtan uca duman gösterimi (teslim kanıtı)."""

from __future__ import annotations

import numpy as np

from konvolusyon import Sinyal, ifade_degerlendir, konvolusyon, metinden_sinyal
from konvolusyon import sinyaller as sg
from konvolusyon.hatalar import GecersizIfadeHatasi, GirdiAyristirmaHatasi

x = metinden_sinyal("{1, 2, [3], 4}")
h = Sinyal([1, 1], baslangic=0)
print("x baslangic:", x.baslangic, "x:", x.degerler.tolist())
for yontem in ("dogrudan", "vektor", "toeplitz", "dairesel", "fft"):
    y = konvolusyon(x, h, yontem)
    print(f"{yontem:9s} y.bas={y.baslangic} y={y.degerler.tolist()}")

print("ondalik virgul:", metinden_sinyal("1,5; 2,5").degerler.tolist())
print("ifade:", sg.ifadeden("0.5**n*(n>=0)", 0, 4).degerler.tolist())

try:
    ifade_degerlendir("__import__('os')", np.arange(3))
except GecersizIfadeHatasi as exc:
    print("guvenlik reddi OK:", str(exc)[:50])

try:
    metinden_sinyal("1, abc")
except GirdiAyristirmaHatasi as exc:
    print("ayristirma hatasi OK:", exc)
