# Mimari Özeti

## Katmanlar

```
┌─────────────────────────────────────────────────────────┐
│  main.py                                                │
│  arayuz/  (Tkinter + ttk + FigureCanvasTkAgg)           │
│  rapor_uretici/  (Matplotlib + python-docx)             │
└───────────────────────┬─────────────────────────────────┘
                        │ yalnızca genel API
┌───────────────────────▼─────────────────────────────────┐
│  konvolusyon/  (saf hesaplama; Tk/Matplotlib yok)       │
│  sinyal · cekirdek · sinyaller · ifade · dogrulama      │
│  ozellikler · lti · bloklu · fark_denklemi · ...        │
└─────────────────────────────────────────────────────────┘
```

**Bağımlılık kuralı:** Oklar yalnızca yukarıdan aşağıya. `konvolusyon/`
paketi hiçbir koşulda `tkinter` veya `matplotlib` içe aktarmaz. Bu kural
`testler/test_paket_bagimsiz.py` ile otomatik denetlenir.

## Çekirdek modüller (Aşama 1)

| Modül | Sorumluluk |
|---|---|
| `hatalar.py` | Türkçe mesajlı özel istisnalar |
| `sinyal.py` | Değişmez `Sinyal` veri modeli; hizalama, kaydırma, ters çevirme, kırpma |
| `cekirdek.py` | 5 konvolüsyon yöntemi + `konvolusyon()` sarmalayıcısı + `Olcum` |
| `sinyaller.py` | Parametreli hazır sinyal üreteçleri |
| `ifade.py` | AST tabanlı güvenli ifade değerlendirici |
| `dogrulama.py` | Serbest metin → sayı dizisi/Sinyal; ondalık virgül ve orijin işareti |
| `yardimci.py` | Sabitler, dönen dosya günlüğü |
| `dosya_io.py` | CSV/TXT/JSON sinyal ve oturum okuma-yazma |

## Analiz modülleri (Aşama 2)

| Modül | Sorumluluk |
|---|---|
| `ozellikler.py` | Değişme, birleşme, dağılma, doğrusallık, destek/toplam kuralları; `DogrulamaSonucu` + `KANITLAR` |
| `lti.py` | Nedensellik, BIBO, bellek, FIR/IIR, basamak/rampa yanıtı, DTFT, filtre türü |
| `performans.py` | Yöntem süre ölçümü, tekrar/medyan, uzunluk taraması, ortam bilgisi |

## Arayüz modülleri (Aşama 3–4)

| Modül | Sorumluluk |
|---|---|
| `arayuz/ana_pencere.py` | Kök pencere, menü, sekme yönetimi, tema/yazı boyutu, kısayollar, yardım pencereleri |
| `arayuz/sekme_konvolusyon.py` | Sekme 1: giriş, yöntem, arka plan hesaplama, 3 grafik, tablo, dışa aktarma |
| `arayuz/sekme_animasyon.py` | Sekme 2: flip-and-slide, adım denetimi, sayısal döküm, tablo görünümü |
| `arayuz/sekme_ozellikler.py` | Sekme 3: 11 özellik, sonuç tablosu, karşılaştırma/fark grafiği |
| `arayuz/sekme_lti.py` | Sekme 4: LTI özeti, 6 grafik, giriş-çıkış benzetimi |
| `arayuz/sekme_karsilastirma.py` | Sekme 5: ikili fark matrisi, arka plan taraması, iptal, log-log |
| `arayuz/sekme_ek_araclar.py` | Sekme 6: 8 Katman C alt sekmesi (bloklu, fark denklemi, bağlantı, ters, korelasyon, sürekli, ses, 2B) |
| `arayuz/sinyal_girisi.py` | 4 kaynaklı (elle/hazır/ifade/dosya) sinyal giriş paneli + önizleme |
| `arayuz/grafik_panelleri.py` | `SinyalGrafigi`, çok eksenli `GrafikPaneli`, birleşik dışa aktarma figürü |
| `arayuz/ortak.py` | `SinyalSaglayici`, `kisa_sayi`, `hizala_cift` |
| `arayuz/temalar.py` | Açık/koyu palet ve ttk stilleri |
| `arayuz/ayarlar.py` | Kalıcı kullanıcı ayarları (`~/.konvolusyon_lab/ayarlar.json`) |
| `arayuz/metinler.py` | Tüm Türkçe arayüz metinleri |

## Katman C modülleri (Aşama 5)

| Modül | Sorumluluk |
|---|---|
| `bloklu.py` | Bindirme-toplama / bindirme-saklama; blok sayısı ve işlem sayısı |
| `fark_denklemi.py` | Yinelemeli fark denklemi çözümü ve dürtü yanıtı |
| `baglanti.py` | Seri, paralel, geri besleme eşdeğer dürtü yanıtı |
| `dekonvolusyon.py` | Yinelemeli polinom bölmesiyle ters konvolüsyon |
| `korelasyon.py` | Çapraz/öz korelasyon ve normalize korelasyon |
| `sureklizaman.py` | Sürekli zaman konvolüsyonunun ayrık yaklaşımı |
| `ses.py` | FIR filtreleme, yankı çekirdeği, WAV filtreleme |
| `konvolusyon2b.py` | 2B konvolüsyon, hazır çekirdekler, ayrılabilirlik |
| `dosya_io.py` | CSV/TXT/JSON ve 16-bit PCM WAV okuma-yazma |

> Ek Araçlar (Sekme 6) bu modüllerin tümünü arayüze bağlar; her alt sekme
> bağımsız çalışır ve sonucu kendi grafik panelinde gösterir.

## Veri akışı (konvolüsyon)

```
Kullanıcı metni ──dogrulama.metinden_sinyal──► Sinyal x
Hazır sinyal / ifade ──sinyaller.*──► Sinyal h
                          │
                          ▼
              cekirdek.konvolusyon(x, h, yontem)
                          │
                          ▼
              Sinyal y (N+M-1 örnek, başlangıç = ax+ah)
                          │
                          ▼
         arayuz: stem grafikleri + tablo + durum çubuğu
         rapor_uretici: PNG/CSV/docx
```

## Tasarım kararları

1. **Değişmezlik:** `Sinyal` oluşturulduktan sonra değişmez; `degerler`
   salt okunurdur. Hesaplama fonksiyonları yan etkisizdir.
2. **Tek sözleşme:** Beş yöntem de `Sinyal → Sinyal` imzasına sahiptir;
   yöntem seçimi tek sarmalayıcıda yapılır.
3. **Zaman ekseni:** Başlangıç indeksi sinyalin ayrılmaz parçasıdır; hiçbir
   işlemde kaybolmaz.
4. **Güvenlik:** Kullanıcı ifadeleri `eval` edilmez; AST beyaz listesi,
   uzunluk/derinlik/üs sınırları uygulanır.
5. **Hata yönetimi:** Hesaplama katmanı özel istisnalar fırlatır; arayüz
   bunları Türkçe uyarıya çevirir ve ayrıntıyı günlüğe yazar.
6. **Test edilebilirlik:** Çekirdek, GUI olmadan test edilir; GUI için tek kök
   pencereyi yeniden kullanan duman testleri (`testler/test_arayuz_duman.py`)
   ve `hesapla_senkron()` gibi test kancaları vardır. Arka plan hesaplaması
   `threading` + `queue` + `after` kalıbıyla ana iş parçacığına taşınır.
