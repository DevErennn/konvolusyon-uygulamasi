"""Arayüzde görünen tüm metinler tek yerde.

Metinleri buradan toplamak, ileride çok dilli destek eklemeyi ve tutarlı
Türkçe kullanımı kolaylaştırır. Kodda sabit metin yazılmaz.
"""

from __future__ import annotations

METINLER: dict[str, str] = {
    # Genel
    "uygulama_basligi": "Konvolüsyon Laboratuvarı",
    "uygulama_altbasligi": "Ayrık Zamanlı Konvolüsyon ve LTI Sistem Analizi",
    "hazir": "Hazır",
    "tamam": "Tamam",
    "iptal": "İptal",
    "kapat": "Kapat",
    "temizle": "Temizle",
    "hesapla": "Hesapla",
    "kopyala": "Kopyala",
    "goz_at": "Göz At…",
    "hata": "Hata",
    "uyari": "Uyarı",
    "bilgi": "Bilgi",
    "hata_bellek": "Bellek yetersiz. Daha kısa sinyal veya FFT yöntemini deneyin.",
    "hata_beklenmeyen": "Beklenmeyen bir hata oluştu ({tur}): {ayrinti}\nAyrıntı günlük dosyasına yazıldı.",
    # Sekmeler
    "sekme_konvolusyon": "Konvolüsyon",
    "sekme_animasyon": "Adım Adım",
    "sekme_ozellikler": "Özellikler",
    "sekme_lti": "LTI Analizi",
    "sekme_karsilastirma": "Karşılaştırma",
    "sekme_ek_araclar": "Ek Araçlar",
    # Sinyal girişi
    "kaynak": "Kaynak",
    "kaynak_elle": "Elle",
    "kaynak_hazir": "Hazır sinyal",
    "kaynak_ifade": "İfade",
    "kaynak_dosya": "Dosyadan",
    "degerler": "Değerler",
    "degerler_ipucu": "örn. 1, 2, [3], 4   veya   1 2 3 4",
    "ifade": "İfade",
    "ifade_ipucu": "örn. 0.5**n * (n >= 0)",
    "baslangic": "Başlangıç (n)",
    "uzunluk": "Uzunluk",
    "sinyal_adi": "Sinyal",
    "dosya_sec": "Dosya Seç…",
    "dosya_sec_penceresi": "Sinyal dosyası seç",
    "dosya_sec_penceresi_tum": "Tüm dosyalar",
    "dosya_yuklenmedi": "Dosya seçilmedi",
    "dosya_yuklendi": "Yüklendi: {ad} ({n} örnek)",
    "parametreler": "Parametreler",
    # Konvolüsyon sekmesi
    "yontem": "Yöntem",
    "yontem_otomatik": "Otomatik",
    "yontem_dogrudan": "Doğrudan toplam",
    "yontem_vektor": "Vektörleştirilmiş",
    "yontem_toeplitz": "Toeplitz matris",
    "yontem_dairesel": "Dairesel",
    "yontem_fft": "FFT tabanlı",
    "degistir": "x ↔ h",
    "ornek_yukle": "Örnek Yükle",
    "disa_aktar": "Dışa Aktar",
    "grafik_png": "Grafik — PNG",
    "grafik_pdf": "Grafik — PDF",
    "grafik_svg": "Grafik — SVG",
    "sonuc_csv": "Sonuç — CSV",
    "sonuc_txt": "Sonuç — TXT",
    "sonuc_json": "Sonuç — JSON",
    "oturum_json": "Oturum — JSON",
    "sonuc_tablosu": "Sonuç tablosu",
    "sutun_n": "n",
    "sutun_y": "y[n]",
    "sutun_deger": "Değer",
    "tablo_kopyalandi": "{n} satır panoya kopyalandı.",
    "veri_yok": "Veri yok",
    "hesaplaniyor": "Hesaplanıyor…",
    "iptal_edildi": "Hesaplama iptal edildi.",
    "girdi_degisti": "Girdi değişti; y[n] önceki hesaba ait. Güncellemek için Hesapla'ya basın.",
    "yontem_cok_yavas": (
        "{n}×{m} örnek için '{yontem}' yöntemi çok yavaş veya bellek açısından "
        "pahalı. 'Otomatik' ya da 'FFT tabanlı' yöntemi seçin."
    ),
    "alt_tasma": " | UYARI: sonuç tamamen sıfır; olası alt taşma",
    "hazir_degil": "Önce Hesapla düğmesine basın.",
    "grafik_kaydedildi": "Grafik kaydedildi: {yol}",
    "sonuc_kaydedildi": "Sonuç kaydedildi: {yol}",
    "oturum_kaydedildi": "Oturum kaydedildi: {yol}",
    "oturum_acildi": "Oturum açıldı: {yol}",
    "dosya_kaydet": "Kaydet",
    "dosya_ac": "Aç",
    # Durum çubuğu
    "durum_hazir": "Hazır. Sinyalleri girin ve Hesapla'ya basın.",
    "durum_ozet": (
        "Yöntem: {yontem} | Süre: {sure:.2f} ms | N={n}, M={m}, "
        "N+M−1={uzunluk} | n∈[{bas}, {son}] | maks={maks} (n={maks_n}) | "
        "Σy={toplam} | E={enerji}"
    ),
    # Menü
    "menu_dosya": "Dosya",
    "menu_oturum_ac": "Oturum Aç…",
    "menu_oturum_kaydet": "Oturum Kaydet…",
    "menu_disa_aktar": "Dışa Aktar",
    "menu_cikis": "Çıkış",
    "menu_gorunum": "Görünüm",
    "menu_tema_acik": "Açık Tema",
    "menu_tema_koyu": "Koyu Tema",
    "menu_yazi_buyut": "Yazı Boyutunu Büyüt",
    "menu_yazi_kucult": "Yazı Boyutunu Küçült",
    "menu_yardim": "Yardım",
    "menu_kullanim": "Kullanım Kılavuzu",
    "menu_konvolusyon_nedir": "Konvolüsyon Nedir?",
    "menu_hakkinda": "Hakkında",
    # Kısayollar
    "kisayol_hesapla": "Ctrl+Enter",
    "kisayol_temizle": "Ctrl+L",
    "kisayol_kaydet": "Ctrl+S",
    "kisayol_ac": "Ctrl+O",
    "kisayol_yardim": "F1",
    # Yardım pencereleri
    "yardim_baslik": "Kullanım Kılavuzu",
    "yardim_metni": (
        "1) Konvolüsyon sekmesinde x[n] ve h[n] panellerinden sinyalleri girin.\n"
        "   • Elle: değerleri virgül/boşlukla ayırın; n=0 konumunu [ ] ile\n"
        "     işaretleyebilirsiniz (örn. {1, 2, [3], 4}).\n"
        "   • Hazır sinyal: listeden seçip parametreleri ayarlayın.\n"
        "   • İfade: n değişkenini kullanan güvenli bir ifade yazın.\n"
        "   • Dosyadan: CSV/TXT (n,deger) veya JSON yükleyin.\n"
        "2) Yöntemi seçin (varsayılan Otomatik).\n"
        "3) Hesapla'ya basın. x[n], h[n] ve y[n] grafikleri çizilir.\n"
        "4) Dışa Aktar menüsünden grafik veya sonucu kaydedin.\n\n"
        "Diğer sekmeler:\n"
        "• Adım Adım: flip-and-slide animasyonu; Oynat/Duraklat, ileri/geri,\n"
        "  hız ve tabloyla konvolüsyon görünümü.\n"
        "• Özellikler: değişme, birleşme, dağılma vb. tek tuşla doğrulanır.\n"
        "• LTI Analizi: nedensellik, BIBO, basamak yanıtı, DTFT genlik/faz.\n"
        "• Karşılaştırma: 5 yöntemin fark matrisi ve log-log süre taraması.\n"
        "• Ek Araçlar: bloklu konvolüsyon, fark denklemi, bağlantılar, ters\n"
        "  konvolüsyon, korelasyon, sürekli zaman, ses ve 2B görüntü.\n\n"
        "Kısayollar: Ctrl+Enter hesapla, Ctrl+L temizle, Ctrl+S kaydet,\n"
        "Ctrl+O oturum aç, F1 yardım, Space animasyonu oynat/duraklat."
    ),
    "konvolusyon_nedir_baslik": "Konvolüsyon Nedir?",
    "konvolusyon_nedir_metni": (
        "Ayrık zamanlı iki sinyalin konvolüsyonu\n\n"
        "    y[n] = Σ_k x[k] · h[n−k]\n\n"
        "olarak tanımlanır. Sezgisel olarak h[n] ters çevrilip kaydırılır ve\n"
        "her kaydırma konumunda x ile çarpılıp toplanır (flip-and-slide).\n\n"
        "LTI bir sistemin girişine x[n] uygulandığında çıkış, girişin sistemin\n"
        "dürtü yanıtı h[n] ile konvolüsyonudur. Sonuç uzunluğu N+M−1, başlangıç\n"
        "indeksi ise iki sinyalin başlangıç indekslerinin toplamıdır."
    ),
    "hakkinda_baslik": "Hakkında",
    "hakkinda_metni": (
        "Konvolüsyon Laboratuvarı\n"
        "Sistemler ve Sinyal İşleme dersi dönem projesi\n\n"
        "Ayrık zamanlı konvolüsyon, LTI analizi ve görselleştirme.\n"
        "Sürüm: {surum}"
    ),
    "baslangic_kisa": "Başlangıç",
    # Sekme 2 — adım adım animasyon
    "anim_sinyalleri_al": "Sinyalleri Al",
    "anim_oynat": "Oynat",
    "anim_duraklat": "Duraklat",
    "anim_sifirla": "Sıfırla",
    "anim_geri": "◀ Geri",
    "anim_ileri": "İleri ▶",
    "anim_hiz": "Hız",
    "anim_carpim": "Çarpım terimlerini göster",
    "anim_tablo": "Tabloyla göster",
    "anim_bitti": "Animasyon son adıma ulaştı.",
    "anim_veri_yok": "Önce Konvolüsyon sekmesinde sinyal girin, sonra Sinyalleri Al'a basın.",
    "anim_cok_uzun": "Animasyon için sinyaller çok uzun (en fazla {maks} örnek).",
    "anim_bilgi": "x: N={n}, h: M={m} | y: {uzunluk} adım | n ∈ [{bas}, {son}]",
    "anim_ust_baslik": "x[k] ve h[n−k]  (n = {n})",
    "anim_orta_baslik": "Çarpım terimleri  x[k]·h[n−k]",
    "anim_alt_baslik": "y[n] — adım {adim}/{toplam}",
    "anim_dokum_baslik": "Adım dökümü",
    "anim_dokum_satiri": "y[{n}] = {ifade}",
    "anim_tablo_cok_buyuk": "Tablo görünümü için N·M ≤ {maks} olmalı.",
    "anim_tablo_baslik": "Tabloyla konvolüsyon — {ad}",
    "anim_polinom": (
        "Polinom yorumu: x[n] ve h[n], X(z) ve H(z) polinomlarının "
        "katsayılarıdır; y[n] bu iki polinomun çarpımının katsayılarıdır."
    ),
    "anim_kosegen": "Köşegen toplamları (n = k + j):",
    # Sekme 3 — özellik doğrulama
    "ozellik_sinyalleri_al": "Sinyalleri Al",
    "ozellik_g": "Üçüncü sinyal g[n]",
    "ozellik_tolerans": "Tolerans",
    "ozellik_dogrula": "Hepsini Doğrula",
    "ozellik_tablo_baslik": "Özellik doğrulama sonuçları",
    "ozellik_sutun_ad": "Özellik",
    "ozellik_sutun_fark": "Maksimum fark",
    "ozellik_sutun_sonuc": "Sonuç",
    "ozellik_sutun_aciklama": "Açıklama",
    "ozellik_gecerli": "✓ Geçti",
    "ozellik_kaldi": "✗ Kaldı",
    "ozellik_kanit": "Kanıt özeti ve ayrıntı",
    "ozellik_sec": "Ayrıntı için bir satır seçin.",
    "ozellik_hazir": "Sinyalleri alın, g[n] girin ve Hepsini Doğrula'ya basın.",
    "ozellik_sinyal_bilgi": "x: N={n} (a={ax}), h: M={m} (a={ah})",
    "ozellik_cok_uzun": "Sinyaller uzun ({maks} örnekten büyük); doğrulama yavaş olabilir.",
    "ozellik_basarili": "{n} özelliğin tamamı geçti.",
    "ozellik_basarisiz": "{n} özellikten {k} tanesi kaldı.",
    "ozellik_fark_grafigi": "Fark grafiği",
    "ozellik_skaler_baslik": "Sayısal karşılaştırma",
    # Sekme 4 — LTI
    "lti_h_al": "h'yi Al",
    "lti_yeniden": "Yeniden Çiz",
    "lti_olcek": "|H| ölçeği",
    "lti_lineer": "Lineer",
    "lti_db": "dB",
    "lti_giris": "Giriş x[n]",
    "lti_cikis": "Çıkışı Hesapla",
    "lti_h_yok": "Önce Konvolüsyon sekmesinde h[n] girin, sonra h'yi Al'a basın.",
    "lti_ozet": "Sistem özeti",
    "lti_nedensel": "Nedensel",
    "lti_kararli": "BIBO kararlı",
    "lti_sinif": "Sınıf",
    "lti_belleksiz": "Belleksiz",
    "lti_sum_abs": "Σ|h|",
    "lti_dc": "DC kazancı H(1)",
    "lti_nyquist": "Nyquist kazancı H(−1)",
    "lti_filtre": "Filtre türü",
    "lti_evet": "Evet",
    "lti_hayir": "Hayır",
    "lti_veri_yok": "h[n] verisi yok.",
    "lti_cok_uzun": "Dürtü yanıtı çok uzun ({maks} örnekten büyük); DTFT hesaplanmadı.",
    "lti_hazir": "h[n] yüklendi; sistem özellikleri ve yanıtlar hesaplandı.",
    "lti_kesme": "Not: {uyari}",
    "lti_kanal_h": "h[n] (dürtü yanıtı)",
    "lti_kanal_s": "s[n] (basamak yanıtı)",
    "lti_kanal_hf": r"$|H(e^{j\omega})|$",
    "lti_kanal_faz": "Faz (rad)",
    "lti_kanal_gd": "Grup gecikmesi",
    "lti_kanal_cikis": "Giriş x[n] ve çıkış y[n]",
    "lti_giris_yok": "Giriş sinyali yok; değer girin veya Konvolüsyon sekmesindeki x[n]'i kullanın.",
    "lti_cikis_hazir": "Çıkış hesaplandı: y[n] = x[n] * h[n].",
    # Sekme 5 — karşılaştırma
    "kars_matris": "Yöntem farkları",
    "kars_matris_hesapla": "Matrisi Hesapla",
    "kars_matris_bilgi": "İkili maksimum |fark| (destekler dahil).",
    "kars_sutun_yontem": "Yöntem",
    "kars_tarama": "Uzunluk taraması",
    "kars_baslangic": "Başlangıç",
    "kars_bitis": "Bitiş",
    "kars_adim": "Adım",
    "kars_tekrar": "Tekrar",
    "kars_baslat": "Ölçümü Başlat",
    "kars_iptal": "İptal",
    "kars_tarama_uyari": (
        "Her ölçüm belirtilen sayıda tekrarlanır; döngülü yöntemler işlem "
        "sınırını aşarsa atlanır."
    ),
    "kars_kopyala": "Ortamı Kopyala",
    "kars_hazir": "Hazır.",
    "kars_olcuyor": "Ölçülüyor… {oran:.0f}%",
    "kars_bitti": "Ölçüm bitti: {n} ölçüm, {atlanan} atlandı.",
    "kars_iptal_edildi": "Ölçüm iptal edildi.",
    "kars_gecersiz": "Aralık geçersiz: başlangıç ≥ 2, bitiş ≥ başlangıç ve adım > 0 olmalı.",
    "kars_cok_nokta": "En fazla {maks} uzunluk noktası seçilebilir.",
    "kars_matris_kirp": "Sinyaller {maks} örneğe kırpılarak karşılaştırıldı.",
    "kars_matris_hazir": "Fark matrisi hesaplandı.",
    "kars_sinyal_yok": "Mevcut sinyal yok; örnek sinyaller kullanıldı.",
    "kars_grafik": "Yöntem performansı (log-log)",
    "kars_grafik_veri_yok": "Ölçüm verisi yok. 'Ölçümü Başlat'a basın.",
    "kars_ortam_kopyalandi": "Ölçüm ortamı bilgisi panoya kopyalandı.",
    # Sekme 6 — Ek araçlar
    "ek_bloklu": "Bloklu",
    "ek_fark": "Fark Denklemi",
    "ek_baglanti": "Bağlantılar",
    "ek_ters": "Ters Konvolüsyon",
    "ek_korelasyon": "Korelasyon",
    "ek_surekli": "Sürekli Zaman",
    "ek_ses": "Ses",
    "ek_2b": "2B Görüntü",
    "ek_calistir": "Çalıştır",
    "ek_tamam": "Hesaplama tamamlandı.",
    "ek_veri_yok": "Veri yok.",
    "ek_ana_sinyaller": "Ana Konvolüsyon sekmesindeki x[n] ve h[n] kullanılır.",
    "ek_blok_yontem": "Blok yöntemi",
    "ek_blok_boyutu": "Blok boyutu",
    "ek_blok_ozet": "Yöntem: {yontem} | Blok: {blok} | Blok sayısı: {sayi} | İşlem: {islem} | Maks |fark|: {fark:.3g}",
    "ek_blok_sonuc": "Bloklu konvolüsyon sonucu",
    "ek_blok_fark": "Doğrudan sonuca göre fark",
    "ek_b": "b katsayıları",
    "ek_a": "a katsayıları",
    "ek_x": "x[n]",
    "ek_h": "h[n]",
    "ek_h_uzunluk": "h uzunluğu",
    "ek_uzunluk": "Uzunluk",
    "ek_fark_cikis": "Fark denklemi çıkışı y[n]",
    "ek_fark_durtu": "Dürtü yanıtı h[n]",
    "ek_baglanti_tur": "Bağlantı türü",
    "ek_baglanti_sonuc": "Eşdeğer dürtü yanıtı",
    "ek_ters_ozet": "Ters konvolüsyon tamamlandı; maks |artık| = {fark:.3g}",
    "ek_ters_uyari": "UYARI: artık yüksek ({fark:.3g}); y, h ile tam bölünmüyor veya problem kararsız.",
    "ek_ters_sonuc": "Geri bulunan x[n]",
    "ek_ters_artik": "Artık (y − x*h)",
    "ek_korelasyon_ozet": "Korelasyon uzunluğu: {n} (normalize edildi)",
    "ek_korelasyon_sonuc": "Normalize korelasyon",
    "ek_dt": "dt",
    "ek_surekli_ozet": "dt = {dt:g}; çıktı {n} örnek.",
    "ek_surekli_giris": "Örneklenmiş x ve h",
    "ek_surekli_cikis": "Sürekli zaman yaklaşımı y(t)",
    "ek_dosya_sec": "WAV Seç…",
    "ek_cekirdek": "Çekirdek",
    "ek_parametre": "Parametre",
    "ek_filtrele": "Filtrele",
    "ek_kaydet": "WAV Kaydet",
    "ek_ses_veri_yok": "Önce bir WAV dosyası seçin.",
    "ek_ses_ozet": "Filtreleme tamamlandı; {n} örnek.",
    "ek_ses_once": "Önce (giriş)",
    "ek_ses_sonra": "Sonra (filtrelenmiş)",
    "ek_ses_spektrum": "Genlik spektrumu",
    "ek_ses_olceklendi": " (tepe genlik {tepe:.2f} olduğundan kırpılmaması için ölçeklendi)",
    "ek_ses_uyari": "Önce bir WAV dosyası seçip filtreleyin.",
    "ek_2b_veri_yok": "2B veri yok.",
    "ek_2b_ozet": "Giriş {h}×{w}; çekirdek {kh}×{kw}; çıkış full konvolüsyon.",
    "ek_2b_giris": "Giriş görüntüsü",
    "ek_2b_cikis": "Çıkış görüntüsü",
}
