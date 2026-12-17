"""Güvenli ifade ayrıştırıcı ve değerlendirici.

Kullanıcıların ``0.5**n * (n >= 0)`` gibi ifadelerle sinyal tanımlamasına izin
verir. Python'un ``eval``/``exec`` fonksiyonları **kullanılmaz**. İfade, ``ast``
modülüyle ayrıştırılır ve yalnızca beyaz listedeki düğüm türleri kabul edilir.

Güvenlik sınırları:
    * İfade uzunluğu :data:`MAKS_IFADE_UZUNLUGU` karakteri aşamaz.
    * Toplam düğüm sayısı :data:`MAKS_DUGUM_SAYISI`'nı aşamaz.
    * İç içelik derinliği :data:`MAKS_DERINLIK`'i aşamaz.
    * Üs büyüklüğü :data:`MAKS_US`'ü aşamaz (``9**9**9`` reddedilir).
    * Sonuç NaN/sonsuz içeremez.
"""

from __future__ import annotations

import ast
import operator
from collections.abc import Callable
from typing import Any

import numpy as np

from .hatalar import GecersizIfadeHatasi

MAKS_IFADE_UZUNLUGU = 1000
MAKS_DUGUM_SAYISI = 300
MAKS_DERINLIK = 40
MAKS_US = 1000.0

_IKILI_ISLEMLER: dict[type[ast.operator], Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
}

_TEKLI_ISLEMLER: dict[type[ast.unaryop], Callable[[Any], Any]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
    ast.Not: np.logical_not,
}

_KARSILASTIRMALAR: dict[type[ast.cmpop], Callable[[Any, Any], Any]] = {
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
}


def _heaviside(x: Any, h0: Any = 0.5) -> Any:
    """Tek argümanlı kullanımda ``h0=0.5`` varsayılanıyla Heaviside."""
    return np.heaviside(x, h0)


_FONKSIYONLAR: dict[str, Callable[..., Any]] = {
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "exp": np.exp,
    "log": np.log,
    "sqrt": np.sqrt,
    "abs": np.abs,
    "sign": np.sign,
    "floor": np.floor,
    "ceil": np.ceil,
    "where": np.where,
    "heaviside": _heaviside,
    "minimum": np.minimum,
    "maximum": np.maximum,
}

_ARGUMAN_SAYILARI: dict[str, tuple[int, ...]] = {
    "where": (3,),
    "heaviside": (1, 2),
    "minimum": (2,),
    "maximum": (2,),
}
"""Tek argümanlı olmayan fonksiyonların kabul ettiği argüman sayıları.

NumPy fonksiyonlarının fazladan konumsal argümanı ``out`` dizisidir;
``sin(n, n)`` gibi bir çağrının ``n``'nin üzerine yazması böylece önlenir.
"""

_SABITLER: dict[str, Any] = {
    "pi": np.pi,
    "e": np.e,
    "j": 1j,
    "i": 1j,
}


def _dugum_sayisi(dugum: ast.AST) -> int:
    return sum(1 for _ in ast.walk(dugum))


def _derinlik(dugum: ast.AST, mevcut: int = 0) -> int:
    """Ağacın en derin dalının düğüm sayısını döndürür."""
    en_derin = mevcut
    for cocuk in ast.iter_child_nodes(dugum):
        en_derin = max(en_derin, _derinlik(cocuk, mevcut + 1))
    return en_derin


def _desteklenmeyen_islec(islec: ast.operator) -> GecersizIfadeHatasi:
    """Desteklenmeyen ikili işleç için yol gösteren hata üretir."""
    if isinstance(islec, ast.BitXor):
        return GecersizIfadeHatasi("Üs almak için '^' yerine '**' kullanın (ör. 0.5**n).")
    return GecersizIfadeHatasi(f"Desteklenmeyen ikili işleç: {type(islec).__name__}.")


def _sabit_deger(dugum: ast.AST) -> Any | None:
    """Yalnızca sabitlerden oluşan alt ifadeyi güvenli biçimde hesaplar.

    ``n`` içeren alt ifadelerde ``None`` döndürür. Üs sınırı burada da
    uygulanır; böylece ``9**(9**9**9)`` gibi ifadeler hesaplanmaya
    çalışılmadan reddedilir.
    """
    if isinstance(dugum, ast.Constant):
        deger = dugum.value
        if isinstance(deger, bool) or not isinstance(deger, (int, float, complex)):
            return None
        return deger
    if isinstance(dugum, ast.UnaryOp):
        alt = _sabit_deger(dugum.operand)
        if alt is None:
            return None
        if isinstance(dugum.op, ast.UAdd):
            return +alt
        if isinstance(dugum.op, ast.USub):
            return -alt
        return None
    if isinstance(dugum, ast.BinOp):
        sol = _sabit_deger(dugum.left)
        sag = _sabit_deger(dugum.right)
        if sol is None or sag is None:
            return None
        islec = _IKILI_ISLEMLER.get(type(dugum.op))
        if islec is None:
            return None
        if isinstance(dugum.op, ast.Pow):
            try:
                if abs(sag) > MAKS_US:
                    return None
            except TypeError:
                return None
        try:
            return islec(sol, sag)
        except (ZeroDivisionError, OverflowError, ValueError, TypeError):
            return None
    return None


def _us_siniri_kontrol(us: Any) -> None:
    """Sabit üs değerinin büyüklüğünü denetler.

    Yalnızca sabit üsler sınırlanır; ``0.5**n`` gibi dizi üsleri serbesttir
    ve sonuçtaki sonluluk denetimiyle korunur. Bu, ``9**9**9`` gibi hizmet
    reddi saldırılarını engeller.
    """
    try:
        en_buyuk = float(np.max(np.abs(us)))
    except (TypeError, ValueError) as exc:  # pragma: no cover - beklenmeyen tür
        raise GecersizIfadeHatasi("Üs değeri sayısal değil.") from exc
    if not np.isfinite(en_buyuk) or en_buyuk > MAKS_US:
        raise GecersizIfadeHatasi(
            f"Üs çok büyük (|üs| > {MAKS_US:g}); ifade güvenlik sınırını aşıyor."
        )


def _degerlendir(dugum: ast.AST, n: np.ndarray) -> Any:
    """Ayrıştırılmış ifade ağacını ``n`` dizisi üzerinde değerlendirir."""
    if isinstance(dugum, ast.Expression):
        return _degerlendir(dugum.body, n)

    if isinstance(dugum, ast.Constant):
        deger = dugum.value
        if isinstance(deger, bool) or not isinstance(deger, (int, float, complex)):
            raise GecersizIfadeHatasi(
                f"Yalnızca sayısal sabitler kullanılabilir; bulunan: {deger!r}."
            )
        return deger

    if isinstance(dugum, ast.Name):
        if dugum.id == "n":
            return n
        if dugum.id in _SABITLER:
            return _SABITLER[dugum.id]
        raise GecersizIfadeHatasi(f"Tanımsız ad: {dugum.id!r}.")

    if isinstance(dugum, ast.BinOp):
        islec = _IKILI_ISLEMLER.get(type(dugum.op))
        if islec is None:
            raise _desteklenmeyen_islec(dugum.op)
        sol = _degerlendir(dugum.left, n)
        sag = _degerlendir(dugum.right, n)
        if isinstance(dugum.op, ast.Pow):
            sabit_us = _sabit_deger(dugum.right)
            if sabit_us is not None:
                _us_siniri_kontrol(sabit_us)
        try:
            with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                return islec(sol, sag)
        except (ZeroDivisionError, OverflowError, ValueError, TypeError) as exc:
            raise GecersizIfadeHatasi(
                "İfadede geçersiz aritmetik işlem (sıfıra bölme veya taşma)."
            ) from exc

    if isinstance(dugum, ast.UnaryOp):
        tekli_islec = _TEKLI_ISLEMLER.get(type(dugum.op))
        if tekli_islec is None:
            raise GecersizIfadeHatasi(
                f"Desteklenmeyen tekli işleç: {type(dugum.op).__name__}."
            )
        # Mantıksal sonuç 0/1 sayısına çevrilir; bkz. karşılaştırmalar.
        return tekli_islec(_degerlendir(dugum.operand, n)) * 1.0

    if isinstance(dugum, ast.Compare):
        sol = _degerlendir(dugum.left, n)
        sonuc: Any = True
        for islec_tur, karsilastirici in zip(
            dugum.ops, dugum.comparators, strict=True
        ):
            islec = _KARSILASTIRMALAR.get(type(islec_tur))
            if islec is None:
                raise GecersizIfadeHatasi(
                    f"Desteklenmeyen karşılaştırma: {type(islec_tur).__name__}."
                )
            sag = _degerlendir(karsilastirici, n)
            if np.iscomplexobj(sol) or np.iscomplexobj(sag):
                raise GecersizIfadeHatasi("Karmaşık sayılar büyüklükçe karşılaştırılamaz.")
            sonuc = np.logical_and(sonuc, islec(sol, sag))
            sol = sag
        # Mantıksal diziler NumPy'de '+' ile VEYA'lanır, '-' ile hata verir.
        # 0/1 sayısına çevirmek (n>=0)-(n>=4) = u[n]-u[n-4] yazımını sağlar.
        return np.asarray(sonuc, dtype=float)

    if isinstance(dugum, ast.Call):
        if not isinstance(dugum.func, ast.Name):
            raise GecersizIfadeHatasi("Yalnızca doğrudan fonksiyon adları çağrılabilir.")
        ad = dugum.func.id
        islev = _FONKSIYONLAR.get(ad)
        if islev is None:
            raise GecersizIfadeHatasi(f"İzin verilmeyen fonksiyon: {ad!r}.")
        if dugum.keywords:
            raise GecersizIfadeHatasi("Fonksiyonlara anahtar sözcük argümanı verilemez.")
        if any(isinstance(arg, ast.Starred) for arg in dugum.args):
            raise GecersizIfadeHatasi("Yıldızlı argüman kullanılamaz.")
        argumanlar = [_degerlendir(arg, n) for arg in dugum.args]
        try:
            with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                return islev(*argumanlar)
        except TypeError as exc:
            raise GecersizIfadeHatasi(
                f"'{ad}' fonksiyonu bu argümanlarla çağrılamaz."
            ) from exc

    raise GecersizIfadeHatasi(
        f"İfadede izin verilmeyen yapı: {type(dugum).__name__}."
    )


def _agaci_hazirla(ifade: str) -> ast.Expression:
    """İfadeyi ayrıştırır, güvenlik sınırlarını ve düğüm türlerini uygular."""
    if not isinstance(ifade, str):
        raise GecersizIfadeHatasi("İfade metin olmalı.")
    temiz = ifade.strip()
    if not temiz:
        raise GecersizIfadeHatasi("İfade boş olamaz.")
    if len(temiz) > MAKS_IFADE_UZUNLUGU:
        raise GecersizIfadeHatasi(
            f"İfade çok uzun ({len(temiz)} > {MAKS_IFADE_UZUNLUGU} karakter)."
        )

    try:
        agac = ast.parse(temiz, mode="eval")
    except SyntaxError as exc:
        raise GecersizIfadeHatasi(
            f"İfade ayrıştırılamadı: {exc.msg} (konum {exc.offset})."
        ) from exc

    if _dugum_sayisi(agac) > MAKS_DUGUM_SAYISI:
        raise GecersizIfadeHatasi(
            f"İfade çok karmaşık (>{MAKS_DUGUM_SAYISI} düğüm)."
        )
    try:
        derinlik = _derinlik(agac)
    except RecursionError as exc:
        raise GecersizIfadeHatasi("İfade çok derin iç içe.") from exc
    if derinlik > MAKS_DERINLIK:
        raise GecersizIfadeHatasi(
            f"İfade çok derin iç içe (>{MAKS_DERINLIK} düzey)."
        )
    _yapiyi_dogrula(agac)
    return agac


def _yapiyi_dogrula(dugum: ast.AST) -> None:
    """Ağaçtaki tüm düğümlerin beyaz listede olduğunu doğrular.

    Değerlendirme sırasında hata vermek yerine derleme anında reddetmek,
    ``ifade_derle`` ile üretilen fonksiyonun güvenli olmasını garanti eder.
    """
    if isinstance(dugum, ast.Expression):
        _yapiyi_dogrula(dugum.body)
        return

    if isinstance(dugum, ast.Constant):
        deger = dugum.value
        if isinstance(deger, bool) or not isinstance(deger, (int, float, complex)):
            raise GecersizIfadeHatasi(
                f"Yalnızca sayısal sabitler kullanılabilir; bulunan: {deger!r}."
            )
        return

    if isinstance(dugum, ast.Name):
        if dugum.id != "n" and dugum.id not in _SABITLER:
            raise GecersizIfadeHatasi(f"Tanımsız ad: {dugum.id!r}.")
        return

    if isinstance(dugum, ast.BinOp):
        if type(dugum.op) not in _IKILI_ISLEMLER:
            raise _desteklenmeyen_islec(dugum.op)
        _yapiyi_dogrula(dugum.left)
        _yapiyi_dogrula(dugum.right)
        return

    if isinstance(dugum, ast.UnaryOp):
        if type(dugum.op) not in _TEKLI_ISLEMLER:
            raise GecersizIfadeHatasi(
                f"Desteklenmeyen tekli işleç: {type(dugum.op).__name__}."
            )
        _yapiyi_dogrula(dugum.operand)
        return

    if isinstance(dugum, ast.Compare):
        if any(type(islec) not in _KARSILASTIRMALAR for islec in dugum.ops):
            raise GecersizIfadeHatasi("Desteklenmeyen karşılaştırma işleci.")
        _yapiyi_dogrula(dugum.left)
        for karsilastirici in dugum.comparators:
            _yapiyi_dogrula(karsilastirici)
        return

    if isinstance(dugum, ast.Call):
        if not isinstance(dugum.func, ast.Name):
            raise GecersizIfadeHatasi("Yalnızca doğrudan fonksiyon adları çağrılabilir.")
        if dugum.func.id not in _FONKSIYONLAR:
            raise GecersizIfadeHatasi(f"İzin verilmeyen fonksiyon: {dugum.func.id!r}.")
        if dugum.keywords:
            raise GecersizIfadeHatasi("Fonksiyonlara anahtar sözcük argümanı verilemez.")
        if any(isinstance(arg, ast.Starred) for arg in dugum.args):
            raise GecersizIfadeHatasi("Yıldızlı argüman kullanılamaz.")
        beklenen = _ARGUMAN_SAYILARI.get(dugum.func.id, (1,))
        if len(dugum.args) not in beklenen:
            raise GecersizIfadeHatasi(
                f"'{dugum.func.id}' fonksiyonu "
                f"{' veya '.join(map(str, beklenen))} argüman alır; "
                f"{len(dugum.args)} verildi."
            )
        for arg in dugum.args:
            _yapiyi_dogrula(arg)
        return

    raise GecersizIfadeHatasi(
        f"İfadede izin verilmeyen yapı: {type(dugum).__name__}."
    )


def _sonuc_dizisi(sonuc: Any, n: np.ndarray) -> np.ndarray:
    """İfade sonucunu doğrulanmış, ``n`` biçiminde bir diziye dönüştürür."""
    dizi = np.asarray(sonuc)
    if dizi.ndim == 0:
        dizi = np.full(n.shape, dizi, dtype=dizi.dtype)
    if dizi.shape != n.shape:
        raise GecersizIfadeHatasi(
            f"İfade sonucunun biçimi {dizi.shape}, beklenen {n.shape}."
        )
    try:
        dizi = dizi.astype(np.complex128 if np.iscomplexobj(dizi) else np.float64)
    except (TypeError, ValueError, OverflowError) as exc:
        raise GecersizIfadeHatasi(
            "İfade sonucu sonlu bir sayı dizisine dönüştürülemedi (taşma)."
        ) from exc
    if not np.all(np.isfinite(dizi)):
        raise GecersizIfadeHatasi(
            "İfade sonucu NaN veya sonsuz değer içeriyor; tanım aralığını kontrol edin."
        )
    return dizi


def ifade_degerlendir(ifade: str, n: np.ndarray) -> np.ndarray:
    """Güvenli ifadeyi verilen ``n`` dizisi için değerlendirir.

    Args:
        ifade: Örn. ``"0.5**n * (n >= 0)"``.
        n: Zaman indeksleri (1B tamsayı dizisi).

    Returns:
        ``n`` ile aynı biçimde, gerçek ya da karmaşık ``float64`` dizi.

    Raises:
        GecersizIfadeHatasi: İfade geçersiz, güvenlik sınırı ihlal edilmiş
            veya sonuç NaN/sonsuz ise.

    Example:
        >>> ifade_degerlendir("n", np.array([0, 1, 2])).tolist()
        [0.0, 1.0, 2.0]
        >>> ifade_degerlendir("(n >= 1) * 2", np.array([0, 1, 2])).tolist()
        [0.0, 2.0, 2.0]
    """
    if not isinstance(n, np.ndarray) or n.ndim != 1:
        raise GecersizIfadeHatasi("İfade değerlendirmesi için 1B NumPy dizisi gerekli.")
    if np.iscomplexobj(n):
        raise GecersizIfadeHatasi("Zaman indeksleri gerçek sayı olmalı.")
    n_deger = n.astype(np.float64, copy=False)

    agac = _agaci_hazirla(ifade)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        sonuc = _degerlendir(agac, n_deger)

    return _sonuc_dizisi(sonuc, n)


def ifade_derle(ifade: str) -> Callable[[np.ndarray], np.ndarray]:
    """İfadeyi bir kez ayrıştırıp yeniden kullanılabilir fonksiyon döndürür.

    Example:
        >>> f = ifade_derle("n**2")
        >>> f(np.array([0, 1, 2])).tolist()
        [0.0, 1.0, 4.0]
    """
    agac = _agaci_hazirla(ifade)

    def degerlendir(n: np.ndarray) -> np.ndarray:
        if not isinstance(n, np.ndarray) or n.ndim != 1:
            raise GecersizIfadeHatasi(
                "İfade değerlendirmesi için 1B NumPy dizisi gerekli."
            )
        if np.iscomplexobj(n):
            raise GecersizIfadeHatasi("Zaman indeksleri gerçek sayı olmalı.")
        n_deger = n.astype(np.float64, copy=False)
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            sonuc = _degerlendir(agac, n_deger)
        return _sonuc_dizisi(sonuc, n)

    return degerlendir
