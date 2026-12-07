"""Projeye özgü istisna sınıfları.

Tüm istisnalar Türkçe ve kullanıcıya gösterilebilir mesajlar taşır. Arayüz
katmanı bu istisnaları yakalayıp uyarı penceresine dönüştürür; hesaplama
katmanı ise hatayı bağlamıyla birlikte fırlatır.
"""

from __future__ import annotations


class KonvolusyonHatasi(Exception):
    """Projedeki tüm özel hataların ortak atası."""


class GecersizSinyalHatasi(KonvolusyonHatasi):
    """Sinyal verisi geçersiz olduğunda fırlatılır (boş, NaN, sonsuz, boyut)."""


class GecersizIfadeHatasi(KonvolusyonHatasi):
    """Kullanıcı ifadesi ayrıştırılamadığında veya güvenlik kuralını ihlal ettiğinde."""


class GirdiAyristirmaHatasi(KonvolusyonHatasi):
    """Serbest metin biçimindeki sayı dizisi ayrıştırılamadığında."""


class YontemHatasi(KonvolusyonHatasi):
    """Bilinmeyen veya bu girişle kullanılamayan konvolüsyon yöntemi seçildiğinde."""


class DosyaHatasi(KonvolusyonHatasi):
    """Dosya okuma/yazma sırasında oluşan hatalar için."""
