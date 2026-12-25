# Not: Uzlasmali

- Uzlaşmalı Vadeli Döviz (Döviz İşlemleri'nin alt başlığı, sub:true; 01.12.2026): https://claude.ai/artifact/2W52R9eoDm6TSbG56YKtWc (slug 0c283029-1704-4edf-a041-9daac739cf41). Özellikler aşağıda.

### Uzlaşmalı Vadeli Döviz bölümü (uzlasmali/, 01.12.2026)
- Kullanıcı isteği: "döviz işlemleri başlığı altına uzlaşmalı vadeli döviz işlemlerini ekle, sadece tcmb ve bist uzlaşmalı olanları". Seriler (bie_tluzvdov, iş günü, milyon $): TP.TLUZVADDOV.S1 BIST VİOP nezdinde (2021-01'den; 2025-03'ten beri hep 0), .S2 TCMB nezdinde (2023-04-14'ten) TL uzlaşmalı vadeli döviz **satım işlemleri — günlük yeni işlem (akım)**. .S3 "Toplam döviz satım pozisyonu" = açık pozisyon stoku (ör. 23–30.11.2026 S2'nin birikimi: 595 → 5.464,5), kullanıcı istemediği için kullanılmıyor (öneri olarak sunulabilir).
- Sayfa Döviz İşlemleri düzeninin aynısı: değer kutusu yok; sağ üstte kutu (seçili aralık ya da tıklanan gün: toplam mn $, VİOP ve TCMB tutar + pay %, günlük ortalama); grafik tam genişlik, günlük yığılmış çubuk (VİOP koyu mavi altta, TCMB turuncu üstte), kesikli imleç, fare tekerleğiyle yakınlaştırma, küçük tooltip (tarih + günlük satış toplamı). Hareketli ortalama yok. Tarih 1W…5Y, Tümü; varsayılan YTD. Birim milyon $ (1 ondalık).
- Veri data/uzlasmali.json (anahtarlar b, c); artifact scripts/artifact_loader_uzlasmali.js.
