# Savunma Hazırlığı — Konvolüsyon Laboratuvarı

Bu belge, dönem projesinin sözlü savunmasına hazırlanmak için hazırlanmıştır.
Kısa özet, iki dakikalık anlatım metni, 30 olası jüri sorusu ve cevabı,
modül–işlev haritası ile demo için B planı içerir.

---

## 1. Projenin bir paragraflık özeti

Bu proje, ayrık zamanlı iki sinyalin konvolüsyonunu kendi yazdığımız
algoritmalarla hesaplayan, sonucu grafik ve tablo olarak gösteren, LTI
sistemleri analiz eden ve tüm bunları Türkçe bir masaüstü arayüzünde sunan bir
platformdur. Beş farklı konvolüsyon yöntemi (doğrudan toplam, vektörleştirilmiş,
Toeplitz, dairesel ve FFT) aynı sözleşmeyle çalışır; sonuçlar `np.convolve` ve
`scipy.signal.convolve` ile yalnızca testlerde karşılaştırılır. Proje üç katmana
ayrılmıştır: zorunlu çekirdek (Katman A), gelişmiş analiz ve arayüz (Katman B)
ve isteğe bağlı genişletmeler (Katman C). Hesaplama katmanı Tkinter ve
Matplotlib'den tamamen bağımsızdır; böylece aynı kod arayüz, testler ve rapor
üretici tarafından paylaşılır.

## 2. Projenin beş maddelik özeti

1. **Çekirdek:** `Sinyal` veri modeli, beş konvolüsyon yöntemi, hazır sinyal
   üreteçleri, güvenli ifade değerlendirici ve girdi ayrıştırıcı.
2. **Analiz:** On bir cebirsel özelliğin otomatik doğrulanması, nedensellik /
   BIBO / FIR-IIR / DTFT analizi ve yöntem performans ölçümü.
3. **Arayüz:** Altı sekmeli Tkinter uygulaması; canlı önizleme, flip-and-slide
   animasyonu, tema, kısayollar ve dışa aktarma.
4. **Katman C:** Bloklu konvolüsyon, fark denklemi, sistem bağlantıları, ters
   konvolüsyon, korelasyon, sürekli zaman yaklaşımı, WAV filtreleme ve 2B
   görüntü konvolüsyonu.
5. **Doğrulama ve rapor:** 470 test, %92 dal kapsamı, temiz `ruff`/`mypy` ve
   gerçek hesaplardan üretilen 271 sayfalık Word raporu.

---

## 3. İki dakikalık sezgisel anlatım (flip-and-slide)

> Konvolüsyonu anlamanın en kolay yolu onu bir "kaydır ve çarp" oyunu olarak
> düşünmektir. Elimizde iki sinyal var: `x[n]` giriş, `h[n]` ise sistemin
> dürtü yanıtı. Konvolüsyon `y[n] = Σ x[k]·h[n−k]` formülüyle tanımlanır.
>
> Buradaki püf nokta `h[n−k]` ifadesidir. `h`'yi önce zaman ekseninde ters
> çeviririz, yani aynaya yansıtırız; bu yüzden "flip" deriz. Sonra bu ters
> çevrilmiş sinyali `n` kadar sağa kaydırırız; bu da "slide". Her `n` değeri
> için `x[k]` ile kaydırılmış `h[n−k]`'nın çakıştığı noktaları çarpıp
> toplarız. Elde ettiğimiz tek sayı, çıkış sinyalinin `n`. örneğidir.
>
> Somut örnek: `x = [1, 1, 1, 1]`, `h = [1, 1, 1, 1]` olsun. `n=0`'da yalnızca
> ilk elemanlar çakışır, `y[0] = 1`. `n=1`'de iki çarpım toplanır, `y[1] = 2`.
> Toplam çakışma sayısı artıp sonra azaldığı için sonuç `[1, 2, 3, 4, 3, 2, 1]`
> üçgen dizisidir. Yani iki dikdörtgenin konvolüsyonu bir üçgendir.
>
> Uzunluk neden `N + M − 1`? Çünkü iki sonlu sinyalin en erken çakışması tek
> noktada, en geç çakışması da tek noktada olur; aradaki tüm `n` değerleri
> doludur. Başlangıç indeksi ise `x` ve `h`'nin başlangıçlarının toplamıdır,
> çünkü zaman eksenleri toplanır.
>
> Arayüzdeki "Adım adım" sekmesi tam olarak bu süreci gösterir: üstte `x[k]`
> ile ters çevrilip kaydırılmış `h[n−k]`, ortada çarpım terimleri, altta ise
> adım adım dolan `y[n]`. Her adımda sayısal döküm de yazılır; örneğin
> `y[3] = 1·0.5 + 2·1 + 3·0.5 = 4,0`.

---

## 4. Otuz olası jüri sorusu ve kısa cevapları

### Temel tanımlar ve zaman ekseni

**S1. `y[n]`'nin uzunluğu neden `N + M − 1`?**
İki sonlu dizinin konvolüsyonunda en küçük destekli çıkış, ilk elemanların
çakıştığı tek noktadır; en büyük destekli çıkış ise son elemanların çakıştığı
tek noktadır. Aradaki her indeks en az bir çarpım içerdiğinden toplam uzunluk
`N + M − 1` olur. Örnek: 4 ve 4 uzunluk → 7.

**S2. Sonuç başlangıç indeksi neden iki başlangıcın toplamı?**
`x[k]` yalnızca `k ∈ [a_x, b_x]`, `h[n−k]` ise `n−k ∈ [a_h, b_h]` için sıfırdan
farklıdır. Bu iki koşulun aynı anda sağlandığı en küçük `n`, `a_x + a_h`'dır.
Zaman eksenleri toplandığı için başlangıçlar da toplanır.

**S3. Negatif başlangıç indeksi neden önemli?**
Ders kitaplarındaki `x[n−3]` gibi kaydırmaları ve iki taraflı sinyalleri doğru
temsil etmek için gereklidir. Başlangıç saklanmazsa `{1, 2, [3], 4}` gibi
orijin işaretli girdiler yanlış yorumlanır. Projede `Sinyal.baslangic` bunu
tutar; `indisler` özelliği gerçek `n` değerlerini üretir.

**S4. Orijin işaretli `{1, 2, [3], 4}` girdisi nasıl ayrıştırılır?**
Köşeli parantez içindeki eleman `n = 0` kabul edilir. Burada `[3]` sıfır
tabanlı dizide 2. indistir, dolayısıyla `baslangic = -2` olur ve dizi
`n = -2, -1, 0, 1` için `1, 2, 3, 4` değerlerini alır. Kural `dogrulama.py`
içinde belgelenmiştir.

### Cebirsel özellikler

**S5. Konvolüsyon neden değişmelidir?**
`Σ_k x[k]h[n−k]` toplamında `m = n − k` dönüşümü yapılırsa
`Σ_m h[m]x[n−m]` elde edilir; bu da `h * x`'tir. Yani toplamın sırası sonucu
değiştirmez. Projede bu, `ozellikler.degisne` ile rastgele sinyallerde
doğrulanır.

**S6. Birleşme özelliği sistem bağlantılarında ne anlama gelir?**
`(x * h₁) * h₂ = x * (h₁ * h₂)` demektir; yani iki sistemi seri bağlamak,
dürtü yanıtları çarpımına (konvolüsyonuna) sahip tek bir sistemle eşdeğerdir.
`baglanti.seri_baglanti` bunu hesaplar.

**S7. Dağılma özelliği ne işe yarar?**
`x * (h₁ + h₂) = x * h₁ + x * h₂`. Paralel bağlı iki sistemin çıkışları
toplamı, eşdeğer dürtü yanıtı `h₁ + h₂` olan tek sisteme eşittir. Doğrusallığın
doğrudan sonucudur.

**S8. `x * δ[n−k]` neden `x[n−k]`'dır?**
Birim darbenin yalnızca `n = k`'da değeri 1'dir; toplamda tek terim kalır ve
`x`'i `k` kadar kaydırır. Bu, konvolüsyonun "kimlik" elemanının `δ` olduğunu
gösterir.

**S9. Toplam kuralı `Σy = (Σx)(Σh)` neden geçerlidir?**
Tüm `n` üzerinden toplarsak `Σ_n Σ_k x[k]h[n−k]` elde edilir. `h`'nin tüm
elemanlarının toplamı `Σh` olduğundan bu, `(Σx)(Σh)` olur. Enerji için ise
Young eşitsizliği geçerlidir; projede isteğe bağlı olarak raporlanır.

### Sistem özellikleri

**S10. Nedensel sistemde `h[n]` neden `n < 0`'da sıfırdır?**
Nedensellik, çıkışın gelecekteki girişlere bağlı olmamasıdır. `y[n]`, `x[n−k]`
terimlerini `k ≥ 0` için kullanır; `h[n−k]`'nın `n−k < 0` bölgesi geleceğe
karşılık gelir. Dolayısıyla `h[n] = 0` olmalıdır, `n < 0`.

**S11. BIBO kararlılık koşulu neden `Σ|h| < ∞`?**
Sınırlı her giriş `|x[n]| ≤ B_x` için `|y[n]| ≤ B_x Σ|h[k]|` olur. Toplam
sonluysa çıkış da sınırlıdır. Tersine, toplam ıraksarsa uygun bir sınırlı giriş
seçilerek çıkış büyütülebilir. Bu yüzden koşul gerek ve yeterlidir.

**S12. FIR ile IIR nasıl ayırt edilir?**
Dürtü yanıtı sonlu uzunluktaysa FIR, sonsuzsa IIR'dir. Projede sonlu `h`
dizileri FIR'dır; ifadeden üretilen kesik diziler "kesik dizi nedeniyle FIR
gibi temsil edilir" uyarısıyla raporlanır.

**S13. Belleksizlik nasıl kontrol edilir?**
Sistem yalnızca o anki girişe bağlıysa belleksizdir; bu, `h[n] = 0` (`n ≠ 0`)
olması demektir. Yani `h` yalnızca `n = 0`'da sıfırdan farklı olabilir.

### Yöntemler ve sayısal konular

**S14. Dairesel ile doğrusal konvolüsyon farkı nedir?**
Dairesel konvolüsyon `L` noktalı periyodik kabul eder; sonuç `L`'ye göre
"döner". `L ≥ N + M − 1` seçilirse sıfır dolgusu taşmayı önler ve sonuç
doğrusal konvolüsyona eşit olur. `L < N + M − 1` ise kuyruk başa sarar; buna
zaman aliasing'i denir.

**S15. FFT yöntemi ne zaman daha hızlıdır, küçük sinyallerde neden yavaş
olabilir?**
FFT `O(L log L)`, doğrudan toplam `O(N·M)`'dir. `N·M` büyüdükçe FFT kazanır.
Küçük sinyallerde FFT'nin sabit kurulum maliyeti (dolgu, dönüşüm, çarpma, ters
dönüşüm) baskın gelir; bu yüzden doğrudan yöntem daha hızlı olabilir. Projede
"otomatik" yöntem `N·M > 4096` ise FFT seçer.

**S16. Frekans alanında konvolüsyon neden çarpmaya dönüşür?**
DTFT'de `y = x * h` ise `Y(e^{jω}) = X(e^{jω})H(e^{jω})`. Zaman alanındaki
konvolüsyon, frekans alanında noktasal çarpımdır; bu, DFT/FFT ile hızlı
hesaplamanın temelidir.

**S17. FFT'de yuvarlama hatası nereden gelir?**
Kayan noktalı toplama ve çarpma sırasında oluşan yuvarlama, özellikle büyük
`L` ve geniş dinamik aralıkta birikir. Bu yüzden testlerde FFT için göreli
tolerans (`1e-8`) doğrudan yöntemden (`1e-9`) daha gevşektir; gerekçe
belgelenmiştir.

**S18. Toeplitz yöntemi neden `O(N²·M)` kurulum maliyeti taşır?**
`h`'den `(N+M−1) × N` boyutlu bir Toeplitz matrisi kurulur; bu matrisin
eleman sayısı `O(N·M)`'dir ve `x` ile çarpımı `O(N·M)`'dir. Kurulum ve bellek
maliyeti büyük sinyallerde dezavantajdır; eğitim amacıyla doğrusal cebir
yorumunu göstermek için kullanılır.

**S19. Hangi yöntemi varsayılan seçtiniz, neden?**
Çekirdek API'de varsayılan `dogrudan`'dır; en yalın, en kolay açıklanabilir ve
referans niteliğindedir. Arayüzde ise kullanıcıya `otomatik` sunulur; küçük
sinyallerde doğrudan, büyüklerde FFT seçilerek pratik hız elde edilir.

### Güvenlik ve yazılım tasarımı

**S20. Kodda `eval` neden kullanmadınız?**
`eval`/`exec`, kullanıcı girdisiyle keyfi kod çalıştırma riski taşır. Bunun
yerine `ast` ile ifadeyi ayrıştırıp yalnızca beyaz listedeki düğümleri (sayı,
`n`, işleçler, izinli fonksiyonlar) kabul ediyoruz. `__import__`, dosya
erişimi, attribute zinciri, lambda ve comprehension reddedilir; ayrıca ifade
uzunluğu, iç içelik derinliği ve üs büyüklüğü sınırlandırılır.

**S21. Hesaplama katmanını neden arayüzden ayırdınız?**
Aynı kodun arayüz, testler ve rapor üretici tarafından paylaşılmasını sağlar.
`konvolusyon/` paketi `tkinter` veya `matplotlib` içe aktarmaz; bu,
`test_paket_bagimsiz.py` ile otomatik denetlenir. Katman ayrımı test
edilebilirliği ve yeniden kullanılabilirliği artırır.

**S22. Uzun hesaplarda arayüz neden donmuyor?**
Hesaplama `threading` ile arka planda çalışır; sonuçlar ana iş parçacığına
kuyruk ve `after` kalıbıyla aktarılır. Tkinter'e yalnızca ana iş parçacığından
dokunulur. İlerleme çubuğu ve "İptal" butonu bulunur.

### Sürekli zaman ve Katman C

**S23. Sürekli zaman konvolüsyonunu nasıl yaklaşıkladınız?**
`y(t) = ∫x(τ)h(t−τ)dτ` integralini `y[k] ≈ Δ·Σ_i x[i]h[k−i]` toplamıyla
yaklaşıkladık. `Δ` küçüldükçe hata azalır; dikdörtgen–dikdörtgen örneğinde
maksimum hatanın `Δt` mertebesinde olduğu ölçülmüştür (0,5 → 0,01).

**S24. Fark denklemi ile dürtü yanıtı arasındaki ilişki nedir?**
`Σ a_k y[n−k] = Σ b_m x[n−m]` fark denkleminin sıfır başlangıç koşullu dürtü
yanıtı `h[n]`, sistemin LTI tanımını verir. IIR sistemlerde `h` sonsuzdur;
sonlu kesme ile konvolüsyon ancak yaklaşık sonuç verir. Projede bu kesme hatası
gösterilir.

**S25. Ters konvolüsyon neden sayısal olarak kararsızdır?**
`y = x * h`'den `x`'i geri bulmak, `H(e^{jω})`'nın sıfıra yakın olduğu
frekanslarda gürültüyü aşırı büyütür. Gürültüsüz durumda tam sonuç elde
edilir; gürültülü durumda problem kötü koşullu hale gelir. Arayüz bu uyarıyı
gösterir.

### Test ve doğrulama

**S26. Testleriniz neyi kanıtlıyor?**
Beş yöntemin `np.convolve` ile tolerans içinde aynı sonucu verdiğini, cebirsel
özelliklerin rastgele sinyallerde sağlandığını, sınır durumlarının (tek
eleman, tümü sıfır, NaN/Inf, çok uzun) doğru ele alındığını, güvenlik
filtresinin saldırıları reddettiğini ve arayüzün başsız ortamda açılıp
kapandığını kanıtlar. 470 test, %92 dal kapsamı.

**S27. Sayısal hata nerede ortaya çıkar?**
Kayan noktalı toplama/çarpma, özellikle FFT ve büyük genliklerde yuvarlama
hatası üretir; çok büyük/çok küçük genliklerde taşma/alt taşma uyarısı verilir.
Testlerde yöntem bazlı tolerans kullanılır.

**S28. Raporunuzdaki sayılar gerçek mi?**
Evet. Tüm şekil ve tablolar `rapor_uretici/` betikleri tarafından gerçek
hesaplamalardan üretilir; Ek-A kaynak kodu doğrudan dosyalardan okunur. Sürekli
zaman tablosundaki hata değerleri (0,5 … 0,01) çalıştırılan koddan gelir.

### Demo ve genel

**S29. Demoda yanlış gidebilecek ne var, B planınız?**
En büyük risk, Tkinter'in başsız ortamda açılmaması veya ekran görüntüsü
aracının çalışmamasıdır. B planı: `python -c` ile çekirdek API'den aynı
sonuçları göstermek, rapor PDF'indeki gerçek ekran görüntülerini kullanmak ve
`pytest -q` çıktısını canlı göstermek. Animasyon donarsa `after` zamanlayıcısı
sıfırlanır; arayüz kapatılırken zamanlayıcı iptal edilir.

**S30. Projenin en zayıf yönü nedir?**
Sürekli zaman ve IIR analizleri sonlu kesme/örnekleme ile yaklaşıktır; ayrıca
performans ölçümleri makineye bağlıdır. Bunlar raporda sınırlılık olarak
açıkça belirtilmiştir. Çekirdek konvolüsyon ise referans uygulamalarla test
edilmiş, güvenilir durumdadır.

**S31. Geliştirirken yapay zeka kullandınız mı?**
Evet. Bu, raporun ön bölümündeki "Yapay Zeka Kullanım Beyanı" sayfasında ve
`docs/YAPAY_ZEKA_BEYANI.md` dosyasında açıkça belirtilmiştir. Yapay zeka;
kod iskeleti, testler, hata ayıklama ve rapor metninin düzenlenmesinde
kullanılmıştır. Üretilen kod ve metinler tarafımdan incelenmiş, testler
çalıştırılmış ve sonuçlar doğrulanmıştır. Nihai teslimin sorumluluğu bendedir.

---

## 5. "Kodun neresine bakmam gerekir?" — modül–işlev haritası

| Konu | Dosya | Ana fonksiyon / sınıf |
|---|---|---|
| Sinyal modeli | `konvolusyon/sinyal.py` | `Sinyal`, `kaydir`, `cevir`, `kirp` |
| Beş yöntem | `konvolusyon/cekirdek.py` | `konvolusyon`, `konvolusyon_dogrudan`, `_vektor`, `_toeplitz`, `_dairesel`, `_fft` |
| Hazır sinyaller | `konvolusyon/sinyaller.py` | `birim_darbe`, `basamak`, `ussel`, `sinus`, `ifadeden` |
| Güvenli ifade | `konvolusyon/ifade.py` | `degerlendir`, AST beyaz listesi |
| Girdi ayrıştırma | `konvolusyon/dogrulama.py` | `metinden_sinyal`, orijin işareti |
| Özellik doğrulama | `konvolusyon/ozellikler.py` | `hepsini_dogrula`, `degisme`, `birlesme` |
| LTI analizi | `konvolusyon/lti.py` | `lti_analizi`, `dtft`, `basamak_yaniti` |
| Performans | `konvolusyon/performans.py` | `karsilastir`, `tarama` |
| Dosya G/Ç | `konvolusyon/dosya_io.py` | `sinyal_csv_yaz`, `oturum_kaydet`, `wav_oku/yaz` |
| Bloklu konvolüsyon | `konvolusyon/bloklu.py` | `bindirme_toplama`, `bindirme_saklama` |
| Fark denklemi | `konvolusyon/fark_denklemi.py` | `fark_denklemi_coz`, `durtu_yaniti` |
| Bağlantılar | `konvolusyon/baglanti.py` | `seri_baglanti`, `paralel_baglanti`, `geri_besleme` |
| Ters konvolüsyon | `konvolusyon/dekonvolusyon.py` | `dekonvolusyon` |
| Korelasyon | `konvolusyon/korelasyon.py` | `capraz_korelasyon`, `oz_korelasyon` |
| Sürekli zaman | `konvolusyon/sureklizaman.py` | `surekli_konvolusyon`, `analitik_yakinlasma` |
| 2B konvolüsyon | `konvolusyon/konvolusyon2b.py` | `konvolusyon2b`, `BULANIKLASTIRMA` |
| Ses | `konvolusyon/ses.py` | `fir_filtrele`, `hareketli_ortalama_cekirdegi` |
| Ana pencere | `arayuz/ana_pencere.py` | `AnaPencere`, menü, tema, kısayol |
| Sekme 1 | `arayuz/sekme_konvolusyon.py` | giriş, hesapla, 3 grafik, tablo |
| Sekme 2 | `arayuz/sekme_animasyon.py` | flip-and-slide zamanlayıcısı |
| Sekme 3–6 | `arayuz/sekme_*.py` | özellik, LTI, karşılaştırma, ek araçlar |
| Rapor üretimi | `rapor_uretici/rapor_olustur.py` | `main`, bölüm fonksiyonları |

---

## 6. Demo senaryosu (3–5 dakika)

1. `python main.py` ile arayüzü aç.
2. Sekme 1'de örnek listesinden "Dikdörtgen * dikdörtgen" seç; `Hesapla`.
   Üç grafikte üçgen çıkışı, durum çubuğunda yöntem/süre/uzunluk göster.
3. Yöntemi "FFT" yapıp tekrar hesapla; sonucun aynı olduğunu, sürenin
   değiştiğini göster.
4. Sekme 2'de "Oynat" ile flip-and-slide animasyonunu çalıştır; bir adımda
   sayısal dökümü oku.
5. Sekme 3'te "Hepsini Doğrula" ile on bir özelliğin ✓ çıktığını göster.
6. Sekme 4'te hareketli ortalama sisteminin nedensel/kararlı/FIR olduğunu ve
   DTFT genlik yanıtını göster.
7. Sekme 5'te kısa bir uzunluk taraması çalıştır; log-log grafikte FFT'nin
   büyük uzunlukta öne geçtiğini göster.
8. Sekme 6'da sürekli zaman yaklaşımını ve 2B görüntü konvolüsyonunu göster.
9. Kapanış: `test_sonuclari.txt` ve `rapor.pdf`'e işaret et.

---

## 7. Demo B planı

| Risk | Belirti | B planı |
|---|---|---|
| Tkinter açılmıyor (başsız ortam) | `no display name` hatası | Çekirdek API'yi `python -c` ile göster; rapor PDF'indeki ekran görüntülerini kullan |
| Animasyon donuyor | Adımlar ilerlemiyor | "Sıfırla" + tek adım ileri; gerekirse sekmeyi kapatıp yeniden aç |
| Uzun tarama yavaş | İlerleme çubuğu takılıyor | "İptal" ile durdur; daha küçük uzunluk seç |
| Ekran görüntüsü alınamıyor | `mss` hatası | Rapor şekilleri zaten `ornek_ciktilar/rapor/` altında |
| Word/PDF açılmıyor | Dosya kilitli | Word'ü kapat; `rapor_olustur.py --mevcut` ile yeniden üret |

---

## 8. Teslim öncesi öğrenci kontrol listesi

- [ ] Kapakta `[Ad Soyad]`, `[Öğrenci No]`, `[Öğretim Üyesi]`, `[Üniversite]`
      alanlarını gerçek bilgilerle doldur.
- [ ] Hocanın ek şartlarını (sayfa limiti, kaynak biçimi) kontrol et.
- [ ] Kodu satır satır okuyup her modülü bir cümleyle açıklayabildiğinden emin ol.
- [ ] Demo provasını bir kez baştan sona yap.
- [ ] `python -m pytest -q` ve `python main.py` komutlarını temiz ortamda dene.
- [ ] Raporu PDF olarak açıp sayfa taşması/boş sayfa kontrolü yap.
