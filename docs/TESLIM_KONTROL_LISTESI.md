# Teslim Öncesi Kontrol Listesi

Bu liste, projeyi GitHub'a yüklerken ve hocaya teslim ederken unutulmaması
gereken adımları özetler.

## 1. Kişisel bilgileri doldur

`rapor.docx` dosyasını Word'de aç ve aşağıdaki alanları doldur:

- Kapak: `[ÜNİVERSİTE ADI]`, `[FAKÜLTE / BÖLÜM]`, `[Ad Soyad]`,
  `[Öğrenci No]`, `[Öğretim Üyesi]`, `[Teslim Tarihi]`
- Beyan sayfası: Ad Soyad, Öğrenci No, Tarih, İmza
- Yapay Zeka Kullanım Beyanı sayfası: istersen imzala
- Word'de `Ctrl+A` → `F9` ile alanları güncelle, ardından kaydet ve
  `rapor.pdf` olarak yeniden dışa aktar.

## 2. Son kontroller

```powershell
python -m pytest -q
python -m ruff check .
python -m mypy konvolusyon arayuz testler rapor_uretici main.py
python main.py
```

Beklenen:

- `470 passed`
- `All checks passed!`
- `Success: no issues found`
- Arayüz hatasız açılır.

Ayrıca kontrol et:

- `rapor.docx` ve `rapor.pdf` açılıyor; rapor 271 sayfa ve boş sayfa yok.
- `test_sonuclari.txt` ve `lint_sonuc.txt` güncel.
- `docs/YAPAY_ZEKA_BEYANI.md` mevcut.

## 3. GitHub'a yükleme

```powershell
git init
git add .
git commit -m "Konvolüsyon Laboratuvarı dönem projesi"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADI/REPO_ADI.git
git push -u origin main
```

Notlar:

- `.gitignore` sayesinde `.venv`, `__pycache__`, test/lint cache'leri ve
  loglar yüklenmez.
- `rapor.docx`, `rapor.pdf`, `rapor_uretici/` ve `ornek_ciktilar/` depoda
  görünür.
- Repo'yu public veya private yapmayı unutma.

## 4. Hocaya teslim

- Tercih edilen teslim: `rapor.pdf` + `rapor.docx` + kaynak kod klasörü.
- Kaynak kod için masaüstünde `Konvolusyon_Laboratuvari_Teslim.zip`
  oluşturulabilir; zip proje kökünün içine konmamalıdır.
- Hocanın istediği dosya adı biçimine (Ad_Soyad_Proje gibi) dikkat et.

## 5. İsteğe bağlı komutlar

```powershell
python -m pytest --doctest-modules konvolusyon -q
python -m rapor_uretici.rapor_olustur --mevcut
python ornek_ciktilar/arayuz_ekran_goruntusu.py
```
