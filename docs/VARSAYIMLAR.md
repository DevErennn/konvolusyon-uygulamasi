# Varsayımlar, Kararlar ve Riskler

Bu belge, proje boyunca verilen mühendislik kararlarını ve varsayımları kayıt
altına alır. Ödev metninde açıkça belirtilmeyen her noktada buradaki kural
geçerlidir; değişiklik yapılırsa belge güncellenir.

## 1. Proje kapsamı ve öncelik sırası

| Katman | İçerik | Durum |
|---|---|---|
| A (zorunlu çekirdek) | Sinyal modeli, 5 konvolüsyon yöntemi, hazır sinyaller, güvenli ifade, girdi ayrıştırma, GUI, Word raporu, testler | Çekirdek + GUI tamam (Aşama 1, 3); rapor Aşama 7'de |
| B (gelişmiş) | Özellik doğrulama, LTI analizi, animasyon, performans, dışa aktarma | Analiz + dışa aktarma tamam (Aşama 2–3); animasyon/karşılaştırma sekmeleri Aşama 4'te |
| C (opsiyonel) | Bloklu konvolüsyon, fark denklemi, bağlantılar, dekonvolüsyon, korelasyon, sürekli zaman, ses, 2B | Zaman kalırsa |

Katman A ve B tamamlanmadan Katman C'ye geçilmeyecektir.

## 2. Aşama planı ve kontrol noktaları

| Aşama | İş | Kapı |
|---|---|---|
| 0 | Plan, varsayımlar, riskler | Bu belge |
| 1 | `sinyal`, `cekirdek`, `sinyaller`, `ifade`, `dogrulama`, `hatalar` + testler | `pytest` yeşil |
| 2 | `ozellikler`, `lti`, performans ölçümü + testler | `pytest` yeşil |
| 3 | Arayüz çekirdeği, Sekme 1, dışa aktarma | **Tamamlandı:** duman testi + gerçek ekran görüntüsü |
| 4 | Sekme 2–5, tema, kısayollar, iş parçacığı | Senaryo denemeleri |
| 5 | Katman C modülleri | Modül testleri |
| 6 | Rapor materyali (şekil, tablo, ekran görüntüsü) | Görsel kontrol |
| 7 | `rapor.docx` üretimi | Bölüm/şekil kontrolü |
| 8 | Son denetim, temiz kurulum | Kabul kriterleri |

## 3. Ortam ve sürüm varsayımları

1. **Python:** Geliştirme ve test ortamı Python 3.14.6'dır. Kod 3.10+ ile
   uyumlu yazılır (`from __future__ import annotations`, `X | None` tip
   ipuçları). 3.12 ve 3.14 üzerinde çalıştığı doğrulanmıştır; 3.10/3.11 için
   ayrıca makine bulunmadığından bu sürümlerde **doğrulanamadı**.
2. **NumPy:** 2.5.0 kullanılmıştır; `requirements.txt` `>=2.0,<3.0` aralığını
   sabitler. NumPy 2.x'te kaldırılan `np.float_` gibi takma adlar kullanılmaz.
3. **SciPy:** Çalışma zamanında **zorunlu değildir**; yalnızca testlerde
   referans karşılaştırması için kullanılabilir. Çekirdek modüllerde SciPy
   içe aktarımı yoktur.
4. **Matplotlib / Tkinter:** Hesaplama paketi (`konvolusyon/`) bu iki
   kütüphaneyi içe aktarmaz. Arayüz ayrı `arayuz/` paketinde olacaktır.
5. **Platform:** Windows'ta geliştirildi. Yol ve yazı tipi varsayımı yapan
   platforma özgü kod yazılmaz; `pathlib` kullanılır.

## 4. Matematiksel ve algoritmik varsayımlar

1. **Sonlu destek:** Sinyaller sonlu uzunluktadır; destek dışındaki tüm
   örnekler sıfır kabul edilir.
2. **Sonuç zaman ekseni:** `y = x * h` için `y.baslangic = x.baslangic +
   h.baslangic`, `y.bitis = x.bitis + h.bitis`, `y.uzunluk = N + M - 1`.
3. **Dairesel konvolüsyon tanımı:** Girişler `L` noktaya sıfır dolgulanır,
   `L`'den uzunsa kırpılır; `y[t] = sum_k x[k] h[(t-k) mod L]`. Bu nedenle
   `L >= N + M - 1` iken doğrusal sonuca eşittir. `L < max(N, M)` durumunda
   kırpma bilgi kaybeder; bu durum "gerçek" dairesel konvolüsyonun tanımı
   gereğidir ve arayüzde uyarı olarak gösterilecektir.
4. **FFT:** Doğrusal sonuç için FFT uzunluğu tam olarak `N + M - 1` seçilir.
   Gerçek girişlerde varsayılan `rfft` kullanılır. FFT sonucu yuvarlama hatası
   nedeniyle referanstan yaklaşık `1e-12` mertebesinde sapabilir; testlerde
   `rtol=1e-8, atol=1e-10` kullanılır.
5. **Otomatik yöntem:** `N*M <= 4096` ise vektörleştirilmiş yöntem, aksi
   halde FFT seçilir. Eşik `cekirdek.OTOMATIK_ESIK` sabitidir.
6. **Karmaşık sinyaller:** Beş yöntemin tamamı karmaşık değerleri destekler.
   `Sinyal` karmaşık veriyi `complex128` olarak saklar.
7. **Sayısal taşma:** Sonuçta `inf`/`NaN` oluşursa `RuntimeWarning` üretilir ve
   `GecersizSinyalHatasi` fırlatılır. Alt taşma (tüm sonucun sıfır olması)
   `konvolusyon()` sarmalayıcısında uyarı olarak raporlanır.
8. **Tolerans:** Varsayılan karşılaştırma toleransı `1e-9`'dur
   (`yardimci.VARSAYILAN_TOLERANS`). FFT karşılaştırmalarında bu değer
   belgelenerek gevşetilir.

## 5. Girdi ayrıştırma varsayımları

1. **Ayırıcılar:** Virgül, noktalı virgül, boşluk (sekme dahil) ve satır sonu.
2. **Ondalık virgül kuralı:** Virgül, yalnızca iki rakam arasında **ve**
   metinde bağımsız bir ayırıcı (noktalı virgül veya virgüle bitişik olmayan
   boşluk/satır sonu) varsa ondalık ayırıcıdır. Aksi halde liste
   ayırıcısıdır.
   - `1,5; 2,5` → `[1.5, 2.5]`
   - `1,5 2,5` → `[1.5, 2.5]`
   - `1,5` → `[1, 5]` (belirsizlik; belgelenen kural gereği liste)
   - `1, 2, 3` → `[1, 2, 3]`
   - `1,2,3 ,4` → `[1, 2, 3, 4]`
   Bu kural `dogrulama.py` docstring'inde ve raporda ayrıntılı örneklenir.
3. **Orijin işareti:** `{1, 2, [3], 4}` biçiminde tek bir `[...]` çifti
   kullanılır; içindeki değer `n=0` kabul edilir ve başlangıç indeksi
   `-(işaretin sırası)` olur. Örnekte başlangıç `-2`'dir.
4. **Sayı biçimleri:** Kesirler (`1/3`), bilimsel gösterim (`1e-3`), karmaşık
   sayılar (`1+2j`, `-3j`) desteklenir. `nan`/`inf` reddedilir.
5. **Sınırlar:** Metin 3.000.000 karakter, örnek sayısı varsayılan 100.000 ile
   sınırlıdır. Arayüzde bu sınır daha düşük tutulabilir.
6. **Hata mesajları:** Türkçe, konum belirten ve nedeni açıklayan mesajlar
   üretilir (örn. "3. değer 'abc' sayıya çevrilemedi.").

## 6. İfade değerlendirici varsayımları

1. `eval`/`exec` kullanılmaz; yalnızca `ast` ile ayrıştırılan beyaz liste.
2. İzinli düğümler: sayısal sabit, `n`, ikili/tekli işleçler, karşılaştırma,
   izinli fonksiyon çağrısı. `Attribute`, `Subscript`, `Lambda`,
   comprehension, `BoolOp`, `IfExp`, `JoinedStr` reddedilir.
3. İzinli fonksiyonlar: `sin, cos, tan, exp, log, sqrt, abs, sign, floor,
   ceil, where, heaviside, minimum, maximum`; sabitler: `pi, e, j, i`.
4. Sınırlar: 1000 karakter, 300 düğüm, 40 iç içelik düzeyi, üs mutlak değeri
   en fazla 1000. `9**9**9` reddedilir.
5. Sonuç `n` ile aynı biçimde olmalı; skaler sonuç yayınlanır (broadcast).
   NaN/sonsuz sonuç hata verir.

## 7. Rapor varsayımları

1. Öğrenci adı, numarası, öğretim üyesi ve tarih **bilinmiyor**; raporda
   `[Ad Soyad]`, `[Öğrenci No]`, `[Öğretim Üyesi]`, `[Tarih]` yer tutucuları
   kullanılacak ve teslimden önce öğrenci tarafından doldurulacaktır.
2. Rapordaki tüm sayısal değerler ve şekiller `rapor_uretici/` betikleriyle
   gerçek çalıştırmalardan üretilecektir; elle sayı girilmeyecektir.
3. Performans ölçümleri bu geliştirme makinesinde yapılmıştır; sonuçlar
   donanıma bağlıdır ve raporda ortam bilgisiyle birlikte sunulacaktır.
4. Kaynakça yalnızca gerçekten var olan standart kaynaklardan oluşturulacak;
   sayfa numarası ve yıl uydurulmayacaktır.
5. Word raporu `python-docx` ile üretilecek; otomatik içindekiler alanı
   mümkünse alan olarak eklenecek, değilse statik liste + güncelleme notu
   kullanılacaktır.

## 8. Riskler ve azaltma

| Risk | Etki | Azaltma |
|---|---|---|
| Tkinter'ın başsız ortamda bulunmaması | Arayüz testi atlanır | `pytest.importorskip` + Xvfb denemesi; raporda "temsili görünüm" etiketi |
| Python 3.14 ile python-docx uyumsuzluğu | Rapor üretilemez | Erken aşamada küçük docx denemesi; gerekirse docx XML doğrudan üretimi |
| Doğrudan yöntemin büyük girişlerde yavaşlaması | Arayüz donması | Otomatik yöntem eşiği, arka plan iş parçacığı, iptal |
| Dairesel yöntemin O(L²) olması | Uzun girişlerde yavaşlık | Yalnızca eğitim/karşılaştırma amaçlı; arayüzde uzunluk uyarısı |
| FFT yuvarlama hatası | Küçük farklar | Tolerans belgeleme, testlerde göreli karşılaştırma |
| Performans sayılarının makineye bağlı olması | Yanlış genelleme | Ortam bilgisi ve tekrar sayısı raporlanır |
| Ondalık virgül belirsizliği | Kullanıcı hatası | Belgelenen kural + arayüzde canlı önizleme/uyarı |
| Raporun sayfa taşması | Biçim hatası | PDF'e çevirip sayfa sayfa görsel kontrol |

## 9. Değişiklik günlüğü

- **2026-11-28:** Aşama 0 ve Aşama 1 başlangıcı. Ortam doğrulandı
  (Python 3.14.6, NumPy 2.5.0). Çekirdek modüller ve ilk test seti yazıldı.
- **2026-11-29:** Aşama 1 kapısı geçildi. `pytest`: **231 test geçti**;
  `konvolusyon/` satır kapsamı **%94** (branch kapsamı dahil). `ruff check`,
  `mypy` ve `flake8` temiz; `--doctest-modules` ile 14 docstring örneği geçti.
  `np.convolve` yalnızca testlerde referans olarak kullanılıyor;
  `konvolusyon/` içinde Tkinter/Matplotlib/SciPy içe aktarımı yok. Çıktılar:
  `test_sonuclari.txt`, `lint_sonuc.txt`.
- **2026-11-29 (ek):** İfade değerlendirici zaman indekslerini `float64`'e
  çeviriyor; karmaşık zaman indeksi ve `n**n` gibi dizi tabanlı taşmalar
  reddediliyor. `heaviside` tek/iki argümanlı kullanımı destekliyor. Bu
  değişiklikler 2 yeni güvenlik testiyle doğrulandı (231 test).
- **2026-11-29 — Aşama 2:** `ozellikler.py`, `lti.py` ve `performans.py`
  eklendi. 11 cebirsel özellik (`DogrulamaSonucu` sözleşmesi + `KANITLAR`),
  LTI analizi (nedensellik, BIBO, bellek, FIR/IIR, basamak/rampa yanıtı,
  DTFT, genlik/faz/grup gecikmesi, filtre türü) ve yöntem performans ölçümü
  (`olc`, `karsilastir`, `tarama`, `ortam_bilgisi`) hazır. `konvolusyon()`
  dönüş tipi `@overload` ile daraltıldı; `filtre_turu` orta bant maskesi ve
  `siniflandir`/`kesme_uyarisi` `ifade_kaynakli` bayrağıyla düzeltildi.
  Sürüm `0.2.0`. Kapı: **306 test geçti**, satır kapsamı **%95**,
  `--doctest-modules` 23 örnek, `ruff`/`mypy`/`flake8` temiz.
- **2026-11-30 — Aşama 3:** Arayüz çekirdeği tamamlandı. `main.py`,
  `arayuz/` paketi (ana pencere, Sekme 1, sinyal giriş paneli, gömülü
  Matplotlib grafikleri, tema, kalıcı ayarlar, metinler) ve
  `konvolusyon/dosya_io.py` (CSV/TXT/JSON okuma-yazma, oturum JSON) eklendi.
  Hesaplama arka planda `threading` + `queue` + `after` ile yürüyor; iptal
  bayrağı sonucu yok sayıyor (gerçek iş parçacığı kesme değil). Pencere
  varsayılan 1200×700, en küçük 960×600 (1366×768'e sığar). Sürüm
  `0.3.0`. Kapı: **335 test geçti**, `konvolusyon/` satır kapsamı **%94**
  (`dosya_io` %88), `--doctest-modules` 24 örnek, `ruff`/`mypy`/`flake8`
  temiz. Gerçek ekran görüntüsü `ornek_ciktilar/ekran_konvolusyon.png`.
  **Not:** Tk/Matplotlib aynı süreçte çok kez kök pencere oluşturunca bazı
  Windows kurulumlarında `clamTheme.tcl` okuması aralıklı başarısız oldu;
  duman testi tek kökü yeniden kullanacak ve ilk kurulumu yeniden deneyecek
  biçimde sağlamlaştırıldı (8/8 kararlı).

