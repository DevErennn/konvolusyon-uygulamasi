# Konvolüsyon Laboratuvarı

Ayrık zamanlı konvolüsyon ve LTI sistem analizi için hazırlanmış Türkçe bir
Python uygulaması. Bu depo, "Sinyaller ve Sistemler" dönem projesinin
teslimidir.

## Hızlı başlangıç (hoca için)

Python 3.10 veya üzeri gerekir. Proje kök dizininde:

```bash
pip install -r requirements.txt
python main.py
```

Testler:

```bash
python -m pytest -q
```

Ayrıntılı ve hoca odaklı kısa rehber:
[`docs/HOCA_ICIN_KILAVUZ.md`](docs/HOCA_ICIN_KILAVUZ.md).

## Güncel durum

| Katman | İçerik | Durum |
|---|---|---|
| A — Çekirdek | Sinyal modeli, 5 konvolüsyon yöntemi, hazır sinyaller, güvenli ifade, girdi ayrıştırma | **Tamamlandı (Aşama 1)** |
| B — Analiz | Özellik doğrulama, LTI analizi, performans ölçümü | **Tamamlandı (Aşama 2)** |
| A — Arayüz | Tkinter sekmeli GUI, Sekme 1 (giriş + 3 grafik + tablo + dışa aktarma), tema, kısayollar | **Tamamlandı (Aşama 3)** |
| B — Sekmeler | Animasyon, özellik doğrulama, LTI, yöntem karşılaştırma | **Tamamlandı (Aşama 4)** |
| C — Ek araçlar | Bloklu konvolüsyon, fark denklemi, bağlantılar, dekonvolüsyon, korelasyon, sürekli zaman, ses, 2B | **Tamamlandı (Aşama 5)** |
| A — Rapor | `rapor.docx` (271 sayfa) ve `rapor.pdf`, tüm şekil/tablolar gerçek hesaplardan | **Tamamlandı (Aşama 6–7)** |

> **Sürüm:** `konvolusyon.__version__ == "0.5.0"`. Bu sürümde `python main.py`
> ile çalışan arayüz, altı sekme (Ek Araçlar dâhil), tam test/lint altyapısı ve
> Word raporu hazırdır. Rapor `rapor_uretici/rapor_olustur.py` ile tek komutla
> yeniden üretilebilir.

## Yapay zeka kullanımı

Bu proje geliştirilirken yapay zeka destekli kod ve metin araçlarından
yararlanılmıştır. Araçlar; kod iskeleti, testler, hata ayıklama ve rapor
metninin düzenlenmesi aşamalarında kullanılmıştır. Üretilen her çıktı
çalıştırılmış ve doğrulanmıştır. Ayrıntılı beyan raporun ön bölümünde ve
[`docs/YAPAY_ZEKA_BEYANI.md`](docs/YAPAY_ZEKA_BEYANI.md) dosyasındadır.

## Kurulum

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Geliştirme ve test ortamı: **Python 3.14.6, NumPy 2.5.0, Matplotlib 3.11.2**
(Windows). Kod Python 3.10+ ile uyumlu yazılmıştır; 3.10/3.11 bu makinede
doğrulanamadı.

## Arayüzü çalıştırma

```bash
python main.py
```

Arayüz altı sekmeden oluşur:

1. **Konvolüsyon (Sekme 1):** x[n] ve h[n] için kaynak seçimi (elle / hazır
   sinyal / ifade / dosyadan), başlangıç indeksi, canlı önizleme; yöntem
   seçimi; x[n], h[n], y[n] grafikleri; n–y[n] tablosu ve durum çubuğu.
2. **Adım adım (Sekme 2):** flip-and-slide animasyonu, oynat/duraklat,
   ileri/geri, hız, n'ye atlama, çarpım terimleri, sayısal döküm ve
   tablo/polinom görünümü.
3. **Özellik doğrulama (Sekme 3):** üçüncü sinyal g ile 11 cebirsel özelliği
   tek tuşla doğrular; seçilen satır için karşılaştırma ve fark grafiği çizer.
4. **LTI analizi (Sekme 4):** nedensellik, BIBO, FIR/IIR, belleksizlik,
   Σ|h|, DC/Nyquist kazancı, h[n], basamak yanıtı, DTFT genlik/faz/grup
   gecikmesi ve giriş-çıkış konvolüsyonu.
5. **Karşılaştırma (Sekme 5):** 5 yöntemin ikili fark matrisi, uzunluk
   taraması (medyan/std, log-log, O(L²)/O(L log L) kılavuzları), iptal.
6. **Ek araçlar (Sekme 6):** Bloklu konvolüsyon, fark denklemi, sistem
   bağlantıları, ters konvolüsyon, korelasyon, sürekli zaman yaklaşımı, WAV
   filtreleme ve 2B görüntü konvolüsyonu alt sekmeleri.

Kısayollar: `Ctrl+Enter` hesapla, `Ctrl+L` temizle, `Ctrl+S` oturum kaydet,
`Ctrl+O` oturum aç, `Space` animasyon oynat/duraklat, `F1` yardım.

Gerçek ekran görüntüsü: [`ornek_ciktilar/ekran_konvolusyon.png`](ornek_ciktilar/ekran_konvolusyon.png).
Yeniden üretmek için (mss gerekir):

```bash
python ornek_ciktilar/arayuz_ekran_goruntusu.py
```

## Testler

```bash
python -m pytest -q
python -m pytest --cov=konvolusyon --cov-report=term-missing
python -m pytest --doctest-modules konvolusyon -q
```

Son çalıştırma: **470 test geçti, 0 atlandı**, `konvolusyon/` dal kapsamı **%92**,
`ruff` ve `mypy` temiz. Ayrıca `--doctest-modules` ile docstring örnekleri
geçmektedir. Tam çıktı: [`test_sonuclari.txt`](test_sonuclari.txt),
[`lint_sonuc.txt`](lint_sonuc.txt).

## Çekirdek kullanım örneği

```python
from konvolusyon import Sinyal, konvolusyon, metinden_sinyal

x = metinden_sinyal("{1, 2, [3], 4}")   # n=0, [3] ile işaretli
h = Sinyal([1, 1], baslangic=0)

y = konvolusyon(x, h, yontem="fft")
print(y.baslangic, y.bitis, y.degerler)
```

Beş yöntem de aynı sözleşmeyi kullanır:

```python
for yontem in ("dogrudan", "vektor", "toeplitz", "dairesel", "fft"):
    y = konvolusyon(x, h, yontem)
    print(yontem, y.uzunluk, y.baslangic)
```

Güvenli ifade üreteci:

```python
from konvolusyon.sinyaller import ifadeden

x = ifadeden("0.5**n * (n >= 0)", baslangic=0, uzunluk=20)
```

Özellik doğrulama ve LTI analizi:

```python
from konvolusyon import Sinyal, hepsini_dogrula, lti_analizi, dtft

x, h = Sinyal([1, 2, 3]), Sinyal([0.5, 0.5])
for ad, sonuc in hepsini_dogrula(x, h):
    print(ad, sonuc.gecti, sonuc.maksimum_fark)

ozet = lti_analizi(h)
print(ozet["nedensel"], ozet["kararli"], ozet["filtre_turu"])
```

Performans ölçümü (makineye bağlı süreler):

```python
from konvolusyon import karsilastir

for satir in karsilastir(256, 256, tekrar=5):
    print(satir["yontem"], satir["medyan_ms"])
```

## Dizin yapısı (mevcut)

```
SistemlerVeSinyalisleme/
├── konvolusyon/            # Tkinter/Matplotlib'den bağımsız hesaplama katmanı
│   ├── sinyal.py           # Değişmez Sinyal modeli
│   ├── cekirdek.py         # 5 konvolüsyon yöntemi + sarmalayıcı
│   ├── sinyaller.py        # Hazır sinyal üreteçleri
│   ├── ifade.py            # AST tabanlı güvenli ifade değerlendirici
│   ├── dogrulama.py        # Metin → Sinyal ayrıştırma
│   ├── ozellikler.py       # Cebirsel özellik doğrulama + kanıtlar
│   ├── lti.py              # Nedensellik, BIBO, basamak/rampa, DTFT
│   ├── performans.py       # Yöntem süre ölçümü ve tarama
│   ├── dosya_io.py         # CSV/TXT/JSON okuma-yazma, oturum
│   ├── bloklu.py           # Bindirme-toplama / bindirme-saklama
│   ├── fark_denklemi.py    # Fark denklemi çözücü
│   ├── baglanti.py         # Seri/paralel/geri besleme bağlantıları
│   ├── dekonvolusyon.py    # Ters konvolüsyon
│   ├── korelasyon.py       # Çapraz ve öz korelasyon
│   ├── sureklizaman.py     # Sürekli zaman yaklaşımı
│   ├── konvolusyon2b.py    # 2B görüntü konvolüsyonu
│   ├── ses.py              # WAV filtreleme yardımcıları
│   ├── hatalar.py          # Türkçe özel istisnalar
│   └── yardimci.py         # Sabitler, günlükleme
├── arayuz/                 # Tkinter + gömülü Matplotlib arayüzü
│   ├── ana_pencere.py      # Ana pencere, menü, sekmeler, tema, kısayollar
│   ├── sekme_konvolusyon.py# Sekme 1: giriş, hesaplama, 3 grafik, tablo
│   ├── sekme_animasyon.py  # Sekme 2: flip-and-slide animasyonu
│   ├── sekme_ozellikler.py # Sekme 3: 11 özelliğin doğrulanması
│   ├── sekme_lti.py        # Sekme 4: LTI ve DTFT analizi
│   ├── sekme_karsilastirma.py # Sekme 5: fark matrisi ve performans taraması
│   ├── sekme_ek_araclar.py # Sekme 6: Katman C alt sekmeleri
│   ├── sinyal_girisi.py    # Yeniden kullanılabilir sinyal giriş paneli
│   ├── grafik_panelleri.py # SinyalGrafigi, GrafikPaneli, birleşik figür
│   ├── ortak.py            # Sinyal sağlayıcı ve sayı biçimlendirme
│   ├── metinler.py         # Tüm arayüz metinleri (Türkçe)
│   ├── temalar.py          # Açık/koyu tema ve yazı boyutu
│   └── ayarlar.py          # Kalıcı kullanıcı ayarları (JSON)
├── testler/                # 470 pytest testi (parametriklerle)
├── rapor_uretici/
│   ├── grafik_uret.py      # 200 dpi rapor şekilleri
│   ├── akis_diyagramlari.py# Algoritma akış diyagramları
│   ├── ekran_goruntusu.py  # Gerçek Tkinter ekran görüntüleri
│   ├── icerik.py           # Rapor metinleri
│   └── rapor_olustur.py    # rapor.docx üretici
├── ornek_ciktilar/
│   ├── rapor/              # Üretilen şekil ve CSV çıktıları
│   ├── asama1_duman.py
│   ├── asama1_duman_cikti.txt
│   ├── arayuz_ekran_goruntusu.py
│   └── ekran_konvolusyon.png
├── docs/
│   ├── VARSAYIMLAR.md
│   ├── MIMARI.md
│   ├── SAVUNMA_HAZIRLIK.md
│   ├── YAPAY_ZEKA_BEYANI.md
│   ├── TESLIM_KONTROL_LISTESI.md
│   └── HOCA_ICIN_KILAVUZ.md
├── main.py                 # Arayüz giriş noktası (python main.py)
├── pyproject.toml
├── requirements.txt
├── rapor.docx              # Word raporu (271 sayfa)
├── rapor.pdf               # Word'den alınan PDF
├── test_sonuclari.txt      # pytest -v + kapsam çıktısı
├── lint_sonuc.txt          # ruff / mypy çıktısı
└── README.md
```

## Belgelenen kurallar

- **Ondalık virgül:** Virgül, iki rakam arasında ve metinde bağımsız bir
  ayırıcı (noktalı virgül, satır sonu veya virgülden sonra gelmeyen boşluk)
  varsa ondalık ayırıcıdır; aksi halde liste ayırıcısıdır.
  `1,5; 2,5` → `[1.5, 2.5]`, `1,5` → `[1, 5]`.
- **Orijin işareti:** `{1, 2, [3], 4}` → başlangıç indeksi `-2`.
- **Zaman ekseni:** `y.baslangic = x.baslangic + h.baslangic`,
  `y.uzunluk = N + M - 1`.
- **Güvenlik:** Kullanıcı ifadeleri `eval` edilmez; AST beyaz listesi,
  uzunluk/derinlik/üs sınırları uygulanır.
- **Katman ayrımı:** `konvolusyon/` paketi `tkinter` veya `matplotlib`
  içe aktarmaz; bu, `testler/test_paket_bagimsiz.py` ile denetlenir.

Ayrıntılar: [`docs/VARSAYIMLAR.md`](docs/VARSAYIMLAR.md),
[`docs/MIMARI.md`](docs/MIMARI.md).

## Lisans / teslim notu

Bu depo bir dönem projesi teslimidir. Öğrenci adı, numarası ve öğretim üyesi
bilgileri rapor aşamasında doldurulacaktır.

