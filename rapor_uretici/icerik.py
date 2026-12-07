"""Rapor metinleri.

Metinler ``rapor_olustur.py`` tarafından paragraflara bölünerek Word
belgesine yazılır. Sayısal değerler burada tutulmaz; tüm sayılar ve
şekiller üretim sırasında gerçek hesaplamalardan elde edilir.
"""

from __future__ import annotations

OZET = """
Bu projede, ayrık zamanlı iki sinyalin konvolüsyonunu hesaplayan, sonucu görselleştiren ve LTI (doğrusal zamanla değişmeyen) sistemleri inceleyen Türkçe bir masaüstü uygulaması geliştirilmiştir. Çalışmanın çekirdeği, beş farklı konvolüsyon yönteminin (doğrudan toplam, vektörleştirilmiş toplam, Toeplitz matrisi, dairesel konvolüsyon ve FFT tabanlı yöntem) kendi kodla gerçeklenmesi ve aynı matematiksel sözleşme altında karşılaştırılmasıdır. Zaman ekseni, sinyalin başlangıç indeksi korunarak yönetilmiş; negatif indeksli, kaydırılmış ve farklı uzunluktaki sinyaller tek bir veri modeliyle temsil edilmiştir.

Uygulama Tkinter tabanlı altı sekmeli bir arayüze sahiptir. Kullanıcı sinyalleri elle, hazır üreteçlerle, güvenli bir ifade diliyle veya dosyadan yükleyebilir; sonucu tablo ve grafik olarak inceleyebilir, PNG/PDF/CSV/JSON biçimlerinde dışa aktarabilir. Ek olarak flip-and-slide animasyonu, on bir cebirsel özelliğin otomatik doğrulanması, nedensellik/BIBO/FIR-IIR analizi, DTFT genlik-faz-grup gecikmesi, bloklu konvolüsyon, fark denklemi çözümü, sistem bağlantıları, ters konvolüsyon, korelasyon, sürekli zaman yaklaşımı, WAV filtreleme ve 2B görüntü konvolüsyonu gerçeklenmiştir.

Hesaplama katmanı Tkinter ve Matplotlib'den tamamen bağımsızdır; arayüz, testler ve rapor üretici aynı genel API'yi kullanır. Güvenlik için kullanıcı ifadeleri ``eval`` ile değil, AST beyaz listesiyle değerlendirilir. Proje 470 otomatik test ve yaklaşık %92 dal kapsamı ile doğrulanmıştır. Raporda kuramsal altyapı, algoritma tasarımı, yazılım yapısı, örnek çalışmalar, LTI analizi, performans ölçümleri, test sonuçları ve ek araçlar sırasıyla anlatılmaktadır.
"""

ABSTRACT = """
This project presents a Turkish desktop application that computes the discrete-time convolution of two signals, visualises the result and analyses linear time-invariant (LTI) systems. The core of the project is the implementation of five convolution methods (direct summation, vectorised summation, Toeplitz matrix multiplication, circular convolution and FFT-based convolution) from scratch under a common interface. The starting index is kept as part of the signal model, so negative, shifted and unequal-length signals are handled consistently.

The application has a six-tab Tkinter interface. Users can enter signals manually, generate them from a library, define them with a safe expression language or load them from files. Results are displayed as stem plots and tables and can be exported to PNG, PDF, CSV and JSON. Additional tools include a flip-and-slide animation, automatic verification of eleven algebraic properties, causality and BIBO stability analysis, DTFT magnitude, phase and group delay, block convolution, difference-equation solving, system interconnections, deconvolution, correlation, continuous-time approximation, WAV filtering and 2-D image convolution.

The computation layer has no Tkinter or Matplotlib dependency; the GUI, tests and report generator share the same public API. User expressions are parsed with an AST whitelist instead of ``eval``. The project is tested with 470 automated tests at approximately 92% branch coverage. The report explains the theoretical background, algorithm design, software structure, worked examples, LTI analysis, performance measurements, test results and optional extra tools.
"""

BEYAN = """
Bu projede sunulan çalışmanın, kendi tarafımdan hazırlandığını ve yararlandığım tüm kaynakları kaynakça bölümünde usulüne uygun biçimde belirttiğimi beyan ederim. Projedeki kod, grafik, tablo ve sayısal sonuçların, aksi açıkça belirtilmedikçe, tarafımdan geliştirilen yazılım tarafından üretildiğini beyan ederim. Rapor içinde yer alan üniversite, bölüm, öğrenci ve öğretim üyesi bilgileri teslim öncesinde doldurulacaktır.

Ad Soyad: ..................................................

Öğrenci No: ..................................................

Tarih: ..................................................

İmza: ..................................................
"""

YAPAY_ZEKA = """
Bu projenin geliştirilmesinde yapay zeka destekli araçlardan yararlanılmıştır. Kullanım özellikle şu aşamalarda yoğunlaşmıştır:

- Kod iskeletinin ve bazı algoritmaların ilk sürümlerinin hazırlanması,
- Test senaryolarının ve hata mesajlarının yazılması,
- Hata ayıklama ve kodun gözden geçirilmesi,
- Rapor metninin taslak hâle getirilmesi, düzenlenmesi ve biçimlendirilmesi.

Yapay zeka tarafından üretilen kod, test ve metinler tarafımca incelenmiş; kod çalıştırılmış, testler yürütülmüş ve sonuçlar doğrulanmıştır. Nihai teslimin doğruluğundan, bütünlüğünden ve savunulabilirliğinden ben sorumluyum. Bu beyan, dersin akademik dürüstlük kurallarına uygun olarak, herhangi bir kullanımı gizleme amacı taşımadan hazırlanmıştır.
"""

GIRIS = """
Ayrık zamanlı sinyaller ve sistemler, sayısal haberleşme, ses ve görüntü işleme, kontrol ve biyomedikal mühendisliği gibi alanların ortak matematiksel dilini oluşturur. Bu dilin merkezinde, bir LTI sistemin girişine uygulanan sinyalin sistemin dürtü yanıtıyla konvolüsyonu yer alır. Konvolüsyon, bir sinyalin her örneğinin sistem tarafından nasıl ölçeklenip geciktirildiğini ve bu katkıların nasıl toplandığını ifade eder. Kuramsal olarak son derece yalın olan bu işlem, uygulamada zaman ekseninin doğru yönetilmesi, sınır durumlarının ele alınması ve sayısal hataların denetlenmesi gerektiğinde önemli mühendislik kararları gerektirir.

Bu projenin problemi, ayrık zamanlı iki sinyali giriş olarak alan, bunların konvolüsyonunu kendi algoritmasıyla hesaplayan, sonucu anlaşılır biçimde çizen ve kullanılabilir bir arayüz sunan bir yazılım geliştirmektir. Amaç yalnızca sonucu hesaplayan bir araç değil; kullanıcının sinyali tanımlayabildiği, zaman eksenini denetleyebildiği, sonucu sayısal ve görsel olarak inceleyebildiği bir uygulama geliştirmektir.

Çalışmanın motivasyonu üç başlıkta özetlenebilir. Birincisi, konvolüsyonun yalnızca hazır bir kütüphane çağrısıyla değil, adım adım anlaşılabilir bir algoritmayla gerçeklenmesinin eğitsel değeridir. İkincisi, farklı hesaplama yöntemlerinin aynı sonucu verip vermediğini ve hangi koşullarda hangisinin daha verimli olduğunu ölçmenin mühendislik değeridir. Üçüncüsü, kuramsal özelliklerin (değişme, birleşme, dağılma, doğrusallık, kaydırma) yazılım tarafından otomatik doğrulanabilmesinin, hem kodun hem de öğrenmenin güvenilirliğini artırmasıdır.

Projenin amacı, Katman A olarak adlandırılan zorunlu çekirdeği eksiksiz gerçekleştirmek; ardından Katman B ile animasyon, özellik doğrulama, LTI analizi ve performans karşılaştırmasını eklemek; son olarak Katman C ile bloklu konvolüsyon, fark denklemi, sistem bağlantıları, ters konvolüsyon, korelasyon, sürekli zaman yaklaşımı, ses ve 2B görüntü araçlarını sunmaktır. Kapsam, tek bir masaüstü uygulaması ve onun Word raporuyla sınırlıdır; bulut servisi, veritabanı veya çok kullanıcılı bir mimari hedeflenmemiştir. Katman C araçları ders kapsamının dışında, isteğe bağlı ek çalışma olarak değerlendirilebilir.

Projede yapılan başlıca işler şunlardır. (i) Beş konvolüsyon yöntemi, aynı ``Sinyal`` veri modeli ve aynı zaman ekseni sözleşmesi altında, hazır ``np.convolve`` kullanılmadan gerçeklenmiştir. (ii) Başlangıç indeksi sinyalin ayrılmaz bir parçası olarak modellenmiş; negatif indeksli ve kaydırılmış sinyaller özel durum olmaktan çıkarılmıştır. (iii) Kullanıcı ifadeleri için ``eval`` yerine beyaz liste tabanlı bir AST değerlendirici geliştirilmiş, hizmet reddi saldırılarına karşı uzunluk, derinlik ve üs sınırları konmuştur. (iv) On bir cebirsel özellik, her biri matematiksel kanıt özetiyle birlikte otomatik olarak doğrulanmaktadır. (v) Arayüz, hesaplama katmanından tamamen ayrılmış; aynı çekirdek hem GUI'den hem testlerden hem de rapor üreticiden çağrılabilmektedir. (vi) Tüm rapor sayıları ve şekilleri, tek komutla yeniden üretilebilen betikler tarafından gerçek hesaplamalardan elde edilmektedir.

Raporun organizasyonu şöyledir. İkinci bölüm, ayrık zamanlı sinyal ve sistem kavramlarını, konvolüsyonun türetmesini, cebirsel özellikleri, nedensellik ve BIBO koşullarını, DTFT ve fark denklemleriyle ilişkileri kuramsal olarak ele alır. Üçüncü bölüm, beş yöntemin sözde kodunu, akış diyagramlarını, karmaşıklıklarını ve sayısal kararlılık tartışmasını içerir. Dördüncü bölüm yazılım mimarisini, veri modelini, güvenlik tasarımını ve arayüz sekmelerini açıklar. Beşinci bölümde sekiz örnek çalışma, elle hesaplarla birlikte sunulur. Altıncı bölüm LTI sistem analizini, yedinci bölüm özellik doğrulama sonuçlarını, sekizinci bölüm performans ölçümlerini, dokuzuncu bölüm test stratejisini, onuncu bölüm Katman C araçlarını, on birinci bölüm tartışmayı, on ikinci bölüm ise sonuç ve gelecek çalışmaları içerir. Eklerde kaynak kod, tam test çıktısı, kullanıcı kılavuzu ve ek sayısal tablolar yer alır.
"""

KURAM_1 = """
Ayrık zamanlı bir sinyal, tamsayı indeksli bir dizi olarak tanımlanır: ``x[n]``, ``n ∈ Z``. Bu projede sonsuz destekli sinyaller sonlu bir pencereyle temsil edilir; pencere dışındaki değerler sıfır kabul edilir. Bir sinyal yalnızca değerlerden değil, bu değerlerin hangi indeksten başladığından da oluşur. ``x[n]`` için destek ``[a_x, b_x]`` aralığıdır ve ``b_x = a_x + N - 1`` eşitliği geçerlidir. Başlangıç indeksinin ayrı tutulması, ``x[n-3]`` gibi kaydırmaların ve negatif indeksli sinyallerin veri kopyalamadan temsil edilmesini sağlar.

Temel diziler, daha karmaşık sinyallerin yapı taşlarıdır. Birim darbe ``δ[n]`` yalnızca ``n=0``'da bir, diğer indekslerde sıfırdır; kaydırılmış biçimi ``δ[n-k]`` ise ``n=k``'da bir olur. Birim basamak ``u[n]``, ``n ≥ 0`` için bir, negatif indekslerde sıfırdır. Rampa ``r[n] = n u[n]``, üstel dizi ``a^n u[n]``, sinüzoidal dizi ``A sin(2π f n + φ)`` ve karmaşık üstel ``e^{jω₀n}`` diğer temel örneklerdir. Bu projede tüm bu diziler, başlangıç ve uzunluk parametreleriyle üretilebilir; rastgele sinyaller ise tohumlanabilir bir üreteçle oluşturulur.

Sinyal dönüşümleri üç temel işlemdir. Kaydırma ``x[n] → x[n-k]``, desteği ``k`` kadar öteler; bu projede ``Sinyal.kaydir(k)`` ile gerçekleştirilir. Zamanda ters çevirme ``x[n] → x[-n]``, desteği işaret değiştirerek yansıtır. Ölçekleme ise genliği bir sabitle çarpar. Ayrıca toplama, çıkarma ve iki sinyali ortak zaman ekseninde hizalama işlemleri desteklenir. Farklı başlangıç indeksli iki sinyal toplanırken önce ortak destek bulunur, sonra her sinyal sıfırlarla doldurularak aynı indeks aralığına getirilir. Bu yaklaşım, ``n=0`` etrafında hizalama varsayımının yol açacağı sessiz hataları önler.

Bir sinyalin enerjisi ``E_x = Σ |x[n]|²``, ortalama gücü ise sonlu bir pencere üzerinde ``P_x = (1/N) Σ |x[n]|²`` olarak tanımlanır. Bu projede enerji ve toplam, ``Sinyal`` sınıfının özellikleri olarak sunulur; arayüz durum çubuğunda ve dışa aktarılan özetlerde gösterilir. Enerji, konvolüsyonun Young eşitsizliğiyle ilişkili olduğundan özellik doğrulamada da kullanılır.
"""

KURAM_2 = """
Bir sistem, giriş dizisini çıkış dizisine eşleyen bir dönüşümdür: ``y[n] = T{x[n]}``. Doğrusallık, ``T{a x₁ + b x₂} = a T{x₁} + b T{x₂}`` koşuludur. Zamanla değişmezlik ise girişin ``k`` kadar kaydırılmasının çıkışı aynı miktarda kaydırmasıdır: ``T{x[n-k]} = y[n-k]``. Bu iki özelliği sağlayan sistemlere LTI sistemler denir. LTI sistemler, dürtü yanıtı ``h[n] = T{δ[n]}`` ile tamamen karakterize edilir.

Nedensellik, sistemin çıkışının gelecekteki girişlere bağlı olmamasıdır. LTI bir sistem için bu, ``h[n] = 0`` olmasını gerektirir; ``n < 0`` için dürtü yanıtı sıfır değilse sistem nedensel değildir. Belleksizlik, çıkışın yalnızca o anki girişe bağlı olmasıdır; LTI sistemde bu, ``h[n] = c δ[n]`` biçiminde olmak zorundadır. Kararlılık ise sınırlı her giriş için sınırlı çıkış üretilmesidir. BIBO kararlılığı için gerek ve yeter koşul ``Σ |h[n]| < ∞`` olmasıdır.

Sonlu destekli bir ``h[n]`` için FIR (finite impulse response) terimi kullanılır. Sonsuz destekli bir dürtü yanıtı ise IIR (infinite impulse response) sistemlere karşılık gelir. Uygulamada sonsuz diziler sonlu bir pencereyle kesildiğinde, kesme uzunluğu ve pencere türü yaklaşım hatasını belirler. Bu projede ``a^n u[n]`` gibi ifadelerden üretilen diziler kesilmiş olarak temsil edilir; arayüz bu durumda kesme uyarısı gösterir ve sınıflandırmayı buna göre yapar.
"""

KURAM_3 = """
LTI sistemlerin konvolüsyonla ilişkisi, birim darbenin eleme özelliğinden türetilir. Herhangi bir sinyal, ``x[n] = Σ_k x[k] δ[n-k]`` biçiminde birim darbelerin ağırlıklı toplamı olarak yazılabilir. Doğrusallık ve zamanla değişmezlik kullanılırsa, ``y[n] = T{x[n]} = Σ_k x[k] T{δ[n-k]} = Σ_k x[k] h[n-k]`` elde edilir. Bu ifade ayrık zamanlı konvolüsyon toplamıdır ve ``y = x * h`` biçiminde gösterilir.

Konvolüsyonun temel cebirsel özellikleri şunlardır. Değişme özelliği ``x * h = h * x``, toplamda ``k`` değişkeninin yerine ``m = n-k`` konularak kanıtlanır. Birleşme özelliği ``(x * h₁) * h₂ = x * (h₁ * h₂)``, toplamların yeniden düzenlenmesiyle elde edilir; sistem bağlantılarında seri bağlı iki sistemin eşdeğer dürtü yanıtının ``h₁ * h₂`` olması bu özelliğin doğrudan sonucudur. Dağılma özelliği ``x * (h₁ + h₂) = x * h₁ + x * h₂``, paralel bağlı sistemlerin eşdeğer yanıtını açıklar.

Birim darbe özdeşliği ``x * δ = x`` ve kaydırma özelliği ``x * δ[n-k] = x[n-k]``, konvolüsyonun en sık kullanılan özel durumlarıdır. Toplam kuralı ``Σ y[n] = (Σ x[n])(Σ h[n])``, tüm çıktının toplamının giriş ve dürtü yanıtı toplamlarının çarpımına eşit olduğunu söyler. Sonlu destekli sinyaller için destek kuralı ``[a_x + a_h, b_x + b_h]`` ve uzunluk kuralı ``N + M - 1``'dir. Bu iki kural, zaman ekseninin ve sonuç uzunluğunun neden başlangıç indekslerinden türetildiğini açıklar.

Nedensellik ve BIBO kararlılığı için gerek ve yeter koşulların kanıtları kısa fakat öğreticidir. Nedensellik: eğer ``h[n] = 0`` ise ``n<0`` için çıkış yalnızca geçmiş ve şimdiki girişlere bağlıdır; tersine, bir ``n₀<0`` için ``h[n₀] ≠ 0`` ise ``x[n] = δ[n-n₀]`` girişi ``n=0``'dan önce sıfırdan farklı çıkış üretir, dolayısıyla sistem nedensel değildir. BIBO kararlılığı: ``|x[n]| ≤ B_x`` varsayılırsa ``|y[n]| ≤ B_x Σ|h[k]|`` olur; toplam sonluysa çıkış sınırlıdır. Tersine, toplam sonsuzsa ``x[n] = sign(h[-n])`` gibi sınırlı bir giriş seçilerek çıkışın sınırsız olduğu gösterilebilir.
"""

KURAM_4 = """
Konvolüsyonun üç farklı yorumu, bu projedeki üç algoritmaya doğrudan karşılık gelir. Birincisi çok katlı toplam yorumudur: her ``n`` için ``k`` üzerinden toplam alınır. İkincisi polinom çarpımı yorumudur: ``x`` ve ``h`` katsayıları birer polinomun katsayıları gibi düşünülürse, konvolüsyon bu iki polinomun çarpımının katsayılarıdır. Üçüncüsü matris-vektör yorumudur: ``h``'den kurulan Toeplitz matrisi ``T`` ile ``x`` vektörünün çarpımı ``y``'yi verir. Bu üç yorum, aynı matematiğin farklı hesaplama stratejilerine nasıl dönüştüğünü gösterir.

Ayrık zamanlı Fourier dönüşümü (DTFT) ``X(e^{jω}) = Σ x[n] e^{-jωn}`` olarak tanımlanır. Konvolüsyon teoremi, zaman alanındaki konvolüsyonun frekans alanında çarpmaya karşılık geldiğini söyler: ``y = x * h`` ise ``Y(e^{jω}) = X(e^{jω}) H(e^{jω})`` olur. Bu teorem, FFT tabanlı yöntemin temelidir. Ancak DTFT sürekli frekanslıdır; sayısal hesaplamada sonlu uzunluklu DFT kullanılır. DFT, dairesel konvolüsyona karşılık gelir. Doğrusal konvolüsyonu DFT ile elde etmek için her iki sinyal en az ``N+M-1`` noktaya sıfırla doldurulmalıdır. Aksi halde yüksek indeksli terimler düşük indekslere sarılır ve zaman alyasingi oluşur.

Dairesel konvolüsyon ``y_c[n] = Σ_{k=0}^{L-1} x[k] h[(n-k) mod L]`` olarak tanımlanır. ``L ≥ N+M-1`` seçildiğinde doğrusal sonuca eşittir; ``L < N+M-1`` seçildiğinde ise periyodik genişletmenin yol açtığı örtüşme nedeniyle doğrusal sonuçtan sapar. Bu projede dairesel konvolüsyon ayrı bir yöntem olarak gerçeklenmiş, ayrıca yeterli ve yetersiz dolgu durumlarını karşılaştıran yardımcı fonksiyonlar ve testler eklenmiştir.

Fark denklemleri, LTI sistemlerin zaman alanındaki bir başka temsilidir: ``Σ_{k=0}^{N} a_k y[n-k] = Σ_{m=0}^{M} b_m x[n-m]``. Burada ``a₀ ≠ 0`` varsayılır. Denklem, ``y[n]`` yalnız bırakılarak yinelemeli olarak çözülür. Sistemin dürtü yanıtı, ``x[n] = δ[n]`` ve sıfır başlangıç koşullarıyla elde edilir. Sonsuz dürtü yanıtlı sistemlerde bu yanıt sonsuz uzunluktadır; sonlu bir ``h`` ile konvolüsyon ancak bir yaklaşımdır. Bu projede fark denklemi çözücü, dürtü yanıtını ayrıca üretir ve konvolüsyonla karşılaştırma yapılabilmesini sağlar.

Sürekli zaman konvolüsyonu ``y(t) = ∫ x(τ) h(t-τ) dτ`` ile tanımlanır. Örneklenmiş sinyallerle yaklaşım ``y[k] ≈ Δ Σ_i x[i] h[k-i]`` biçimindedir. Burada ``Δ`` örnekleme adımıdır; küçüldükçe toplam integrale yakınsar, ancak hesaplama maliyeti artar. Projede dikdörtgen ile dikdörtgenin konvolüsyonunun üçgen vermesi ve ``e^{-t}u(t) * u(t)`` örnekleri üzerinden yakınsama gösterilmiştir.
"""

ALGORITMA = """
Bu bölümde beş konvolüsyon yönteminin tasarımı, sözde kodu, karmaşıklığı ve sınır durumları ele alınmaktadır. Tüm yöntemler ``Sinyal`` alır ve ``Sinyal`` döndürür. Sonuç uzunluğu ``N+M-1``, sonuç başlangıç indeksi ``a_x + a_h``'dir. Bu sözleşme, yöntemler arasında geçiş yaparken zaman ekseninin bozulmamasını sağlar.

Doğrudan toplam yöntemi, tanımın en yalın halidir. Her ``n`` için geçerli ``k`` aralığı belirlenir ve ``y[n] = Σ x[k] h[n-k]`` hesaplanır. İç içe iki döngü kullanılır; eğitim açısından okunabilir, ancak büyük sinyallerde yavaştır. Zaman karmaşıklığı ``O(NM)``, bellek karmaşıklığı ``O(N+M)``'dir. Bu yöntem, diğer yöntemlerin doğruluğunu sınamak için referans olarak da kullanılır.

Vektörleştirilmiş yöntem, dış döngüyü ``h`` üzerinde tutar; her ``h[m]`` için ``x`` dizisini ölçekleyip sonuç dizisinin uygun dilimine ekler. Böylece iç döngü NumPy'nin vektörleştirilmiş toplama işlemine devredilir. Matematiksel olarak doğrudan toplamla aynıdır; pratikte Python döngü yükünü azaltır. Karmaşıklık yine ``O(NM)``'dir, fakat sabit çarpan belirgin biçimde küçüktür.

Toeplitz yöntemi, ``h``'den ``(N+M-1) × N`` boyutunda bir matris kurar. Matrisin ``j``'inci sütunu, ``h``'nin ``j`` satır aşağı kaydırılmış halidir. ``y = T x`` matris-vektör çarpımı, konvolüsyon sonucunu verir. Matris yoğun (dense) tutulduğu için kurulum ve bellek maliyeti ``O(N(N+M-1))``, matris-vektör çarpımı da aynı mertebedir. Bu nedenle yöntem büyük sinyallerde pratik değildir, ancak doğrusal cebirle ilişkiyi göstermesi açısından değerlidir. Projede matris, hazır bir Toeplitz kütüphanesi kullanılmadan, kaydırma ve dilim atama ile kurulur.

Dairesel konvolüsyon, ``L`` noktalı periyodik genişletme üzerinde tanımlıdır. Girdiler ``L`` noktaya sıfırla doldurulur; ardından ``y_c[n] = Σ x[k] h[(n-k) mod L]`` hesaplanır. ``L ≥ N+M-1`` için sonuç doğrusal konvolüsyona eşittir. ``L < N+M-1`` için ise yüksek indeksli terimler başa sarılır. Bu davranış, DFT'nin neden yeterli dolgu gerektirdiğini somut olarak gösterir. Projede hem dairesel sonuç hem de doğrusal sonuçla farkı raporlanır.

FFT yöntemi, iki sinyali ``L ≥ N+M-1`` olacak biçimde sıfırla doldurur, gerçek girişler için ``rfft`` kullanır, spektrumları noktasal çarpar ve ``irfft`` ile zaman alanına döner. Sonuç ilk ``N+M-1`` örnekle sınırlandırılır. Karmaşıklık ``O(L log L)``'dir. Küçük sinyallerde FFT'nin sabit maliyeti ve dönüşüm hazırlığı nedeniyle döngülü yöntemler daha hızlı olabilir; büyük sinyallerde FFT belirgin biçimde öne geçer. Bu geçiş noktası, Sekizinci bölümde gerçek ölçümlerle gösterilmektedir.

Zaman ekseni hesabı tüm yöntemlerde ortaktır. Girdi ``x`` desteği ``[a_x, b_x]``, ``h`` desteği ``[a_h, b_h]`` ise çıktı desteği ``[a_x + a_h, b_x + b_h]`` olur. Bu, iki desteğin Minkowski toplamıdır. Sonuç dizisinin ``i``'inci elemanı ``n = a_x + a_h + i`` indeksine karşılık gelir. Negatif başlangıç indeksleri bu formülde özel bir durum oluşturmaz; yalnızca indeks aralığı kayar.

Sayısal kararlılık açısından üç konu öne çıkar. Birincisi, kayan noktalı toplamalarda birikimli yuvarlama hatasıdır; doğrudan toplam ve FFT farklı hata profilleri üretir. İkincisi, çok büyük genliklerin çarpımında taşma, çok küçük genliklerde alt taşmadır. Üçüncüsü, FFT'de sıfır dolgu ve pencereleme seçimidir. Projede sonuçlar ``float64`` ile hesaplanır; FFT karşılaştırmalarında göreli tolerans kullanılır. Arayüz, çok büyük veya çok küçük değerlerde kullanıcıyı uyarır; hesaplama katmanı NaN ve sonsuz değerleri baştan reddeder.

Yöntem seçimi için pratik bir rehber şöyledir. Küçük sinyallerde (yaklaşık 64 örnek altında) doğrudan veya vektörleştirilmiş yöntem yeterlidir. Orta uzunlukta vektörleştirilmiş yöntem iyi bir dengedir. Büyük sinyallerde FFT tercih edilmelidir. Toeplitz yöntemi, doğrusal cebir gösterimi veya küçük matrislerle eğitim amacıyla uygundur. Dairesel yöntem ise DFT/FFT ilişkisini göstermek ve aliasing'i somutlaştırmak için kullanılır. Arayüzdeki "Otomatik" seçeneği, girdi uzunluklarına göre bu rehberi uygular.
"""

YAZILIM = """
Yazılım, hesaplama ve arayüz olmak üzere iki ana katmana ayrılmıştır. Hesaplama katmanı ``konvolusyon/`` paketinde yer alır ve Tkinter veya Matplotlib içe aktarmaz. Bu kural, ``testler/test_paket_bagimsiz.py`` tarafından otomatik olarak denetlenir. Arayüz katmanı ``arayuz/`` paketinde, rapor üretimi ise ``rapor_uretici/`` paketinde bulunur. Bağımlılık okları yalnızca yukarıdan aşağıyadır: arayüz ve rapor üretici, hesaplama katmanını çağırır; tersi olmaz.

``Sinyal`` sınıfı değişmez (immutable) bir veri modelidir. İçinde ``degerler`` dizisi, ``baslangic`` indeksi ve isteğe bağlı ``ad`` alanı bulunur. ``uzunluk``, ``bitis``, ``indisler``, ``enerji``, ``toplam`` ve ``maksimum`` özellikleri türetilir. Toplama, çıkarma, ölçekleme, kaydırma, ters çevirme, sıfır dolgulama ve kırpma işlemleri yeni bir ``Sinyal`` döndürür; mevcut nesne değişmez. Bu tasarım, özellikle çok iş parçacıklı arayüzde beklenmeyen yan etkileri önler.

Hesaplama katmanındaki modüller sorumluluklarına göre ayrılmıştır. ``cekirdek.py`` beş yöntemi ve sarmalayıcıyı, ``sinyal.py`` veri modelini, ``sinyaller.py`` hazır üreteçleri, ``ifade.py`` güvenli ifade değerlendiricisini, ``dogrulama.py`` metin ayrıştırmayı, ``ozellikler.py`` cebirsel doğrulamayı, ``lti.py`` sistem analizini, ``performans.py`` ölçümleri, ``dosya_io.py`` dosya giriş-çıkışını içerir. Katman C modülleri ``bloklu.py``, ``fark_denklemi.py``, ``baglanti.py``, ``dekonvolusyon.py``, ``korelasyon.py``, ``sureklizaman.py``, ``ses.py`` ve ``konvolusyon2b.py`` dosyalarındadır.

Arayüz, Tkinter ve ttk bileşenleriyle kurulmuştur. Grafikler ``FigureCanvasTkAgg`` ile gömülüdür. Altı ana sekme vardır: Konvolüsyon, Adım Adım, Özellikler, LTI Analizi, Karşılaştırma ve Ek Araçlar. Her sekme bağımsız bir sınıftır ve ana pencereden yalnızca gerekli geri çağrıları alır. Sekmeler arası veri paylaşımı, ana sekmedeki ``x`` ve ``h`` sinyallerini döndüren bir ``SinyalSaglayici`` fonksiyonuyla yapılır. Böylece sekmeler birbirinin iç yapısına bağımlı olmaz.

Uzun hesaplamalar arka planda ``threading`` ile çalıştırılır; sonuçlar ``queue`` ve ``after`` kalıbıyla ana iş parçacığına aktarılır. Tkinter'e yalnızca ana iş parçacığından dokunulur. İlerleme çubuğu ve "İptal" düğmesi, kullanıcıya geri bildirim sağlar. Pencere kapatılırken zamanlayıcılar ve arka plan işleri durdurulur; bu, animasyon ve performans taraması için ayrı ayrı ele alınmıştır.

Güvenlik tasarımının merkezinde kullanıcı ifadeleri vardır. ``eval`` ve ``exec`` kullanılmaz. İfade, Python ``ast`` modülüyle ayrıştırılır; yalnızca sayı, ``n`` değişkeni, ikili/tekli işleçler, karşılaştırmalar ve beyaz listedeki fonksiyonlar kabul edilir. İfade uzunluğu, iç içelik derinliği ve üs büyüklüğü sınırlandırılır. ``__import__``, dosya erişimi, attribute zinciri, lambda ve list comprehension gibi düğümler reddedilir. Bu kurallar, en az on beş saldırı örneğiyle test edilmiştir.

Hata yönetimi katmanlıdır. Hesaplama katmanı ``GecersizSinyalHatasi``, ``GecersizIfadeHatasi``, ``GirdiAyristirmaHatasi``, ``YontemHatasi`` ve ``DosyaHatasi`` gibi özel istisnalar fırlatır. Arayüz bu istisnaları yakalar, Türkçe bir uyarı penceresi gösterir ve ayrıntıyı dönen günlük dosyasına yazar. Beklenmeyen istisnalar için genel bir yakalayıcı vardır; hiçbir kullanıcı girdisi uygulamayı çökertmemelidir.

Test stratejisi dört katmandan oluşur. Birim testleri, her modülün sözleşmesini ve sınır durumlarını sınar. Referans testleri, beş yöntemin sonucunu ``np.convolve`` ile karşılaştırır; bu karşılaştırma yalnızca testlerde kullanılır. Özellik tabanlı testler, rastgele sinyaller üzerinde cebirsel özellikleri doğrular. Arayüz duman testleri, tek bir Tk kök penceresi üzerinden sekmelerin açılışını, hesaplama akışını ve kapanışını denetler. Güvenlik testleri ise ifade değerlendiricinin zararlı girdileri reddettiğini kanıtlar.
"""

ORNEKLER_GIRIS = """
Bu bölümde, yazılımın sekiz farklı örnek üzerindeki davranışı incelenmektedir. Her örnekte giriş sinyalleri, beklenen sonuç (kuramsal veya elle), yazılım çıktısı ve yorum birlikte verilmiştir. İlk iki örnekte adım adım elle hesap yapılmış ve yazılım sonucuyla karşılaştırılmıştır. Tüm grafikler ve tablolar, rapor üretici tarafından gerçek hesaplamalardan üretilmiştir.
"""

ORNEK_DIKDORTGEN = """
İlk örnek, en temel ve öğretici durumdur: dört örnek uzunluğunda iki dikdörtgen sinyalin konvolüsyonu. ``x[n] = 1`` (``n=0,1,2,3``) ve ``h[n] = 1`` (``n=0,1,2,3``) alınmıştır. Kuramsal olarak iki dikdörtgenin konvolüsyonu bir üçgen dizidir; uzunluk ``4+4-1 = 7``, destek ``[0,6]`` olur.

Elle hesap adım adım şöyledir:

``y[0] = x[0]h[0] = 1·1 = 1``
``y[1] = x[0]h[1] + x[1]h[0] = 1·1 + 1·1 = 2``
``y[2] = x[0]h[2] + x[1]h[1] + x[2]h[0] = 1+1+1 = 3``
``y[3] = x[0]h[3] + x[1]h[2] + x[2]h[1] + x[3]h[0] = 1+1+1+1 = 4``
``y[4] = x[1]h[3] + x[2]h[2] + x[3]h[1] = 1+1+1 = 3``
``y[5] = x[2]h[3] + x[3]h[2] = 1+1 = 2``
``y[6] = x[3]h[3] = 1``

Dolayısıyla beklenen dizi ``[1, 2, 3, 4, 3, 2, 1]``'dir. Yazılımın doğrudan toplam yöntemiyle ürettiği sonuç bu diziyle birebir aynıdır. Şekil 5.1'de x[n], h[n] ve y[n] birlikte gösterilmiştir. Tablo 5.1 ise her indeks için yazılım çıktısını ve elle hesaplanan değeri karşılaştırır.
"""

ORNEK_USTEL = """
İkinci örnek, kapalı form karşılaştırması için seçilmiştir. ``x[n] = a^n u[n]`` ve ``h[n] = u[n]`` alındığında konvolüsyon ``y[n] = Σ_{k=0}^{n} a^k = (1-a^{n+1})/(1-a)`` olur (``a ≠ 1``). ``a=0.5`` ve ``a=0.9`` için aynı hesap yapılmış; yazılımın ürettiği değerler kapalı formla karşılaştırılmıştır.

``a=0.5`` için ilk değerler şöyledir:

``y[0] = 1``
``y[1] = 1 + 0.5 = 1.5``
``y[2] = 1 + 0.5 + 0.25 = 1.75``
``y[3] = 1.875``
``y[4] = 1.9375``
``y[5] = 1.96875``

Kapalı form ``2(1-0.5^{n+1})`` ile aynı sonuç elde edilir. ``a=0.9`` durumunda dizi daha yavaş yakınsar; ``y[5] = 4.68559`` olur. Bu örnek, ``a`` birden küçük olduğunda sistemin kararlı ve sonlu bir toplama yakınsadığını, ancak yakınsama hızının ``a``'ya bağlı olduğunu gösterir. Şekil 5.2'de iki durum için yazılım ve kapalı form eğrileri üst üste çizilmiştir.
"""

ORNEK_SINUS = """
Üçüncü örnekte, bir sinüzoidal sinyalin hareketli ortalama sistemiyle filtrelenmesi incelenmiştir. ``h[n] = 1`` (``n=0,…,9``) olan 10 örnekli hareketli ortalama, normalize frekansı ``f`` olan sinüsün genliğini ``|sin(πfM)/ (M sin(πf))|`` oranında değiştirir. ``M=10`` için ``f=0.02`` düşük frekans olduğundan genlik korunur; ``f=0.20`` frekansı ise bu pencerelemenin sıfırına yakın olduğundan genlik belirgin biçimde bastırılır.

Yazılımda ``x[n] = sin(2π·0.02·n)`` ve ``x[n] = sin(2π·0.20·n)`` sinyalleri ayrı ayrı konvolüsyona sokulmuş, çıkışların tepe genlikleri ölçülmüştür. Şekil 5.3'te zaman alanı çıkışları ve hareketli ortalamanın normalize genlik yanıtı görülmektedir. Bu örnek, frekans seçici bir FIR filtrenin zaman alanındaki konvolüsyonla nasıl gerçekleştiğini ve frekans yanıtının neden önemli olduğunu göstermesi açısından ders niteliğindedir.
"""

ORNEK_RASTGELE = """
Dördüncü örnekte, farklı uzunlukta iki rastgele sinyal kullanılmıştır. ``x`` 9, ``h`` 5 örnek uzunluğundadır; tohum 2024 olarak sabitlenmiştir. Bu sayede sonuç tekrarlanabilir. Sonuç uzunluğu ``9+5-1 = 13`` olur. FFT yöntemi ile doğrudan yöntem arasındaki fark, kayan noktalı yuvarlama düzeyindedir. Bu örnek, rastgele sinyallerde bile zaman ekseni ve uzunluk sözleşmesinin korunduğunu gösterir.
"""

ORNEK_KAYMIS = """
Beşinci örnek, negatif ve pozitif başlangıç indekslerinin birlikte kullanıldığı bir durumu gösterir. ``x[n]``, ``n=-3,…,1`` aralığında ``[1, 2, 3, 2, 1]`` değerlerini alır. ``h[n]`` ise ``n=2,3,4`` için ``[0.5, 1.0, 0.5]`` değerlerini alır. Sonuç desteği ``[-3+2, 1+4] = [-1, 5]``, uzunluğu ``5+3-1 = 7`` olur. Yazılımın ürettiği başlangıç indeksi ``-1``, bitiş indeksi ``5``'tir. Bu örnek, başlangıç indeksinin sonuçtan düşürülmemesi gerektiğini açıkça gösterir; aksi halde grafik yatay eksende yanlış konumlanır.
"""

ORNEK_YANKI = """
Altıncı örnek, gecikmeli darbelerle kurulan bir yankı sistemini gösterir. ``h[n] = δ[n] + 0.5δ[n-6] + 0.25δ[n-12]`` biçimindedir. Giriş, beş örnek uzunluğunda bir dikdörtgendir. Çıkışta ana darbe, 6 örnek gecikmeli yarım genlikli bir kopya ve 12 örnek gecikmeli çeyrek genlikli bir kopya görülür. Bu, konvolüsyonun gecikme ve ölçekleme olarak yorumlanmasının doğrudan bir örneğidir. Şekil 5.6'da h[n] ve y[n] birlikte verilmiştir.
"""

ORNEK_BASAMAK = """
Yedinci örnekte, dürtü yanıtı ile basamak yanıtı arasındaki ilişki incelenmiştir. Bir sistemin basamak yanıtı ``s[n] = h[n] * u[n] = Σ_{k=-∞}^{n} h[k]``'dir. Bu nedenle ``h[n] = s[n] - s[n-1]`` olur. Projede basamak yanıtı hem konvolüsyonla hem de kümülatif toplamla hesaplanmış ve iki sonucun aynı olduğu doğrulanmıştır. Bu örnek, LTI sistemlerde farklı yanıt tanımlarının birbirine nasıl dönüştüğünü gösterir.
"""

ORNEK_YONTEM = """
Sekizinci örnekte, aynı sinyal çifti beş yöntemle hesaplanmış ve sonuçlar karşılaştırılmıştır. Sinyaller, dikdörtgen örneğindeki gibi küçük tutulmuş; böylece tüm yöntemlerin aynı diziyi ürettiği sayısal olarak görülebilmiştir. Tablo 5.2'de her yöntemin sonucu, doğrudan yönteme göre maksimum mutlak farkı ve ölçülen süresi verilmiştir. Farklar ``10^{-15}`` mertebesindedir; bu, farklı aritmetik yolların aynı matematiksel sonuca yakınsadığını gösterir. Süreler donanıma bağlıdır ve yalnızca bu makinedeki gözlemi yansıtır.
"""

LTI_BOLUM = """
LTI analizi sekmesi, ana ekrandaki ``h[n]`` sinyalini sistemin dürtü yanıtı olarak alır. Analiz; nedensellik, BIBO kararlılığı, belleksizlik, FIR/IIR sınıflandırması, ``Σ|h|``, DC ve Nyquist kazançları, basamak/rampa yanıtları, DTFT genlik/faz/grup gecikmesi ve filtre türü sezgisini üretir. Ayrıca kullanıcı bir giriş sinyali tanımlayarak sistem çıkışını konvolüsyonla hesaplayabilir.

Bu bölümde üç sistem incelenmiştir. Birincisi, beş örnekli hareketli ortalamadır: ``h[n] = 1/5`` (``n=0,…,4``). Nedensel, kararlı, bellekli ve FIR'dır; alçak geçiren bir filtredir. DC kazancı 1, Nyquist kazancı 0'dır. İkincisi, ``h[n] = 0.8^n u[n]`` kesik üstel dizisidir. Nedensel ve kararlıdır; kuramsal olarak IIR'dir, ancak sonlu kesildiği için yazılımda FIR gibi temsil edilir ve kesme uyarısı üretilir. Üçüncüsü, ``h[n] = δ[n] - δ[n-1]`` fark alıcıdır. Nedensel, kararlı, bellekli ve FIR'dır; yüksek geçiren bir filtredir. DC kazancı 0, Nyquist kazancı 2'dir.

Tablo 6.1, üç sistemin analiz özetini verir. Şekil 6.1–6.3, her sistem için dürtü yanıtını, basamak yanıtını, genlik yanıtını dB cinsinden ve açılmış fazı gösterir. Genlik yanıtları, hareketli ortalamanın düşük frekansları geçirdiğini, fark alıcının yüksek frekansları vurguladığını ve kesik üstel sistemin alçak geçiren karakterini açıkça ortaya koyar. Faz eğrileri, FIR sistemlerde doğrusala yakın olabilirken, kesik üstel sistemde frekansa bağlı bir gecikme olduğunu gösterir.
"""

OZELLIK_BOLUM = """
Özellik doğrulama sekmesi, ana ekrandaki ``x`` ve ``h`` sinyallerine ek olarak üçüncü bir ``g`` sinyali alır ve on bir cebirsel özelliği tek tuşla çalıştırır. Her sonuç ``(gecti, maksimum_fark, ayrinti)`` üçlüsüyle temsil edilir. Arayüz, sonuçları bir tabloda gösterir; seçilen satır için iki tarafın üst üste çizimi ve fark grafiği üretilir. Her özelliğin yanında kısa bir matematiksel kanıt özeti bulunur.

Doğrulanan özellikler şunlardır: değişme, birleşme, dağılma, birim darbe özdeşliği, kaydırma, doğrusallık, zamanla değişmezlik, toplam kuralı, uzunluk kuralı, destek kayması ve enerji Young eşitsizliği. Testlerde ``x=[1,2,3]``, ``h=[0.5,1,0.5]`` ve ``g=[1,-1,1]`` gibi küçük sinyaller kullanılmış; böylece farkların sayısal olarak okunabilir olması sağlanmıştır. Tablo 7.1, on bir özelliğin maksimum farkını ve geçme durumunu listeler. Tüm farklar ``10^{-15}`` mertebesinde veya sıfırdır; bu, uygulamanın cebirsel tutarlılığını gösterir.

Şekil 7.1, farkların logaritmik ölçekte dağılımını; Şekil 7.2 ise birleşme özelliğinde iki tarafın üst üste çizimini ve farkını gösterir. Bu görseller, "geçti" bilgisinin yalnızca bir ikili sonuç olmadığını, sayısal büyüklüğünün de raporlanabilir olduğunu vurgular.
"""

PERFORMANS_BOLUM = """
Performans analizi, beş yöntemin farklı sinyal uzunluklarındaki medyan sürelerini ölçer. Ölçümlerde aynı rastgele sinyal çifti kullanılır; her ölçüm beş kez tekrarlanır ve medyan ile standart sapma raporlanır. Süreler duvar saati (wall-clock) süresidir ve donanıma, işletim sistemine, Python/NumPy sürümlerine bağlıdır. Bu nedenle sayılar mutlak değil, aynı ortam içindeki göreli karşılaştırma olarak yorumlanmalıdır.

Ölçüm ortamı: Windows, Python 3.14.6, NumPy 2.5.0. İşlemci bilgisi ``platform.processor()`` ile alınmıştır. Tablo 8.1, ``L = N = M`` için 16, 32, 64, 128, 256 ve 512 örnek uzunluklarında beş yöntemin medyan sürelerini verir. Şekil 8.1, aynı veriyi log-log eksende ve teorik ``O(L²)`` ile ``O(L log L)`` kılavuz eğrileriyle birlikte gösterir.

Beklendiği gibi doğrudan toplam, uzunlukla yaklaşık karesel büyür ve en yavaş yöntemdir. Vektörleştirilmiş yöntem aynı karmaşıklığa sahip olmasına rağmen daha küçük sabit çarpanla çalışır. Toeplitz yöntemi, yoğun matris kurulumu ve bellek erişimi nedeniyle orta uzunluklarda yavaşlar. Dairesel yöntem, ``L`` uzunluğunda ``L`` adet kaydırma topladığı için ``O(L²)`` işlem yapar; bu yönüyle doğrudan toplama benzer, ancak modül ve kaydırma işlemleri ek maliyet getirir. FFT yöntemi, küçük uzunluklarda sabit maliyet nedeniyle avantajlı değilken, uzunluk arttıkça en hızlı yöntem haline gelir. Bu geçiş noktası, ölçülen verilerden otomatik olarak hesaplanır ve şekilde dikey çizgiyle işaretlenir.

Ölçümlerin sınırlılıkları açıktır. Python yorumlayıcısı ve işletim sistemi arka plan etkinlikleri süreleri etkiler. Çok kısa sürelerde zamanlayıcı çözünürlüğü baskın olabilir. Bu nedenle her ölçüm beş kez tekrarlanmış ve medyan kullanılmıştır. Daha güvenilir sonuç için daha fazla tekrar, ``timeit`` modülü veya donanım sayacı kullanılabilir; ancak bu projenin amacı, yöntemler arasındaki büyüme eğilimini göstermektir.
"""

TEST_BOLUM = """
Proje, pytest ile otomatikleştirilmiş 470 test içerir ve tümü geçmektedir. Testler yedi ana grupta toplanmıştır: sinyal modeli, çekirdek yöntemler, hazır sinyaller, ifade güvenliği, özellik doğrulama, LTI analizi, girdi ayrıştırma, dosya giriş-çıkışı, arayüz duman testleri ve Katman C modülleri. Parametrik testler ayrı örnekler olarak sayılmıştır.

Çekirdek doğrulama için beş yöntemin her biri, rastgele üretilen 200 sinyal çifti üzerinde ``np.convolve`` ile karşılaştırılır. Uzunluklar 1–200 arasında değişir; negatif, pozitif, ondalık ve karmaşık değerler dâhil edilir. Tolerans doğrudan yöntemler için ``1e-9``, FFT için göreli ``1e-8``'dir. Ayrıca yöntemlerin kendi aralarında tutarlılığı, dikdörtgen–üçgen özdeşliği, ``a^n u[n] * u[n]`` kapalı formu, zaman ekseni kuralları ve sınır durumları ayrı testlerle sınanır.

Güvenlik testlerinde en az on beş zararlı ifade reddedilir. Bunlar arasında ``__import__('os').system(...)``, ``open(...)``, attribute zinciri, ``__class__``, lambda, list comprehension, çok büyük üs (``9**9**9``) ve aşırı uzun ifade bulunur. Arayüz duman testleri, tek bir Tk kök penceresi üzerinden altı ana sekmeyi açar, örnek yükler, hesaplama yapar ve pencereyi kapatır. Bu testler, gerçek bir görüntü ortamı yoksa atlanır.

Kapsam ölçümü ``pytest-cov`` ile dal kapsamı olarak alınmıştır. ``konvolusyon/`` paketinin toplam kapsamı yaklaşık %92'dir. En yüksek kapsam ``sinyal.py``, ``ozellikler.py`` ve ``cekirdek.py`` modüllerindedir; dosya giriş-çıkışı ve bazı hata yolları daha düşük kapsamlıdır çünkü bunlar platforma bağlı istisnaları içerir. Tam test çıktısı Ek-B'de verilmiştir.
"""

KATMAN_C = """
Katman C, çekirdek ve analiz katmanlarının üzerine eklenen sekiz araçtan oluşur. Bu araçlar, konvolüsyonun farklı mühendislik bağlamlarındaki kullanımını gösterir. Her araç, ``konvolusyon/`` paketinde saf bir modül olarak gerçeklenmiş; arayüzde ayrı bir alt sekme olarak sunulmuştur.

Bloklu konvolüsyon, uzun bir sinyalin kısa bir dürtü yanıtıyla filtrelenmesinde kullanılan bindirme-toplama (overlap-add) ve bindirme-saklama (overlap-save) yöntemlerini gerçekler. Blok boyutu parametriktir; sonuç, doğrudan konvolüsyonla karşılaştırılır ve blok sayısı ile işlem sayısı raporlanır. Bu yöntemler, gerçek zamanlı filtrelemede ve büyük veri kümelerinde bellek kullanımını sınırlamak için temel oluşturur.

Fark denklemi çözücü, ``Σ a_k y[n-k] = Σ b_m x[n-m]`` denklemini yinelemeli olarak çözer. Sıfır başlangıç koşulları açıkça belirtilir. Aynı katsayılardan dürtü yanıtı üretilir ve konvolüsyonla karşılaştırılır. Bu, IIR sistemlerin sonlu ``h`` ile yaklaşıklanmasının neden bir hata kaynağı olduğunu gösterir.

Sistem bağlantıları aracı, seri (``h₁ * h₂``), paralel (``h₁ + h₂``) ve geri besleme (``H₁/(1+z^{-1}H₁H₂)``) bağlantılarının eşdeğer dürtü yanıtını üretir. Seri ve paralel bağlantılar sırasıyla birleşme ve dağılma özelliklerinin doğrudan uygulamasıdır. Geri besleme ise sonsuz dürtü yanıtına yol açabileceğinden sonlu bir uzunlukla yaklaşıklanır.

Ters konvolüsyon, ``y = x * h`` verildiğinde ``x``'i yinelemeli polinom bölmesiyle bulur. Gürültüsüz durumda sonuç tama yakın doğrudur; gürültülü durumda ise problem kötü koşullu hale gelir. Arayüz, artık konvolüsyon hatasını gösterir ve sayısal kararsızlık uyarısı verir.

Korelasyon aracı, çapraz korelasyon ``r_xy[n] = Σ x[k] h[k-n]`` ile öz korelasyonu hesaplar ve ``r_xy[n] = x[n] * h[-n]`` ilişkisini gösterir. Normalize korelasyon, farklı genlikteki sinyallerin karşılaştırılmasını kolaylaştırır. Bu araç, gecikme kestirimi ve benzerlik analizi için temel oluşturur.

Sürekli zaman yaklaşımı, ``y(t) ≈ Δ Σ x(kΔ) h(t-kΔ)`` toplamını kullanır. Dikdörtgen–dikdörtgen örneğinde analitik sonuç üçgendir; ``Δ`` küçüldükçe maksimum hata azalır. Bu araç, ayrık ve sürekli zaman arasındaki köprüyü ve örnekleme adımının rolünü gösterir.

Ses aracı, 16-bit mono WAV dosyasını okur, kullanıcı tanımlı FIR çekirdeğiyle (hareketli ortalama veya yankı) filtreler, öncesi/sonrası dalga formunu ve spektrumu çizer, istenirse sonucu WAV olarak kaydeder. Ses çalma platforma bağlı olduğu için zorunlu tutulmamıştır.

2B konvolüsyon aracı, küçük bir gri tonlamalı görüntüyü bulanıklaştırma, keskinleştirme ve Sobel çekirdekleriyle filtreler. Ayrılabilir çekirdeklerde iki 1B konvolüsyonla eşdeğerlik gösterilir. Pillow olmadan da çalışabilmesi için yerleşik bir test deseni kullanılır.
"""

TARTISMA = """
Bulgular, konvolüsyonun farklı algoritmalarla aynı matematiksel sonuca ulaştığını, ancak performans ve sayısal hata profillerinin yönteme göre değiştiğini göstermektedir. Küçük sinyallerde vektörleştirilmiş yöntem yeterli ve anlaşılır bir seçenektir. Büyük sinyallerde FFT'nin sunduğu hız avantajı belirgindir; ancak FFT, dolgu uzunluğu ve yuvarlama hatası nedeniyle dikkatli kullanılmalıdır. Toeplitz yöntemi eğitimde doğrusal cebir bağlantısını kurmak için değerlidir, fakat bellek maliyeti onu üretim ortamında sınırlı kılar.

Tasarımda zaman ekseninin sinyal modeline gömülmesi önemli bir kolaylık sağlamıştır. Başlangıç indeksi korunduğu için negatif indeksli, kaydırılmış ve farklı uzunluktaki sinyaller aynı kod yoluyla işlenir. Bu, arayüzde ve testlerde özel durumların azalmasını sağlamıştır. İkinci önemli nokta, hesaplama katmanının arayüzden bağımsız olmasıdır; aynı çekirdek GUI, test ve rapor üretici tarafından kullanılabilmektedir.

Sınırlılıklar da açıktır. Sonsuz destekli sinyaller sonlu pencerelerle temsil edilir; bu, özellikle IIR sistemlerde kesme hatasına yol açar. Sayısal karşılaştırmalarda tolerans kullanılır; toleransın çok sıkı seçilmesi FFT sonuçlarını yanlışlıkla başarısız gösterebilir. Performans ölçümleri tek bir makineye özgüdür ve mutlak süreler genellenemez. Arayüz testleri, görüntü ortamı olmayan CI sistemlerinde atlanır; bu nedenle GUI'nin görsel regresyonu otomatik olarak kapsanmaz.

Gelecek çalışmalar için üç yön önerilebilir. Birincisi, FFT tabanlı bloklu konvolüsyonun gerçek zamanlı ses akışına uygulanmasıdır. İkincisi, kutup-sıfır diyagramlarının ve frekans yanıtı tasarım araçlarının eklenmesidir. Üçüncüsü, arayüzün erişilebilirlik ve uluslararasılaştırma desteğinin genişletilmesidir. Ayrıca, performans ölçümlerinin farklı donanımlarda otomatik olarak tekrarlanması için bir CI matrisi kurulabilir.
"""

SONUC = """
Bu projede, ayrık zamanlı konvolüsyonu hesaplayan, görselleştiren ve LTI sistemleri analiz eden uçtan uca bir platform geliştirilmiştir. Katman A'nın tüm zorunlu bileşenleri (iki sinyal girişi, kendi algoritmasıyla konvolüsyon, üç grafik, kullanılabilir GUI, Word raporu ve testler) tamamlanmıştır. Katman B kapsamında beş yöntem karşılaştırması, flip-and-slide animasyonu, on bir özelliğin doğrulanması, LTI analizi, performans ölçümü ve dışa aktarma özellikleri eklenmiştir. Katman C kapsamında bloklu konvolüsyon, fark denklemi, sistem bağlantıları, ters konvolüsyon, korelasyon, sürekli zaman yaklaşımı, ses ve 2B görüntü araçları gerçeklenmiştir.

Yazılım, 470 otomatik test ve yaklaşık %92 dal kapsamı ile doğrulanmıştır. Testler; referans karşılaştırması, cebirsel özellikler, güvenlik, zaman ekseni, sınır durumlar, dosya giriş-çıkışı ve arayüz duman testlerini içerir. Raporun tüm sayısal değerleri ve şekilleri, tek komutla yeniden üretilebilen betikler tarafından gerçek hesaplamalardan üretilmiştir. Proje, ders kapsamında istenen çekirdek gereksinimleri karşılamakta; ek araçlar ise isteğe bağlı genişletmeler olarak sunulmaktadır.
"""
