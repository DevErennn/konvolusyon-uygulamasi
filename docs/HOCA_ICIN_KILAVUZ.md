# Hoca İçin Kısa Kullanım Kılavuzu

Bu proje, ayrık zamanlı iki sinyalin konvolüsyonunu hesaplayan ve sonucu
grafiklerle gösteren Türkçe bir masaüstü uygulamasıdır. Kurulumdan sonra
internet bağlantısı gerekmez; harici bir servis veya veritabanı kullanmaz.

## 1. Gereksinimler

- Python 3.10 veya üzeri (geliştirme ve test: Python 3.14.6)
- Windows, Linux veya macOS
- Tkinter (Windows'ta Python ile birlikte gelir; Linux'ta `python3-tk`
  paketi gerekebilir)

## 2. Kurulum

Zip'i çıkarın veya depoyu klonlayın. Terminali proje kök dizininde açın.

İsteğe bağlı ama önerilen sanal ortam:

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

Bağımlılıkları kurun:

```bash
pip install -r requirements.txt
```

## 3. Uygulamayı çalıştırma

```bash
python main.py
```

`python` bulunamazsa Windows'ta `py main.py`, Linux/macOS'ta
`python3 main.py` deneyin. Ana pencere açılır.

## 4. Hızlı deneme

1. **Konvolüsyon** sekmesinde x[n] için `1, 2, 3`, h[n] için `1, 1`
   girin (başlangıç indeksleri `0`).
2. **Hesapla** düğmesine basın.
3. Sonuç: `y[n] = 1, 3, 5, 3` ve üç grafik (x[n], h[n], y[n]) görünür.

Ek kontroller:

- **Orijin işareti:** x[n] alanına `{1, 2, [3], 4}` yazın; grafik `n = -2`
  indeksinden başlar.
- **Yöntemler:** Yöntem kutusundan beş yöntemi tek tek seçin; sonuç
  değişmez.
- **Adım Adım** sekmesi: Oynat/Duraklat ile flip-and-slide animasyonu.
- **LTI Analizi** sekmesi: h[n] = `1, 1, 1` için nedensel, kararlı, FIR ve
  DC kazancı `3` sonucu görülür.
- **Ek Araçlar** sekmesi: bloklu konvolüsyon, fark denklemi, korelasyon,
  sürekli zaman, ses ve 2B konvolüsyon alt sekmeleri.

## 5. Testler

```bash
python -m pytest -q
```

Beklenen sonuç: **470 passed**.

Kapsam ve kod kalitesi (isteğe bağlı):

```bash
python -m pytest --cov=konvolusyon --cov-report=term-missing
python -m ruff check .
python -m mypy konvolusyon arayuz testler rapor_uretici main.py
```

Beklenen: yaklaşık **%92** dal kapsamı, `ruff` temiz, `mypy` temiz.

## 6. Rapor

- `rapor.docx`: Word raporu
- `rapor.pdf`: Aynı raporun PDF çıktısı
- `test_sonuclari.txt`: Tam pytest ve kapsam çıktısı
- `lint_sonuc.txt`: ruff ve mypy çıktısı

## 7. Sorun giderme

| Sorun | Çözüm |
|---|---|
| `No module named numpy/matplotlib` | `pip install -r requirements.txt` çalıştırın |
| `python` bulunamadı | Windows'ta `py`, Linux/macOS'ta `python3` kullanın |
| `pytest` bulunamadı | `python -m pytest -q` kullanın |
| Linux'ta `No module named tkinter` | `sudo apt install python3-tk` |
| Grafik penceresi açılmıyor | Masaüstü oturumunda çalıştırın; SSH/başsız ortamda GUI açılmaz |
| İlk kurulum yavaş | Normal; NumPy, Matplotlib ve SciPy indirilir |

## 8. Kısa dosya haritası

| Klasör / dosya | İçerik |
|---|---|
| `konvolusyon/` | Hesaplama katmanı (Tkinter/Matplotlib bağımsız) |
| `arayuz/` | Tkinter arayüzü ve sekmeler |
| `testler/` | pytest testleri |
| `rapor_uretici/` | Word raporu ve şekil üreticileri |
| `ornek_ciktilar/` | Örnek grafikler ve ekran görüntüleri |
| `docs/` | Varsayımlar, mimari, savunma notları ve bu kılavuz |
| `main.py` | Uygulama giriş noktası |
