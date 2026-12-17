"""Rapor metinleri.

Metinler ``rapor_olustur.py`` tarafından paragraflara bölünerek Word
belgesine yazılır. Sayısal değerler burada tutulmaz; tüm sayılar ve
şekiller üretim sırasında gerçek hesaplamalardan elde edilir.
"""

from __future__ import annotations

DERS_ADI = "Sistemler ve Sinyal İşleme"
"""Kapakta ve belge özelliklerinde kullanılan ders adı."""

KAPAK: dict[str, str] = {
    "universite": "[ÜNİVERSİTE ADI]",
    "bolum": "[FAKÜLTE / BÖLÜM]",
    "ad_soyad": "[Ad Soyad]",
    "ogrenci_no": "[Öğrenci No]",
    "danisman": "[Öğretim Üyesi]",
    "tarih": "[Teslim Tarihi]",
}
"""Kapak ve beyan bilgileri. Köşeli parantezli değerler doldurulmamış sayılır;
beyan sayfasında bunların yerine el ile doldurulacak noktalı satır basılır."""

OZET = """
Bu projede, ayrık zamanlı iki sinyalin konvolüsyonunu hesaplayan, sonucu görselleştiren ve LTI (doğrusal zamanla değişmeyen) sistemleri inceleyen Türkçe bir masaüstü uygulaması geliştirilmiştir. Çalışmanın çekirdeği, beş farklı konvolüsyon yönteminin (doğrudan toplam, vektörleştirilmiş toplam, Toeplitz matrisi, dairesel konvolüsyon ve FFT tabanlı yöntem) kendi kodla gerçeklenmesi ve aynı matematiksel sözleşme altında karşılaştırılmasıdır. Zaman ekseni, sinyalin başlangıç indeksi korunarak yönetilmiş; negatif indeksli, kaydırılmış ve farklı uzunluktaki sinyaller tek bir veri modeliyle temsil edilmiştir.

Uygulama Tkinter tabanlı altı sekmeli bir arayüze sahiptir. Kullanıcı sinyalleri elle, hazır üreteçlerle, güvenli bir ifade diliyle veya dosyadan yükleyebilir; sonucu tablo ve grafik olarak inceleyebilir, PNG/PDF/CSV/JSON biçimlerinde dışa aktarabilir. Ek olarak flip-and-slide animasyonu, on bir cebirsel özelliğin otomatik doğrulanması, nedensellik/BIBO/FIR-IIR analizi, DTFT genlik-faz-grup gecikmesi, bloklu konvolüsyon, fark denklemi çözümü, sistem bağlantıları, ters konvolüsyon, korelasyon, sürekli zaman yaklaşımı, WAV filtreleme ve 2B görüntü konvolüsyonu gerçeklenmiştir.

Hesaplama katmanı Tkinter ve Matplotlib'den tamamen bağımsızdır; arayüz, testler ve rapor üretici aynı genel API'yi kullanır. Güvenlik için kullanıcı ifadeleri ``eval`` ile değil, AST beyaz listesiyle değerlendirilir. Proje ⟨TEST_SAYISI⟩ otomatik test ve %⟨KAPSAM⟩ dal kapsamı ile doğrulanmıştır. Raporda kuramsal altyapı, algoritma tasarımı, yazılım yapısı, örnek çalışmalar, LTI analizi, performans ölçümleri, test sonuçları ve ek araçlar sırasıyla anlatılmaktadır.
"""

ABSTRACT = """
This project presents a Turkish desktop application that computes the discrete-time convolution of two signals, visualises the result and analyses linear time-invariant (LTI) systems. The core of the project is the implementation of five convolution methods (direct summation, vectorised summation, Toeplitz matrix multiplication, circular convolution and FFT-based convolution) from scratch under a common interface. The starting index is kept as part of the signal model, so negative, shifted and unequal-length signals are handled consistently.

The application has a six-tab Tkinter interface. Users can enter signals manually, generate them from a library, define them with a safe expression language or load them from files. Results are displayed as stem plots and tables and can be exported to PNG, PDF, CSV and JSON. Additional tools include a flip-and-slide animation, automatic verification of eleven algebraic properties, causality and BIBO stability analysis, DTFT magnitude, phase and group delay, block convolution, difference-equation solving, system interconnections, deconvolution, correlation, continuous-time approximation, WAV filtering and 2-D image convolution.

The computation layer has no Tkinter or Matplotlib dependency; the GUI, tests and report generator share the same public API. User expressions are parsed with an AST whitelist instead of ``eval``. The project is verified by ⟨TEST_SAYISI⟩ automated tests with ⟨KAPSAM⟩% branch coverage of the computation layer. The report explains the theoretical background, algorithm design, software structure, worked examples, LTI analysis, performance measurements, test results and optional extra tools.
"""

BEYAN = """
Bu projede sunulan çalışmanın, kendi tarafımdan hazırlandığını ve yararlandığım tüm kaynakları kaynakça bölümünde usulüne uygun biçimde belirttiğimi beyan ederim. Projedeki kod, grafik, tablo ve sayısal sonuçların, aksi açıkça belirtilmedikçe, tarafımdan geliştirilen yazılım tarafından üretildiğini beyan ederim.

Ad Soyad: ⟨AD_SOYAD⟩

Öğrenci No: ⟨OGRENCI_NO⟩

Tarih: ⟨TARIH⟩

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
Ayrık zamanlı sinyaller ve sistemler, sayısal haberleşme, ses ve görüntü işleme, kontrol ve biyomedikal mühendisliği gibi alanların ortak matematiksel dilini oluşturur. Bu dilin merkezinde, bir LTI sistemin girişine uygulanan sinyalin sistemin dürtü yanıtıyla konvolüsyonu yer alır. Konvolüsyon, bir sinyalin her örneğinin sistem tarafından nasıl ölçeklenip geciktirildiğini ve bu katkıların nasıl toplandığını ifade eder. Kuramsal olarak son derece yalın olan bu işlem, uygulamada zaman ekseninin doğru yönetilmesi, sınır durumlarının ele alınması ve sayısal hataların denetlenmesi gerektiğinde önemli mühendislik kararları gerektirir. Bu raporun kuramsal çerçevesi için temel kaynak olarak Oppenheim ve Willsky (1997) ile Oppenheim ve Schafer (2010) izlenmiştir.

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
Bir sistem, giriş dizisini çıkış dizisine eşleyen bir dönüşümdür: ``y[n] = T{x[n]}``. Doğrusallık, ``T{a x₁ + b x₂} = a T{x₁} + b T{x₂}`` koşuludur. Zamanla değişmezlik ise girişin ``k`` kadar kaydırılmasının çıkışı aynı miktarda kaydırmasıdır: ``T{x[n-k]} = y[n-k]``. Bu iki özelliği sağlayan sistemlere LTI sistemler denir. LTI sistemler, dürtü yanıtı ``h[n] = T{δ[n]}`` ile tamamen karakterize edilir. Bu bölümdeki tanımlar ve gösterim Oppenheim ve Willsky (1997) ile uyumludur.

Nedensellik, sistemin çıkışının gelecekteki girişlere bağlı olmamasıdır. LTI bir sistem için bu, her ``n < 0`` için ``h[n] = 0`` olmasını gerektirir; negatif bir indekste dürtü yanıtı sıfırdan farklıysa sistem nedensel değildir. Belleksizlik, çıkışın yalnızca o anki girişe bağlı olmasıdır; LTI sistemde bu, ``h[n] = c δ[n]`` biçiminde olmak zorundadır. Kararlılık ise sınırlı her giriş için sınırlı çıkış üretilmesidir. BIBO kararlılığı için gerek ve yeter koşul ``Σ |h[n]| < ∞`` olmasıdır.

Sonlu destekli bir ``h[n]`` için FIR (finite impulse response) terimi kullanılır. Sonsuz destekli bir dürtü yanıtı ise IIR (infinite impulse response) sistemlere karşılık gelir. Uygulamada sonsuz diziler sonlu bir pencereyle kesildiğinde, kesme uzunluğu ve pencere türü yaklaşım hatasını belirler. Bu projede ``a^n u[n]`` gibi sonsuz diziler seçilen uzunlukta kesilerek temsil edilir. Dizi bir ifadeden veya sonsuz destekli bir hazır sinyalden geliyorsa ve son örneği en büyük örneğe göre hâlâ anlamlı büyüklükteyse (``|h[son]| > 10⁻³·max|h|``), arayüz kesme uyarısı gösterir ve sistemi "IIR yaklaşığı (kesilmiş)" olarak sınıflandırır.
"""

KURAM_3 = """
LTI sistemlerin konvolüsyonla ilişkisi, birim darbenin eleme özelliğinden türetilir. Herhangi bir sinyal, ``x[n] = Σ_k x[k] δ[n-k]`` biçiminde birim darbelerin ağırlıklı toplamı olarak yazılabilir. Doğrusallık ve zamanla değişmezlik kullanılırsa, ``y[n] = T{x[n]} = Σ_k x[k] T{δ[n-k]} = Σ_k x[k] h[n-k]`` elde edilir. Bu ifade ayrık zamanlı konvolüsyon toplamıdır ve ``y = x * h`` biçiminde gösterilir. Bu türetme, ayrık zamanlı LTI sistemlerin standart anlatımını izler (Oppenheim ve Willsky, 1997).

Konvolüsyonun temel cebirsel özellikleri şunlardır. Değişme özelliği ``x * h = h * x``, toplamda ``k`` değişkeninin yerine ``m = n-k`` konularak kanıtlanır. Birleşme özelliği ``(x * h₁) * h₂ = x * (h₁ * h₂)``, toplamların yeniden düzenlenmesiyle elde edilir; sistem bağlantılarında seri bağlı iki sistemin eşdeğer dürtü yanıtının ``h₁ * h₂`` olması bu özelliğin doğrudan sonucudur. Dağılma özelliği ``x * (h₁ + h₂) = x * h₁ + x * h₂``, paralel bağlı sistemlerin eşdeğer yanıtını açıklar.

Birim darbe özdeşliği ``x * δ = x`` ve kaydırma özelliği ``x * δ[n-k] = x[n-k]``, konvolüsyonun en sık kullanılan özel durumlarıdır. Toplam kuralı ``Σ y[n] = (Σ x[n])(Σ h[n])``, tüm çıktının toplamının giriş ve dürtü yanıtı toplamlarının çarpımına eşit olduğunu söyler. Sonlu destekli sinyaller için destek kuralı ``[a_x + a_h, b_x + b_h]`` ve uzunluk kuralı ``N + M - 1``'dir. Bu iki kural, zaman ekseninin ve sonuç uzunluğunun neden başlangıç indekslerinden türetildiğini açıklar.

Nedensellik ve BIBO kararlılığı için gerek ve yeter koşulların kanıtları kısa fakat öğreticidir. Nedensellik: her ``n<0`` için ``h[n] = 0`` ise ``y[n] = Σ_{k≥0} h[k] x[n-k]`` olur ve çıkış yalnızca geçmiş ve şimdiki girişlere bağlıdır; tersine, bir ``n₀<0`` için ``h[n₀] ≠ 0`` ise ``x[n] = δ[n-n₀]`` girişi ``n=0``'dan önce sıfırdan farklı çıkış üretir, dolayısıyla sistem nedensel değildir. BIBO kararlılığı: ``|x[n]| ≤ B_x`` varsayılırsa ``|y[n]| ≤ B_x Σ|h[k]|`` olur; toplam sonluysa çıkış sınırlıdır. Tersine, toplam sonsuzsa ``x[n] = sign(h[-n])`` gibi sınırlı bir giriş seçilerek çıkışın sınırsız olduğu gösterilebilir.
"""

KURAM_4 = """
Konvolüsyonun üç farklı yorumu, bu projedeki üç algoritmaya doğrudan karşılık gelir. Birincisi çok katlı toplam yorumudur: her ``n`` için ``k`` üzerinden toplam alınır. İkincisi polinom çarpımı yorumudur: ``x`` ve ``h`` katsayıları birer polinomun katsayıları gibi düşünülürse, konvolüsyon bu iki polinomun çarpımının katsayılarıdır. Üçüncüsü matris-vektör yorumudur: ``h``'den kurulan Toeplitz matrisi ``T`` ile ``x`` vektörünün çarpımı ``y``'yi verir. Bu üç yorum, aynı matematiğin farklı hesaplama stratejilerine nasıl dönüştüğünü gösterir.

Ayrık zamanlı Fourier dönüşümü (DTFT) ``X(e^{jω}) = Σ x[n] e^{-jωn}`` olarak tanımlanır. Konvolüsyon teoremi, zaman alanındaki konvolüsyonun frekans alanında çarpmaya karşılık geldiğini söyler: ``y = x * h`` ise ``Y(e^{jω}) = X(e^{jω}) H(e^{jω})`` olur. Bu teorem, FFT tabanlı yöntemin temelidir. Ancak DTFT sürekli frekanslıdır; sayısal hesaplamada sonlu uzunluklu DFT kullanılır. DFT, dairesel konvolüsyona karşılık gelir. Doğrusal konvolüsyonu DFT ile elde etmek için her iki sinyal en az ``N+M-1`` noktaya sıfırla doldurulmalıdır. Aksi halde yüksek indeksli terimler düşük indekslere sarılır ve zaman alyasingi oluşur. DTFT, DFT ve dairesel konvolüsyon arasındaki ilişkinin ayrıntılı anlatımı için Oppenheim ve Schafer (2010) ile Proakis ve Manolakis (2007) kaynaklarına başvurulabilir.

Dairesel konvolüsyon ``y_c[n] = Σ_{k=0}^{L-1} x[k] h[(n-k) mod L]`` olarak tanımlanır. ``L ≥ N+M-1`` seçildiğinde doğrusal sonuca eşittir; ``L < N+M-1`` seçildiğinde ise periyodik genişletmenin yol açtığı örtüşme nedeniyle doğrusal sonuçtan sapar. Bu projede dairesel konvolüsyon ayrı bir yöntem olarak gerçeklenmiş, ayrıca yeterli ve yetersiz dolgu durumlarını karşılaştıran yardımcı fonksiyonlar ve testler eklenmiştir.

Fark denklemleri, LTI sistemlerin zaman alanındaki bir başka temsilidir: ``Σ_{k=0}^{N} a_k y[n-k] = Σ_{m=0}^{M} b_m x[n-m]``. Burada ``a₀ ≠ 0`` varsayılır. Denklem, ``y[n]`` yalnız bırakılarak yinelemeli olarak çözülür. Sistemin dürtü yanıtı, ``x[n] = δ[n]`` ve sıfır başlangıç koşullarıyla elde edilir. Sonsuz dürtü yanıtlı sistemlerde bu yanıt sonsuz uzunluktadır; sonlu bir ``h`` ile konvolüsyon ancak bir yaklaşımdır. Bu projede fark denklemi çözücü, dürtü yanıtını ayrıca üretir ve konvolüsyonla karşılaştırma yapılabilmesini sağlar.

Sürekli zaman konvolüsyonu ``y(t) = ∫ x(τ) h(t-τ) dτ`` ile tanımlanır. Örneklenmiş sinyallerle yaklaşım ``y[k] ≈ Δ Σ_i x[i] h[k-i]`` biçimindedir. Burada ``Δ`` örnekleme adımıdır; küçüldükçe toplam integrale yakınsar, ancak hesaplama maliyeti artar. Bu yaklaşım dikdörtgen kuralıdır ve hatası ``Δ`` ile orantılı azalır. Projede ``[0,1]`` aralığındaki iki dikdörtgenin konvolüsyonunun üçgen vermesi üzerinden yakınsama sayısal olarak gösterilmiştir (Bölüm 10.6).
"""

ALGORITMA = """
Bu bölümde beş konvolüsyon yönteminin tasarımı, sözde kodu, karmaşıklığı ve sınır durumları ele alınmaktadır. Tüm yöntemler ``Sinyal`` alır ve ``Sinyal`` döndürür. Sonuç uzunluğu ``N+M-1``, sonuç başlangıç indeksi ``a_x + a_h``'dir. Bu sözleşme, yöntemler arasında geçiş yaparken zaman ekseninin bozulmamasını sağlar.

Doğrudan toplam yöntemi, tanımın en yalın halidir. Her çıkış indeksi ``n`` için ``h[n-k]``'nin tanımlı olduğu ``k`` aralığı ``max(0, n-M+1) ≤ k ≤ min(n, N-1)`` olarak belirlenir ve ``y[n] = Σ x[k] h[n-k]`` hesaplanır. İç içe iki döngü kullanılır; eğitim açısından okunabilir, ancak büyük sinyallerde yavaştır. Zaman karmaşıklığı ``O(NM)``, bellek karmaşıklığı ``O(N+M)``'dir. Bu yöntem, diğer yöntemlerin doğruluğunu sınamak için referans olarak da kullanılır.

Vektörleştirilmiş yöntem, dış döngüyü ``h`` üzerinde tutar; her ``h[m]`` için ``x`` dizisini ölçekleyip sonuç dizisinin uygun dilimine ekler. Böylece iç döngü NumPy'nin vektörleştirilmiş toplama işlemine devredilir. Matematiksel olarak doğrudan toplamla aynıdır; pratikte Python döngü yükünü azaltır. Karmaşıklık yine ``O(NM)``'dir, fakat sabit çarpan belirgin biçimde küçüktür.

Toeplitz yöntemi, ``h``'den ``(N+M-1) × N`` boyutunda bir matris kurar. Matrisin ``j``'inci sütunu, ``h``'nin ``j`` satır aşağı kaydırılmış halidir. ``y = T x`` matris-vektör çarpımı, konvolüsyon sonucunu verir. Matris yoğun (dense) tutulduğu için kurulum ve bellek maliyeti ``O(N(N+M-1))``, matris-vektör çarpımı da aynı mertebedir. Bu nedenle yöntem büyük sinyallerde pratik değildir, ancak doğrusal cebirle ilişkiyi göstermesi açısından değerlidir. Projede matris, hazır bir Toeplitz kütüphanesi kullanılmadan, kaydırma ve dilim atama ile kurulur.

Dairesel konvolüsyon, ``L`` noktalı periyodik genişletme üzerinde tanımlıdır. Girdiler ``L`` noktaya sıfırla doldurulur; ardından her ``k`` için ``h``'nin ``k`` örnek dairesel kaydırılmış kopyası ``x[k]`` ile çarpılıp toplanır: ``y_c[n] = Σ x[k] h[(n-k) mod L]``. ``L ≥ N+M-1`` için sonuç doğrusal konvolüsyona eşittir. ``L < N+M-1`` için ise yüksek indeksli terimler başa sarılır. Bu davranış, DFT'nin neden yeterli dolgu gerektirdiğini somut olarak gösterir. Projede hem dairesel sonuç hem de doğrusal sonuçla farkı raporlanır.

FFT yöntemi, iki sinyali ``L = N+M-1`` noktaya sıfırla doldurur (dairesel örtüşmeyi önleyen en küçük uzunluk; NumPy'nin FFT'si 2'nin kuvveti olmayan uzunlukları da verimli işler), gerçek girişler için ``rfft`` kullanır, spektrumları noktasal çarpar ve ``irfft`` ile zaman alanına döner. Sonuç ilk ``N+M-1`` örnekle sınırlandırılır. Karmaşıklık ``O(L log L)``'dir. Çok kısa sinyallerde FFT'nin sabit hazırlık maliyeti nedeniyle NumPy'ye dayanan ``O(NM)`` yöntemler (vektörleştirilmiş ve Toeplitz) daha hızlı olabilir; uzunluk arttıkça FFT belirgin biçimde öne geçer. Geçiş noktası Bölüm 8'de gerçek ölçümlerle gösterilmektedir. Dönüşümler için NumPy'nin ``numpy.fft`` modülü kullanılmıştır (NumPy Developers, 2026).

Zaman ekseni hesabı tüm yöntemlerde ortaktır. Girdi ``x`` desteği ``[a_x, b_x]``, ``h`` desteği ``[a_h, b_h]`` ise çıktı desteği ``[a_x + a_h, b_x + b_h]`` olur. Bu, iki desteğin Minkowski toplamıdır. Sonuç dizisinin ``i``'inci elemanı ``n = a_x + a_h + i`` indeksine karşılık gelir. Negatif başlangıç indeksleri bu formülde özel bir durum oluşturmaz; yalnızca indeks aralığı kayar.

Sayısal kararlılık açısından üç konu öne çıkar. Birincisi, kayan noktalı toplamalarda birikimli yuvarlama hatasıdır; doğrudan toplam ve FFT farklı hata profilleri üretir. İkincisi, çok büyük genliklerin çarpımında taşma, çok küçük genliklerde alt taşmadır. Üçüncüsü, FFT'de sıfır dolgu ve pencereleme seçimidir. Projede sonuçlar ``float64`` ile hesaplanır; FFT karşılaştırmalarında göreli tolerans kullanılır. Hesaplama katmanı NaN ve sonsuz girişleri baştan reddeder; sonuç taşarsa açıklayıcı bir hata üretir. Arayüz, sıfırdan farklı girişlere rağmen sonucun tamamen sıfır çıktığı durumda olası alt taşma uyarısı gösterir.

Yöntem seçimi için pratik bir rehber şöyledir. Doğrudan toplam, tanımı satır satır izlediği için eğitim ve referans amacıyla kullanılır; Python döngüsü nedeniyle en yavaş yöntemdir. Kısa sinyallerde vektörleştirilmiş yöntem hem hızlı hem anlaşılırdır. Uzun sinyallerde FFT tercih edilmelidir. Toeplitz yöntemi doğrusal cebir bağlantısını gösterir; matris ``O(N(N+M))`` bellek gerektirdiğinden uzun sinyallerde uygun değildir. Dairesel yöntem ise DFT/FFT ilişkisini göstermek ve zaman alyasingini somutlaştırmak için kullanılır. Arayüzdeki "Otomatik" seçeneği ``N·M ≤ 4096`` ise vektörleştirilmiş yöntemi, aksi hâlde FFT'yi seçer. Arayüz, doğrudan, Toeplitz ve dairesel yöntemlerin dakikalar sürecek kadar büyük girdilerde çalıştırılmasını engelleyip FFT'yi önerir.
"""

YAZILIM = """
Yazılım, hesaplama ve arayüz olmak üzere iki ana katmana ayrılmıştır. Hesaplama katmanı ``konvolusyon/`` paketinde yer alır ve Tkinter veya Matplotlib içe aktarmaz. Bu kural, ``testler/test_paket_bagimsiz.py`` tarafından otomatik olarak denetlenir. Arayüz katmanı ``arayuz/`` paketinde, rapor üretimi ise ``rapor_uretici/`` paketinde bulunur. Bağımlılık okları yalnızca yukarıdan aşağıyadır: arayüz ve rapor üretici, hesaplama katmanını çağırır; tersi olmaz. Word raporu, ``rapor_uretici/`` paketinde python-docx kütüphanesiyle üretilir (python-docx Developers, 2026).

``Sinyal`` sınıfı değişmez (immutable) bir veri modelidir. İçinde ``degerler`` dizisi, ``baslangic`` indeksi ve isteğe bağlı ``ad`` alanı bulunur. ``uzunluk``, ``bitis``, ``indisler``, ``enerji``, ``toplam`` ve ``maksimum`` özellikleri türetilir. Toplama, çıkarma, ölçekleme, kaydırma, ters çevirme, sıfır dolgulama ve kırpma işlemleri yeni bir ``Sinyal`` döndürür; mevcut nesne değişmez. Bu tasarım, özellikle çok iş parçacıklı arayüzde beklenmeyen yan etkileri önler.

Hesaplama katmanındaki modüller sorumluluklarına göre ayrılmıştır. ``cekirdek.py`` beş yöntemi ve sarmalayıcıyı, ``sinyal.py`` veri modelini, ``sinyaller.py`` hazır üreteçleri, ``ifade.py`` güvenli ifade değerlendiricisini, ``dogrulama.py`` metin ayrıştırmayı, ``ozellikler.py`` cebirsel doğrulamayı, ``lti.py`` sistem analizini, ``performans.py`` ölçümleri, ``dosya_io.py`` dosya giriş-çıkışını içerir. Katman C modülleri ``bloklu.py``, ``fark_denklemi.py``, ``baglanti.py``, ``dekonvolusyon.py``, ``korelasyon.py``, ``sureklizaman.py``, ``ses.py`` ve ``konvolusyon2b.py`` dosyalarındadır.

Arayüz, Tkinter ve ttk bileşenleriyle kurulmuştur. Grafikler ``FigureCanvasTkAgg`` ile gömülüdür. Altı ana sekme vardır: Konvolüsyon, Adım Adım, Özellikler, LTI Analizi, Karşılaştırma ve Ek Araçlar. Her sekme bağımsız bir sınıftır ve ana pencereden yalnızca gerekli geri çağrıları alır. Sekmeler arası veri paylaşımı, ana sekmedeki ``x`` ve ``h`` sinyallerini döndüren bir ``SinyalSaglayici`` fonksiyonuyla yapılır. Böylece sekmeler birbirinin iç yapısına bağımlı olmaz. Tkinter Python'un standart kütüphanesinin parçasıdır (Python Software Foundation, 2026); grafikler Matplotlib ile çizilir (Matplotlib Development Team, 2026).

Uzun hesaplamalar arka planda ``threading`` ile çalıştırılır; sonuçlar ``queue`` ve ``after`` kalıbıyla ana iş parçacığına aktarılır. Tkinter'e yalnızca ana iş parçacığından dokunulur. İlerleme çubuğu ve "İptal" düğmesi, kullanıcıya geri bildirim sağlar. Python'da bir iş parçacığı dışarıdan zorla durdurulamadığından iptal, her işe verilen bir sıra numarasıyla yapılır: iptal edilen işin geç gelen sonucu yok sayılır ve arayüz hemen yeniden kullanılabilir. Sekmeler, ana sekmedeki sinyaller değiştiğinde kendilerini yeniler; eski sinyale ait sonuç gösterilmez. Pencere kapatılırken zamanlayıcılar ve arka plan işleri durdurulur; bu, animasyon ve performans taraması için ayrı ayrı ele alınmıştır.

Güvenlik tasarımının merkezinde kullanıcı ifadeleri vardır. ``eval`` ve ``exec`` kullanılmaz. İfade, Python ``ast`` modülüyle ayrıştırılır; yalnızca sayı, ``n`` değişkeni, ikili/tekli işleçler, karşılaştırmalar ve beyaz listedeki fonksiyonlar kabul edilir. İfade uzunluğu, iç içelik derinliği ve üs büyüklüğü sınırlandırılır. ``__import__``, dosya erişimi, attribute zinciri, lambda ve list comprehension gibi düğümler reddedilir. Bu kurallar, otuz yedi saldırı örneğiyle test edilmiştir. Ayrıştırma için Python'un standart ``ast`` modülü kullanılmıştır (Python Software Foundation, 2026).

Hata yönetimi katmanlıdır. Hesaplama katmanı ``GecersizSinyalHatasi``, ``GecersizIfadeHatasi``, ``GirdiAyristirmaHatasi``, ``YontemHatasi`` ve ``DosyaHatasi`` gibi özel istisnalar fırlatır. Arayüz bu istisnaları yakalar, Türkçe bir uyarı penceresi gösterir ve ayrıntıyı ``~/.konvolusyon_lab/konvolusyon.log`` adlı dönen (boyutu sınırlı) günlük dosyasına yazar. Tkinter olay döngüsünde yakalanmayan istisnalar için ``report_callback_exception`` üzerinden genel bir yakalayıcı kurulmuştur; bu yakalayıcı da Türkçe uyarı gösterir ve hatanın tam iz kaydını günlüğe yazar.

Test stratejisi dört katmandan oluşur. Birim testleri, her modülün sözleşmesini ve sınır durumlarını sınar. Referans testleri, beş yöntemin sonucunu ``np.convolve`` ile karşılaştırır; bu karşılaştırma yalnızca testlerde kullanılır. Özellik tabanlı testler, rastgele sinyaller üzerinde cebirsel özellikleri doğrular. Arayüz testleri, tek bir Tk kök penceresi üzerinden sekmelerin açılışını, hesaplama akışını ve kapanışını denetler; ayrıca geliştirme sırasında bulunan her arayüz hatası için (örneğin sekmelerin eski sinyali göstermesi, iptal edilen işin sonucunun ekrana gelmesi) bir regresyon testi eklenmiştir. Güvenlik testleri ise ifade değerlendiricinin zararlı girdileri reddettiğini kanıtlar.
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

Kapalı form ``2(1-0.5^{n+1})`` ile aynı sonuç elde edilir. Hesapta ``x`` ve ``u`` 40 örnekle kesilmiştir; bu kesme ``0 ≤ n ≤ 39`` aralığında sonucu etkilemez, çünkü ``y[n]`` yalnızca ``k ≤ n`` terimlerini içerir. ``a=0.9`` durumunda dizi daha yavaş yakınsar; ``y[5] = 4.68559`` olur. Bu örnek, ``a`` birden küçük olduğunda sistemin kararlı ve sonlu bir toplama yakınsadığını, ancak yakınsama hızının ``a``'ya bağlı olduğunu gösterir. Şekil 5.2'de iki durum için yazılım ve kapalı form eğrileri üst üste çizilmiştir.
"""

ORNEK_SINUS = """
Üçüncü örnekte, bir sinüzoidal sinyalin hareketli ortalama sistemiyle filtrelenmesi incelenmiştir. ``h[n] = 1`` (``n=0,…,9``) olan 10 örnekli hareketli ortalama, normalize frekansı ``f`` olan sinüsün genliğini ``|sin(πfM)/ (M sin(πf))|`` oranında değiştirir. Burada pay ``M`` ile bölünerek oran ``[0,1]`` aralığına normalize edilmiştir. ``M=10`` için ``f=0.02`` düşük frekans olduğundan oran yaklaşık ``0.936``'dır; ``f=0.20`` ise ``sin(πfM) = sin(2π) = 0`` olduğundan filtrenin tam sıfırına denk gelir ve kalıcı durumdaki çıkış sıfırdır.

Yazılımda 80 örnekli ``x[n] = sin(2π·0.02·n)`` ve ``x[n] = sin(2π·0.20·n)`` sinyalleri ayrı ayrı konvolüsyona sokulmuştur. Genlik oranı, pencerenin tamamen sinyalin içinde kaldığı kalıcı bölgede (``9 ≤ n ≤ 79``) ölçülen tepe çıkışın ``M·max|x|``'e bölünmesiyle bulunmuştur. Pencerenin sinyale girip çıktığı ilk ve son dokuz örnek geçici bölgedir; ``f=0.20`` için çıkış yalnızca bu bölgelerde sıfırdan farklıdır. Şekil 5.3'te zaman alanı çıkışları ve hareketli ortalamanın normalize genlik yanıtı görülmektedir. Bu örnek, frekans seçici bir FIR filtrenin zaman alanındaki konvolüsyonla nasıl gerçekleştiğini ve frekans yanıtının neden önemli olduğunu göstermesi açısından ders niteliğindedir.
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
Sekizinci örnekte, aynı sinyal çifti beş yöntemle hesaplanmış ve sonuçlar karşılaştırılmıştır. Sinyaller, dikdörtgen örneğindeki gibi küçük tutulmuş; böylece tüm yöntemlerin aynı diziyi ürettiği sayısal olarak görülebilmiştir. Tablo 5.6'da her yöntemin doğrudan yönteme göre maksimum mutlak farkı ve ölçülen süresi verilmiştir. Farklar sıfır veya ``10^{-15}`` mertebesindedir; bu, farklı aritmetik yolların aynı matematiksel sonuca yakınsadığını gösterir. Süreler donanıma bağlıdır ve yalnızca bu makinedeki gözlemi yansıtır.
"""

LTI_BOLUM = """
LTI analizi sekmesi, ana ekrandaki ``h[n]`` sinyalini sistemin dürtü yanıtı olarak alır. Analiz; nedensellik, BIBO kararlılığı, belleksizlik, FIR/IIR sınıflandırması, ``Σ|h|``, DC ve Nyquist kazançları, basamak/rampa yanıtları, DTFT genlik/faz/grup gecikmesi ve filtre türü sezgisini üretir. Ayrıca kullanıcı bir giriş sinyali tanımlayarak sistem çıkışını konvolüsyonla hesaplayabilir.

Bu bölümde üç sistem incelenmiştir. Birincisi, beş örnekli hareketli ortalamadır: ``h[n] = 1/5`` (``n=0,…,4``). Nedensel, kararlı, bellekli ve FIR'dır; alçak geçiren bir filtredir. DC kazancı ``H(1) = Σh[n] = 1``, Nyquist kazancı ``H(-1) = Σ(-1)^n h[n] = (1-1+1-1+1)/5 = 0.2``'dir. Beş örnekli pencerenin genlik sıfırları ``ω = ±2π/5, ±4π/5``'tedir; ``ω = π`` bir sıfır olmadığından yüksek frekanslar tamamen değil, 0,2 oranında geçer. İkincisi, ``h[n] = 0.8^n u[n]`` dizisidir. Kuramsal olarak IIR'dir; yazılımda sonlu uzunlukta kesilerek temsil edilir. Kuramsal DC kazancı ``1/(1-0.8) = 5``, Nyquist kazancı ``1/(1+0.8) ≈ 0.556``'dır. Üçüncüsü, ``h[n] = δ[n] - δ[n-1]`` fark alıcıdır. Nedensel, kararlı, bellekli ve FIR'dır; yüksek geçiren bir filtredir. DC kazancı 0, Nyquist kazancı 2'dir.

Tablo 6.1, üç sistemin analiz özetini verir. Şekil 6.1–6.3, her sistem için dürtü yanıtını, basamak yanıtını, genlik yanıtını dB cinsinden ve açılmış fazı gösterir. Genlik yanıtları, hareketli ortalamanın düşük frekansları geçirdiğini, fark alıcının yüksek frekansları vurguladığını ve kesik üstel sistemin alçak geçiren karakterini açıkça ortaya koyar. Hareketli ortalama simetrik, fark alıcı ise antisimetrik dürtü yanıtına sahip olduğundan her ikisinin fazı doğrusaldır (genliğin sıfırlandığı frekanslardaki ``π`` sıçramaları dışında); grup gecikmeleri sırasıyla 2 ve 0,5 örnektir. Kesik üstel sistemin fazı ise doğrusal değildir; gecikmesi frekansa bağlıdır. Grup gecikmesi, sayısal türev yerine ``τ(ω) = Re{DTFT(n·h[n]) / DTFT(h[n])}`` özdeşliğiyle hesaplanmıştır; böylece genlik sıfırlarındaki faz sıçramaları sahte tepeler üretmez.
"""

OZELLIK_BOLUM = """
Özellik doğrulama sekmesi, ana ekrandaki ``x`` ve ``h`` sinyallerine ek olarak üçüncü bir ``g`` sinyali alır ve on bir cebirsel özelliği tek tuşla çalıştırır. Her sonuç ``(gecti, maksimum_fark, ayrinti)`` üçlüsüyle temsil edilir. Arayüz, sonuçları bir tabloda gösterir; seçilen satır için iki tarafın üst üste çizimi ve fark grafiği üretilir. Her özelliğin yanında kısa bir matematiksel kanıt özeti bulunur.

Doğrulanan özellikler şunlardır: değişme, birleşme, dağılma, birim darbe özdeşliği, kaydırma, doğrusallık, zamanla değişmezlik, toplam kuralı, uzunluk kuralı, destek kayması ve enerji Young eşitsizliği. Bu bölümdeki sonuçlar, tohumu 42 olan üreteçle elde edilen ve başlangıç indeksleri farklı üç rastgele sinyal üzerinde alınmıştır: ``x`` 16 örnek (``n ≥ -3``), ``h`` 8 örnek (``n ≥ 2``), ``g`` 8 örnek (``n ≥ 0``). Tamsayı değerli küçük sinyaller kayan nokta hatası üretmediği için farkları hep sıfır gösterir; rastgele ondalık değerler ise sayısal hatanın gerçek büyüklüğünü ortaya çıkarır. Tablo 7.1, on bir özelliğin maksimum farkını ve geçme durumunu listeler. Farklar sıfır veya ``10^{-14}`` mertebesindedir. Karşılaştırma toleransı ``10^{-9}`` değerinin sinyal genliğiyle (en az 1) çarpılmasıyla bulunur; yuvarlama hatası genlikle orantılı büyüdüğünden, mutlak bir tolerans büyük genlikli sinyallerde doğru özellikleri yanlışlıkla "kaldı" gösterirdi.

Şekil 7.1, sıfırdan farklı farkları logaritmik ölçekte ve tolerans çizgisiyle birlikte gösterir; tam eşit çıkan özellikler "0 (tam eşit)", sınırı aşılmayan Young eşitsizliği ise "sağlandı" olarak işaretlenmiştir. Şekil 7.2 ise birleşme özelliğinde iki tarafın üst üste çizimini ve farkını gösterir. Bu görseller, "geçti" bilgisinin yalnızca bir ikili sonuç olmadığını, sayısal büyüklüğünün de raporlanabilir olduğunu vurgular.
"""

PERFORMANS_BOLUM = """
Performans analizi, beş yöntemin farklı sinyal uzunluklarındaki medyan sürelerini ölçer. Ölçümlerde aynı rastgele sinyal çifti kullanılır; her ölçüm beş kez tekrarlanır ve medyan ile standart sapma raporlanır. Süreler duvar saati (wall-clock) süresidir ve donanıma, işletim sistemine, Python/NumPy sürümlerine bağlıdır. Bu nedenle sayılar mutlak değil, aynı ortam içindeki göreli karşılaştırma olarak yorumlanmalıdır.

Ölçüm ortamının ayrıntıları Tablo 8.2'de verilmiştir. Tablo 8.1, ``L = N = M`` için 16'dan 1024'e kadar ikiye katlanan uzunluklarda beş yöntemin medyan sürelerini verir. Şekil 8.1, aynı ölçümü (tablo ve şekil tek bir ölçüm çalıştırmasından üretilir) log-log eksende ve teorik ``O(L²)`` ile ``O(L log L)`` kılavuz eğrileriyle birlikte gösterir.

Ölçümlerin yorumu, tablonun altında ölçülen değerlerden otomatik olarak üretilmiştir. Genel eğilim şudur: doğrudan toplam her ``n`` için bir Python döngüsü çalıştırdığından uzunlukla karesel büyür ve en yavaş yöntemdir. Vektörleştirilmiş ve Toeplitz yöntemleri de ``O(L²)`` işlem yapar, ancak iç işlemleri NumPy'ye devrettikleri için sabit çarpanları çok küçüktür. Toeplitz matrisi ``O(L²)`` bellek gerektirdiğinden uzunluk arttıkça bellek erişimi baskın hâle gelir. Dairesel yöntem ``L`` adet kaydırılmış kopya topladığı için yine ``O(L²)``'dir. FFT yöntemi ``O(L log L)`` olduğundan uzunluk arttıkça diğerlerinden giderek uzaklaşır.

Ölçümlerin sınırlılıkları açıktır. Python yorumlayıcısı ve işletim sistemi arka plan etkinlikleri süreleri etkiler. Çok kısa sürelerde zamanlayıcı çözünürlüğü baskın olabilir. Bu nedenle her ölçüm beş kez tekrarlanmış ve medyan kullanılmıştır; çok kısa sinyallerde (onda bir milisaniyenin altındaki sürelerde) yöntemlerin sıralaması ölçümden ölçüme değişebilir. Daha güvenilir sonuç için daha fazla tekrar, ``timeit`` modülü veya donanım sayacı kullanılabilir; ancak bu projenin amacı, yöntemler arasındaki büyüme eğilimini göstermektir.
"""

TEST_BOLUM = """
Proje, pytest ile otomatikleştirilmiş ⟨TEST_SAYISI⟩ test içerir ve tümü geçmektedir. Testler ⟨TEST_DOSYASI⟩ dosyada şu konulara ayrılmıştır: sinyal modeli, çekirdek yöntemler, hazır sinyaller, ifade güvenliği, özellik doğrulama, LTI analizi, girdi ayrıştırma, dosya giriş-çıkışı, Katman C modülleri, hesaplama katmanının arayüzden bağımsızlığı, performans ölçümü, arayüz testleri ve geliştirme sırasında bulunan hatalar için regresyon testleri. Parametrik testler ayrı örnekler olarak sayılmıştır.

Çekirdek doğrulama için beş yöntemin her biri, rastgele üretilen 200 sinyal çifti üzerinde ``np.convolve`` ile karşılaştırılır. Uzunluklar 1–200 arasında değişir; negatif, pozitif, ondalık ve karmaşık değerler dâhil edilir. Tolerans doğrudan yöntemler için ``1e-9``, FFT için göreli ``1e-8``'dir. Ayrıca yöntemlerin kendi aralarında tutarlılığı, dikdörtgen–üçgen özdeşliği, ``a^n u[n] * u[n]`` kapalı formu, zaman ekseni kuralları ve sınır durumları ayrı testlerle sınanır.

Güvenlik testlerinde otuz yedi zararlı ifade reddedilir. Bunlar arasında ``__import__('os').system(...)``, ``open(...)``, attribute zinciri, ``__class__``, lambda, list comprehension, çok büyük üs (``9**9**9``) ve aşırı uzun ifade bulunur. Arayüz testleri, tek bir Tk kök penceresi üzerinden altı ana sekmeyi açar, örnek yükler, hesaplama yapar ve pencereyi kapatır; regresyon testleri ise sekmelerin sinyal değişince yenilenmesini, iptal edilen hesabın geç sonucunun yok sayılmasını, girişlerin kayıpsız aktarılmasını ve hata mesajlarının Türkçe olmasını denetler. Bu testler, gerçek bir görüntü ortamı yoksa atlanır.

Kapsam ölçümü ``pytest-cov`` ile dal kapsamı olarak alınmıştır. ``konvolusyon/`` paketinin toplam dal kapsamı %⟨KAPSAM⟩'dir. En yüksek kapsam ``sinyal.py``, ``ozellikler.py`` ve ``cekirdek.py`` modüllerindedir; dosya giriş-çıkışı ve bazı hata yolları daha düşük kapsamlıdır çünkü bunlar platforma bağlı istisnaları içerir. Tam test çıktısı Ek-B'de verilmiştir.
"""

KATMAN_C = """
Katman C, çekirdek ve analiz katmanlarının üzerine eklenen sekiz araçtan oluşur. Bu araçlar, konvolüsyonun farklı mühendislik bağlamlarındaki kullanımını gösterir. Her araç, ``konvolusyon/`` paketinde saf bir modül olarak gerçeklenmiş; arayüzde ayrı bir alt sekme olarak sunulmuştur.

Bloklu konvolüsyon, uzun bir sinyalin kısa bir dürtü yanıtıyla filtrelenmesinde kullanılan bindirme-toplama (overlap-add) ve bindirme-saklama (overlap-save) yöntemlerini gerçekler. Blok boyutu parametriktir; sonuç, doğrudan konvolüsyonla karşılaştırılır ve blok sayısı ile işlem sayısı raporlanır. Bu yöntemler, gerçek zamanlı filtrelemede ve büyük veri kümelerinde bellek kullanımını sınırlamak için temel oluşturur.

Fark denklemi çözücü, ``Σ a_k y[n-k] = Σ b_m x[n-m]`` denklemini yinelemeli olarak çözer. Sıfır başlangıç koşulları açıkça belirtilir. Aynı katsayılardan dürtü yanıtı üretilir; yinelemeyle bulunan çıkış, ``h`` ile girişin konvolüsyonuyla karşılaştırılır (Şekil 10.3). ``h`` girişle aynı uzunlukta üretildiğinde iki sonuç bu aralıkta çakışır; ``h`` daha kısa kesilirse fark, IIR sistemlerin sonlu ``h`` ile yaklaşıklanmasının bir hata kaynağı olduğunu gösterir.

Sistem bağlantıları aracı, seri (``h₁ * h₂``), paralel (``h₁ + h₂``) ve geri besleme (``H₁/(1+z^{-1}H₁H₂)``) bağlantılarının eşdeğer dürtü yanıtını üretir. Geri besleme yolundaki bir örneklik ``z^{-1}`` gecikmesi, çıkışın aynı andaki kendisine bağlı olduğu gecikmesiz döngüyü önler. Seri ve paralel bağlantılar sırasıyla birleşme ve dağılma özelliklerinin doğrudan uygulamasıdır. Geri besleme ise sonsuz dürtü yanıtına yol açabileceğinden sonlu bir uzunlukla yaklaşıklanır.

Ters konvolüsyon, ``y = x * h`` verildiğinde ``x``'i yinelemeli polinom bölmesiyle bulur. Gürültüsüz durumda sonuç tama yakın doğrudur; gürültülü durumda ise problem kötü koşullu hale gelir. Arayüz, ``x*h`` ile ``y`` arasındaki artık hatayı gösterir; ``y`` ``h`` ile tam bölünemiyorsa veya bölme sayısal olarak kararsızsa uyarı verir.

Korelasyon aracı, çapraz korelasyon ``r_xy[n] = Σ x[k] h*[k-n]`` ile öz korelasyonu hesaplar ve ``r_xy[n] = x[n] * h*[-n]`` ilişkisini kullanır (``*`` üst simge karmaşık eşleniktir; gerçek sinyallerde etkisizdir). Normalize korelasyon, farklı genlikteki sinyallerin karşılaştırılmasını kolaylaştırır. Bu araç, gecikme kestirimi ve benzerlik analizi için temel oluşturur.

Sürekli zaman yaklaşımı, ``t = kΔ`` anlarında ``y(kΔ) ≈ Δ Σ_i x(iΔ) h((k-i)Δ)`` toplamını kullanır (dikdörtgen kuralı). Dikdörtgen–dikdörtgen örneğinde analitik sonuç üçgendir; Tablo 10.2'de görüldüğü gibi ``Δ`` küçüldükçe maksimum hata ``Δ`` ile orantılı azalır. Bu araç, ayrık ve sürekli zaman arasındaki köprüyü ve örnekleme adımının rolünü gösterir.

Ses aracı, PCM WAV dosyasını okur (çok kanallı dosyalarda kanalların ortalamasını alır), seçilen FIR çekirdeğiyle (hareketli ortalama veya yankı) filtreler, öncesi/sonrası dalga formunu ve genlik spektrumunu çizer, istenirse sonucu 16 bit mono WAV olarak kaydeder. Filtre çıkışının tepe genliği 1'i aşarsa kırpılmaması için kayıttan önce ölçeklenir. Ses çalma platforma bağlı olduğu için zorunlu tutulmamıştır.

2B konvolüsyon aracı, küçük bir gri tonlamalı görüntüyü bulanıklaştırma, keskinleştirme ve Sobel çekirdekleriyle filtreler. Hesaplama modülü ayrıca bir çekirdeğin ayrılabilir olup olmadığını denetler ve ayrılabilir çekirdeklerde 2B konvolüsyonun iki 1B konvolüsyona eşit olduğunu testlerle doğrular. Pillow olmadan da çalışabilmesi için yerleşik bir test deseni kullanılır.
"""

TARTISMA = """
Bulgular, konvolüsyonun farklı algoritmalarla aynı matematiksel sonuca ulaştığını, ancak performans ve sayısal hata profillerinin yönteme göre değiştiğini göstermektedir. Kısa sinyallerde vektörleştirilmiş yöntem yeterli ve anlaşılır bir seçenektir. Uzun sinyallerde FFT'nin sunduğu hız avantajı belirgindir; ancak FFT'de dolgu uzunluğu en az ``N+M-1`` seçilmelidir, aksi hâlde zaman alyasingi oluşur. Toeplitz yöntemi eğitimde doğrusal cebir bağlantısını kurmak için değerlidir, fakat bellek maliyeti onu üretim ortamında sınırlı kılar.

Tasarımda zaman ekseninin sinyal modeline gömülmesi önemli bir kolaylık sağlamıştır. Başlangıç indeksi korunduğu için negatif indeksli, kaydırılmış ve farklı uzunluktaki sinyaller aynı kod yoluyla işlenir. Bu, arayüzde ve testlerde özel durumların azalmasını sağlamıştır. İkinci önemli nokta, hesaplama katmanının arayüzden bağımsız olmasıdır; aynı çekirdek GUI, test ve rapor üretici tarafından kullanılabilmektedir.

Sınırlılıklar da açıktır. Sonsuz destekli sinyaller sonlu pencerelerle temsil edilir; bu, özellikle IIR sistemlerde kesme hatasına yol açar. Sayısal karşılaştırmalarda tolerans kullanılır; toleransın çok sıkı seçilmesi FFT sonuçlarını yanlışlıkla başarısız gösterebilir. Performans ölçümleri tek bir makineye özgüdür ve mutlak süreler genellenemez. Arayüz testleri, görüntü ortamı olmayan CI sistemlerinde atlanır; bu nedenle GUI'nin görsel regresyonu otomatik olarak kapsanmaz.

Gelecek çalışmalar için üç yön önerilebilir. Birincisi, FFT tabanlı bloklu konvolüsyonun gerçek zamanlı ses akışına uygulanmasıdır. İkincisi, kutup-sıfır diyagramlarının ve frekans yanıtı tasarım araçlarının eklenmesidir. Üçüncüsü, arayüzün erişilebilirlik ve uluslararasılaştırma desteğinin genişletilmesidir. Ayrıca, performans ölçümlerinin farklı donanımlarda otomatik olarak tekrarlanması için bir CI matrisi kurulabilir.
"""

SONUC = """
Bu projede, ayrık zamanlı konvolüsyonu hesaplayan, görselleştiren ve LTI sistemleri analiz eden uçtan uca bir platform geliştirilmiştir. Katman A'nın tüm zorunlu bileşenleri (iki sinyal girişi, kendi algoritmasıyla konvolüsyon, üç grafik, kullanılabilir GUI, Word raporu ve testler) tamamlanmıştır. Katman B kapsamında beş yöntem karşılaştırması, flip-and-slide animasyonu, on bir özelliğin doğrulanması, LTI analizi, performans ölçümü ve dışa aktarma özellikleri eklenmiştir. Katman C kapsamında bloklu konvolüsyon, fark denklemi, sistem bağlantıları, ters konvolüsyon, korelasyon, sürekli zaman yaklaşımı, ses ve 2B görüntü araçları gerçeklenmiştir.

Yazılım, ⟨TEST_SAYISI⟩ otomatik test ve hesaplama katmanında %⟨KAPSAM⟩ dal kapsamı ile doğrulanmıştır. Testler; referans karşılaştırması, cebirsel özellikler, güvenlik, zaman ekseni, sınır durumlar, dosya giriş-çıkışı ve arayüz duman testlerini içerir. Raporun tüm sayısal değerleri ve şekilleri, tek komutla yeniden üretilebilen betikler tarafından gerçek hesaplamalardan üretilmiştir. Proje, ders kapsamında istenen çekirdek gereksinimleri karşılamakta; ek araçlar ise isteğe bağlı genişletmeler olarak sunulmaktadır.
"""
