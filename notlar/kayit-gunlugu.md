# Not: Kayit gunlugu

> Eski "kaldığımız yer" kayıtları. Yeni kayıt eklenmez, geçmiş git kayıtlarındadır.

### Açık konular

- **Kaldığımız yer (25.12.2026 22:10, kullanıcı: "her şeyi kaydet… bu sohbet çok uzadı, kapatırsam unutur musun"):**
  - Son işler: Altın › Alım-satım (iki grafik, sade tablo; 1798221651-9cee). Diğer sohbetin akşamki işi depoya alındı: Döviz swapları (1798222856-6f89; yalnızca döviz swapları, Yabancı merkez bankaları sekmesi, Net pozisyon ve Banka grupları) ve Net rezerv'de yabancı MB swapı düzeltmesi (1798219908-de01; birleşik Rezerv 1798219915-ed91). Depodan üretilen Döviz swapları ve Net rezerv canlıyla birebir aynı; birleşik Rezerv'de yalnızca kullanılmayan bir yardımcı işlev fark ediyor.
  - Diğer canlı sürümler 17:33 kaydındaki gibi. Yeni sohbet için rehber dosyanın en başında.
- **Kaldığımız yer (25.12.2026 17:33, kullanıcı: "her şeyi kaydet"):**
  - İki sohbetin işi birleştirildi: Mac'teki bekleyen değişiklikler (Yabancı yatırımcı sayfası; DİBS, Kart, Para, Yurt içi yerleşik mevduat) depoya alındı; depodan üretilen sayfalar panodaki canlı hâlleriyle birebir aynı (dibs, kart, para, yurtici-mevduat, yabanci, swap-altin, kredi, swap-doviz sha256 ile bakıldı).
  - Canlı sürümler: Altın (swap-altin) 1798206357-f265 · Yabancı yatırımcı 1798196249-cc2d · Para 1798208757-26d3 · Yurt içi yerleşik mevduat 1798207590-e2a0 · DİBS 1798193575-08fc · Kart 1798193595-e9cb · Kredi 1798193584-ddb7 · Döviz swapları 1798193600-79d6 · Enerji 1798209277-d3dd ve Hanehalkı 1798209278-9d0b (ikisi bu kayıtta yeni tohum verisiyle güncellendi: EPİAŞ/sınır 24–25.12, BDDK 18.12).
  - **Ders:** diğer sohbet 13:12'de menüyü bütün artifact'lerde yenilerken Enerji ve Hanehalkı'nı eski gömülü veriyle yayımlamıştı; menü yenilemesi depodan pull + build ile yapılır.
  - Yanıt bekleyen: "Menü" düğmesinin (dar ekran) öbür sayfalara yayılması; Altın (ithalat) sayfasına Darphane düğmesi.
- **Kaldığımız yer (25.12.2026 11:00, kullanıcı: "her şeyi kaydet"):**
  - Swap › Altın › Swap sekmesi son hâl (artifact 1798185404-f994): günlükte üç grafik, her birinin kendi bilgi kutusu; altta üç satırlık tek tablo (Altın, ton · Dönüş günü · Yurt dışı işlemleri), satıra tıklayınca ayrıntı. Kaldırılanlar ve kurallar "ALTIN SAYFASI · GEÇERLİ GÖRÜNÜM › 3. Swap" maddesinde.
  - Mac'teki notlar (diğer sohbet, 10:10) bu dosyaya işlendi; Mac'teki diğer dosyalar depoyla aynıydı, yalnızca swap-altin sayfası eskiydi.
  - Altın sayfası 25.12.2026 14:42'de özet paneli + düğmeler düzenine geçti (artifact 1798201649-861b); ayrıntı "ALTIN SAYFASI · GEÇERLİ DÜZEN" maddesinde. Son Mac yedeği 11:00 (commit 4faa9d9), sonraki değişiklikler yalnızca GitHub'da.
- **Kaldığımız yer (25.12.2026 10:05, kullanıcı: "her şeyi kaydet"):**
  - Canlı sürümler: Döviz swapları 1798146656-0b3e (18.12 verisi, hataya dayalı aralık, Sıradaki veriler) · Rezerv 1798181771-547d (brüt rezerv güncel tahmini) · Altın 1798141816-883d · Depo 1798134460-c5da.
  - **GitHub'a gönderildi (25.12.2026 10:07, commit cb36bf2):** yedek/github-bekleyen-2026-12-25.patch uygulandı (swap-doviz/index.html, scripts/artifact_loader_swapdoviz.js, rezerv/index.html, notlar); depodan üretilen iki sayfa canlıdakiyle birebir aynı. Yama yeniden uygulanmaz.
  - **Görev değişti (kullanıcı onayı 25.12.2026 "görevi kur"):** eski "Haftalık carry trade takibi" (trig_01RELxP4qAGz66YTPKo5GnUg) durduruldu. Yerine "Carry trade sayfası · hafta içi güncelleme" (trig_01BcyhiUEwZaUkMvony58oUg), hafta içi 10:17 TR, model claude-sonnet-5-6. Canlı sayfayı temel alır, build_artifact.py çalıştırmaz; yalnızca gömülü BDDK verisini (`BD=`) değiştirir, yeni veri yoksa dokunmaz. 25.12 10:08 denemesi: "yeni veri yok", sayfa değişmedi. Güncelleme adımı bulutta henüz denenmedi (ilk yeni veriyle görülecek).
  - Onay bekleyen: Altın sayfasına Darphane düğmesi.
  - Ocak sınamaları: BDDK Kasım aylık → yabancı swap pozisyonu beklentisi 26,7 ± 2,3; MKK Aralık → üç fon hipotezi (YA1, ABS, IYR).
  - Araştırma betikleri ve verisi: yedek/arastirma-carry-2026-12-25/ (a1–a5 carry sınamaları, g1 brüt rezerv sınaması).
- **Kaldığımız yer (06.12.2026 öğle, kullanıcı: "her şeyi kaydet, bu swap meselesine tekrar döneceğiz"):** Son iş Altın swapları › Satış ve swap sekmesi (haftalık; sağ kutuda swap rakamı iki ince okla +yurt dışı / −bankalar). Dönüşte açık konular: (1) yurt içi swapta g6+g14 düşülmesi (2021–Haz 2024) onay bekliyor; (2) GitHub Actions'ta fetch_urdl.py'nin TCMB'ye ulaşıp ulaşmadığı henüz doğrulanmadı (Actions loguna "URDL" satırına bak; ulaşamazsa haftalık tabloyu tarayıcıdan çekip seed'e ekle); (3) Mart–Temmuz 2026 haftaları gri (yurt dışı swap haftalık bilinmiyor); (4) Kasım ayı uluslararası rezervler tablosu (Ocak ortası) ve WGC Kasım verisiyle 27.11 haftasındaki 60 t swap / ~2 t satış teyidi; (5) Satış ve swap'ta kullanılmayan aylık kod dalı duruyor.
- **Önceki kaldığımız yer (04.12.2026 gece, kullanıcı "yarın buradan devam edeceğiz"):** Son iş Yurt içi yerleşik mevduat sayfasıydı (arındırılmış/arındırılmamış düğmesi eklendi, zirve/dip kaldırıldı). **Bekleyen öneri:** Yurt içi yerleşik mevduat stokunu 2024 öncesine geriye doğru hesaplamak — $$\text{Stok}_{t-1} = \text{Stok}_t - (\text{Arındırılmış değişim}_t + \text{Parite etkisi}_t)$$ (denklik 2024-07 ve 2026-11'de birebir tuttu); 2024 öncesi hesaplanmış stok grafikte ayrı tonla işaretlenecek. Kullanıcı henüz onay vermedi; onaysız eklenmez.
- Yedekler (04.12.2026): GitHub main (tüm geçmiş; etiket/dal açma bu ortamdan izinli değil); Pertavsız/evds-dashboard (güncel kopya + yedek/evds-site-2026-12-04.zip/.bundle); sohbete gönderilen zip.
