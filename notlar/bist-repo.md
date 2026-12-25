# Not: Bist repo

- BIST Repo (Likidite'nin alt başlığı, sub:true; 01.12.2026): https://claude.ai/artifact/6dHfN53KirkpnbXdRacsz2 (slug 2d8ebcab-ac17-4063-bf6a-6c6a2c8d5b7b). Tüm artifact'lerin menüsünde güncel (01.12.2026 yeniden yayınlandı).

### BIST Repo bölümü (bist-repo/, 01.12.2026)
- Kullanıcı isteği: "evds'den ortalama faiz ve işlem hacmini ekle". bie_onrepofbap Borsa İstanbul Gecelik Repo: TP.AOFOBAP ağırlıklı ortalama faiz (%), TP.IHBAP işlem hacmi (TL → milyar TL gösterim), iş günü, 27.12.2018'den. Diğer aday: bie_rtrnr repo ve ters repo işlemleri (TP.RP01.MYR müşterilerle repo, .RP02 ters repo, .RP03 mali kuruluşlararası repo, .RP04 ters repo; 1999'dan), bie_pyrepo açık piyasa repo (aylık).
- Başlık altında yalnızca "Borsa İstanbul gecelik repo piyasası" (kullanıcı isteği). Düzen Döviz İşlemleri'yle aynı (değer kutusu yok, sağ üst kutu, kesikli imleç, tekerlek yakınlaştırma, sürükle-kaydır, küçük tooltip). Grafik: hacim çubukları (koyu mavi, sol eksen milyar TL) + faiz turuncu çizgi (sağ eksen %, 0'dan). Tooltip: tarih, faiz, hacim. Sağ kutu: aralıkta son gün faizi, aralığın hacim ağırlıklı ortalama faizi = Σ(faiz × hacim) ÷ Σ hacim (Claude önerisi, onay bekliyor), toplam hacim, günlük ortalama hacim; tıklanan günde faiz ve hacim. Tarih 1W…5Y, Tümü; varsayılan YTD.
- Veri data/bistrepo.json (v, r); artifact scripts/artifact_loader_bistrepo.js.
