# EVDS Pano — proje notları

Bu dosya projenin kalıcı hafızasıdır; değişiklik yaptıkça güncel tut.


# EVDS Dinamik Ekonomi Sitesi

## 1. Amaç
TCMB EVDS'te yayımlanan verileri **bir çırpıda anlaşılacak şekilde** görselleştirmek. Proje EVDS'teki pek çok veri grubunu kapsayacak şekilde zamanla büyür.
- Her gösterge için tek bakışta: son değer, önceki döneme göre değişim, yön (↑/↓) ve kısa bir grafik.
- Teknik terimler bir cümlelik sade açıklamayla verilir.
- Her grafiğin altında son veri tarihi, kaynak seri kodları ve (varsa) uygulanan formül yer alır.
- Göstergeler EVDS kategorilerine göre bölümlere ayrılır (fiyatlar, döviz, TCMB bilançosu, dış istatistikler, parasal/finansal, reel sektör, beklentiler…).

## 2. Yayın: herkese açık internet sitesi
- **Prototip:** Claude artifact'i; sayfa `mcp` capability ile TCMB EVDS bağlantısını canlı çağırır. Görüntüleyenin kendi bağlantısı gerektiğinden yalnızca tasarım ve formül doğrulaması içindir.
- **Nihai yayın:** GitHub deposu + GitHub Actions (günlük cron) + GitHub Pages veya Vercel. Actions EVDS API'den veriyi çeker, formülleri uygular ve JSON üretir; site bu JSON'u okur. Ziyaretçinin hesap veya anahtarı gerekmez.
- EVDS API anahtarı yalnızca repo secret olarak tutulur ve istek başlığında `key` olarak gönderilir; koda veya sayfaya asla yazılmaz.
- Gösterge tanımları ve formüller tek modülde tutulur; prototipten nihai siteye değişmeden taşınır.

## 3. Hesaplanan göstergeler (formülasyon)
Bazı göstergeler EVDS'te hazır yayımlanmaz; birden çok kalemin toplanıp çıkarılması, oranlanması veya dönüştürülmesiyle elde edilir.

### Formülü bulma sırası
1. **Kullanıcının kaynak dokümanları:** Masaüstündeki "Pertavsız" klasörü proje kaynak kütüphanesidir. Önce oraya bakılır. Örnek: *Bilanco_ve_AB_Kitap.pdf* (TCMB, 2016) TCMB bilançosu ve analitik bilanço kalemlerini ve bunlardan türetilen büyüklükleri tanımlar.
2. **TCMB'nin resmi metaveri ve metodoloji belgeleri** (EVDS seri açıklamaları, istatistik sayfaları, IMF kılavuzları).
3. **Güncel piyasa uygulaması:** Kaynak doküman eskiyse veya kavramı kapsamıyorsa web'den doğrulanır. Bu durumda kaynak açıkça yazılır.

Claude'un bulduğu veya önerdiği her formül, kaynak ve kalem eşleştirmesiyle birlikte kullanıcıya gösterilir. **Kullanıcı onaylamadan siteye konmaz.**

### Gösterge tanımı
Her türetilmiş gösterge şu alanlarla tanımlanır: `id`, `ad`, `sade açıklama`, `girdiler` (EVDS seri kodları), `formül`, `birim`, `frekans`, `kaynak` (doküman ve sayfa ya da URL).

### Kurallar
- Ham seriler değiştirilmez; hesaplama ayrı bir katmanda yapılır.
- **Frekans uyumu açık yazılır:** farklı frekanstaki seriler birleşecekse dönem sonu mu ortalama mı kullanıldığı tanımda belirtilir.
- **Birim dönüşümü formülün parçasıdır:** bin TL → milyar TL, TL → USD (aynı tarihin TCMB kuruyla) gibi.
- Eksik veri uydurulmaz. Ara doldurma yapılırsa grafikte işaretlenir. Yıllık değişim için karşılaştırma dönemi yoksa sonuç boş kalır.
- Muhasebe denkliği olan yerlerde (ör. analitik bilançoda aktif = pasif) denklik her güncellemede otomatik test edilir. Tutmuyorsa seri eşleştirmesi yanlıştır.
- Mümkünse hesaplanan değer, aynı kavramın resmi veya kamuoyunda yayımlanmış değeriyle karşılaştırılır.

### Gösterim
Kullanıcı tüm işlemlerin **dikey kesir** formatında gösterilmesini istiyor. Sohbette ve sitede (KaTeX) `\frac{}{}` kullanılır. Örnek:
$$\left(\frac{X_t}{X_{t-12}} - 1\right) \times 100$$

## Veri bulma (TCMB MCP)
Akış: `list_categories` → `list_datagroups(category_id, keywords)` → `list_series(datagroup_code, keywords)` → `get_series_data(series_code, start_date, end_date)`.
- Spesifik terimler (USD, EUR, kalem adları) seri düzeyinde aranır.
- Bulunan her seri kodu adı, frekansı, birimi ve yayım sıklığıyla birlikte bir seri kataloğuna kaydedilir; aynı arama tekrarlanmaz.
- Yeni bir veri grubu incelenirken önce serilerin listesi ve tanımları kullanıcıyla gözden geçirilir; hangilerinin gösterileceğine ve hangilerinin hesaplamaya gireceğine birlikte karar verilir.

## Kontrol
- Yayın öncesi sayfa açılır; grafiklerin dolu, tarihlerin güncel ve sayıların makul olduğu kontrol edilir.
- Her yeni formül ilk kez eklendiğinde birkaç tarih için elle hesaplanarak karşılaştırılır.

## Site yapısı ve mevcut sayfalar
Site sol tarafta bir menüyle bölümlere ayrılır. Her bölüm bir sayfadır.

### Canlı site (asıl çalışma yeri)
- Adres: https://muratkizil555.github.io/evds-site/ — GitHub deposu: MuratKizil555/evds-site (add_repo ile bağlan, push erişimi).
- Yapı: `assets/nav.js` (sol menü; yeni bölüm = SECTIONS listesine satır), `rezerv/index.html` (Rezerv sayfası), `scripts/fetch_evds.py` (EVDS'ten veri → `data/rezerv.json`), `.github/workflows/deploy.yml` (push'ta ve hafta içi 16:37/19:37 TR'de veri çek + Pages'e yayınla).
- EVDS anahtarı repo secret `EVDS_API_KEY`. EVDS bir istekte ~1000 gözlem döndürür: günlük seriler 2 yıllık, haftalık 15 yıllık parçalarla çekilir.
- Değişiklik akışı: depoda düzenle → commit → push → 2–3 dk içinde sitede. Yayını `gh api repos/MuratKizil555/evds-site/actions/runs` ile takip et.
- **Claude artifact sürümü (kullanıcı burada görmeyi tercih ediyor):** https://claude.ai/artifact/A7nL8d26HsA2VptJCKMDS5 (slug 49d4a565-13ab-48c7-a104-0f98a491fc3e). Sitedeki sayfanın aynısı; veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
- **Her değişiklikte iki yere yayınla:** `rezerv/index.html` düzenle → `python3 scripts/build_artifact.py` (artifact/rezerv.html üretir; veri yükleyici `scripts/artifact_loader.js`, /*LOADER-START*/…/*LOADER-END*/ bloğunun yerine geçer) → artifact'i publish_files ile güncelle (as: index.html) → commit + push (GitHub sitesi).

### Artifact'ler (sayfa başına bir tane; menü bağlantıları birbirine gider)
- Rezerv: https://claude.ai/artifact/A7nL8d26HsA2VptJCKMDS5 (slug 49d4a565-13ab-48c7-a104-0f98a491fc3e)
- Likidite: https://claude.ai/artifact/JMkyzuvXxi3eBdbDdC3nE6 (slug 8c915683-5b5f-4dee-ae3a-4a0a19e90ccb)
- Çek: https://claude.ai/artifact/LGLoTiPtShNDNXLzqTAq2y (slug 9c01fe71-58df-460e-b42f-76b80570c7fa)
- Altın: https://claude.ai/artifact/QZK3PkxNXgnW3XNqkqoKqS (slug bec51bae-a7ea-40dc-8755-88921ff0e611)
- Kur: https://claude.ai/artifact/1fnytfkzMBygSbW9XF5Teq (slug 056a9998-6a00-4908-b34c-29a9e42e70fa)
- Rezerv kaynakları: https://claude.ai/artifact/HtQNrqBE3Bre4y2wbVEa5h (slug 88bf8eae-2be7-4968-af65-eae9db0151bc)
- Swap: https://claude.ai/artifact/QAB9sc1EuL6LyJSzPJeb7g (slug bb8a23dd-bb4e-4d84-b1ff-3955788871a3) — şimdilik yer tutucu, veri yok; mcp yeteneği veri eklenince declare_capabilities ile tanımlanacak (PAGES'te yükleyici None).
- BIST Swap Piyasası (Swap'ın alt başlığı): https://claude.ai/artifact/MQ3tBnXDdCKRH8P4Zk45SZ (slug a52ea804-d249-4f2c-97d3-810fe3876f42).
- BIST Repo (Likidite'nin alt başlığı, sub:true; 01.12.2026): https://claude.ai/artifact/6dHfN53KirkpnbXdRacsz2 (slug 2d8ebcab-ac17-4063-bf6a-6c6a2c8d5b7b). Tüm artifact'lerin menüsünde güncel (01.12.2026 yeniden yayınlandı).
- Mevduat: https://claude.ai/artifact/CaTVdpZBiw7Ls2o459fDJG (slug 5dc065a1-7740-416b-af6b-067fd9652949) — 29.11.2026'da açıldı; menüde Kur'un altında.
- Faiz-Mevduat: https://claude.ai/artifact/Uz8Y1zmfFacb3VbBM57Na1 (slug e2a0c83d-16d5-41f3-99d3-9dea9a97209e) — 30.11.2026'da açıldı; menüde Mevduat'ın altında, ayrı başlık. **Düğmeler: Kredi faizleri / Mevduat faizleri.** Mevduat (kullanıcı isteği, tüm vadeler): TP.TRY.MT01 1 aya kadar, .MT02 3 aya kadar, .MT03 6 aya kadar, .MT04 1 yıla kadar, .MT05 1 yıl ve üzeri (toplam .MT06 kullanıcı isteğiyle kaldırıldı) — bie_mt100h. **İlk içerik (kullanıcı isteği): TL kredi akım faizleri çizgi grafiği** — ihtiyaç TP.KTF10, taşıt TP.KTF11, konut TP.KTF12, ticari TP.KTF17 (bie_kt100h, haftalık Cuma, ağırlıklı ort., %, 2002'den; renkler kırmızı/turuncu/koyu mavi/teal). Üstteki değer kutuları kullanıcı isteğiyle kaldırıldı (30.11.2026). Sağ kutu kullanıcı isteğiyle kaldırıldı (30.11.2026); grafik tam genişlikte, tooltip tarih + tüm serilerin değeri. X ekseni gg.aa. etiketleri (yıl değişiminde altında yıl). Bir haftaya tıklanınca grafiğin üstündeki yatay şeritte o haftanın tüm faizleri yan yana (değişim gösterilmez, kullanıcı isteği); ikinci tıklama kapatır. Y ekseni 0'dan başlar (kullanıcı isteği). Seri seçenekleri (tarih kontrollerinin altında) tıklanabilir: hepsi görünürken tıklanan tek başına kalır, diğerleri tıklandıkça eklenir/çıkar; "Tümünü göster" ya da son görünene tekrar tıklama hepsini geri getirir; Kredi/Mevduat değişince sıfırlanır. Tooltip ve üst şerit yalnızca görünen serileri gösterir. Tarih 1M…Tümü, varsayılan YTD. Veri data/faizmevduat.json; artifact scripts/artifact_loader_faizmevduat.js (2002–2015 ve 2016– iki parça). Aday seriler: bie_mt100h mevduat faizleri akım (haftalık Cuma, ortalama, %, 2002'den, 54 seri: TL/USD/EUR × vade 1 aya kadar .MT01, 3 aya kadar .MT02, 6 aya kadar .MT03, 1 yıla kadar .MT04, 1 yıl ve üzeri .MT05, toplam .MT06; ör. TP.TRY.MT02), bie_mt210ags stok (aylık), bie_mt210as / bie_mt210ak azami faizler. İçerik kullanıcının talimatıyla eklenecek.
- Banka-Kredi İstatistikleri: https://claude.ai/artifact/StCogxfoc6E1FEPQUNDf1u (slug d19aac81-54b7-4dcb-bb50-ae8150b02f5c) — 30.11.2026; menüde Faiz-Mevduat'ın altında.
- Döviz İşlemleri: https://claude.ai/artifact/KE2ywtEPHEM1aAQMTc3pp8 (slug 939662e0-71c3-4eea-836b-abba609f2589) — 30.11.2026 açıldı, 01.12.2026 içerik eklendi (kullanıcı: "usd try bak, kendi önerini uygula"); menüde Banka-Kredi İstatistikleri'nin altında. Özellikler aşağıda "Döviz İşlemleri bölümü".
- Uzlaşmalı Vadeli Döviz (Döviz İşlemleri'nin alt başlığı, sub:true; 01.12.2026): https://claude.ai/artifact/2W52R9eoDm6TSbG56YKtWc (slug 0c283029-1704-4edf-a041-9daac739cf41). Özellikler aşağıda.
- Ödemeler Dengesi: https://claude.ai/artifact/NVkFwwEvRC5WBKLtsjAQXs (slug ae13655b-b3d3-442a-bb63-0ec03ed3dec2) — 02.12.2026 açıldı; menüde en altta (ana başlık). Özellikler aşağıda "Ödemeler Dengesi bölümü".
- Ayrıntılı Sunum (Ödemeler Dengesi'nin alt başlığı, sub:true, Yurtdışı Borçlanma'nın üstünde; 03.12.2026): https://claude.ai/artifact/DijELU2x6RZKAnfunUQzeJ (slug 67012f00-c5ce-4612-b0c0-5b14aae92fdf). Özellikler aşağıda "Ayrıntılı Sunum bölümü". Menü 17 artifact'te güncel.
- Menkul Kıymet İstatistikleri (menkul/, ana başlık, menüde en altta; 04.12.2026): https://claude.ai/artifact/PJ9NBqiEt4Zki5MoS9Lc4L (slug b48dd993-4996-450b-9d78-0c8ac7839e45) — şimdilik yer tutucu ("Bu bölüm hazırlanıyor"), PAGES'te yükleyici None; içerik kullanıcının talimatıyla eklenecek (veri eklenince mcp yeteneği declare_capabilities ile tanımlanır). Aday veri: EVDS Kat. 45 → Menkul Kıymet İstatistikleri (yurt dışı yerleşikler menkul kıymet portföyü, DİBS, genel yönetim yurt dışı ihraçlar, özel sektör yurt içi/yurt dışı ihraçlar, ÇSY — bkz. Seri kataloğu). Menü 19 artifact'te güncel.
- Yurtdışı Borçlanma (Ödemeler Dengesi'nin alt başlığı, sub:true; 02.12.2026): https://claude.ai/artifact/3itC9hs2VqbSeF3QyNheQG (slug 160b51fa-9ffd-4461-9084-557ecba637c9) — Menü 16 artifact'te güncel. Özellikler aşağıda "Yurtdışı Borçlanma bölümü".
- **Ortak grafik davranışları — `assets/chartkit.js` (kullanıcı isteği 04.12.2026: "tüm panoda tekerlek yakınlaştırma, TradingView imleci"):** kesikli dikey (sayfanın #hx/.hx çizgisi) + yatay imleç, sol eksende imleç hizasındaki değer etiketi (eksen etiketlerinden doğrusal ölçek), fare tekerleği yakınlaştırma (imleç altındaki tarih sabit; en az 20 gün / aylıkta 5 ay), basılı tutup sürükleme kaydırma; aralık #from/#to kutularına yazılıp sayfanın onInput'u tetiklenir (min = from.min, max = bugün). Rezerv, Rezerv kaynakları, BIST Swap, Likidite, Çek, Altın, Kur, Mevduat, Faiz-Mevduat, Banka-Kredi sayfalarına `<script src="../assets/chartkit.js">` ile eklenir; build_artifact.py nav.js gibi satır içine gömer. Kendi imleci olan (#ch) Döviz ailesi ve aylık Ödemeler sayfaları hariç tutulur. **Yeni sayfada:** ya Döviz ailesi şablonunu kullan ya da #hov üst katmanı + #hx çizgisi + #from/#to ile chartkit'i ekle.
- `scripts/build_artifact.py` PAGES listesindeki her sayfa için artifact/<sayfa>.html üretir. Yeni sayfa: PAGES'e ekle, yeni artifact oluştur, mcp yeteneğini declare_capabilities ile tanımla.

### Rezerv kaynakları bölümü — sayfa özellikleri (menüde Rezerv'in altında; Rezerv sayfasına dokunulmaz — kullanıcı isteği)
- Başlık: "Net rezerv değişimi ve kaynakları" (kullanıcı onaylı; "döviz alım-satımı" denmez, TCMB bunu yayımlamaz). Başlık altındaki alt açıklama ve sağ panelin altındaki açıklama notu kullanıcı isteğiyle kaldırıldı (04.12.2026).
- Düğmeler: **Günlük / Haftalık** (varsayılan günlük; haftalık = haftanın son iş günü) ve **Swap dahil / Swap hariç** (varsayılan dahil). Üstte iki kutu: net rezerv, önceki güne/haftaya göre değişim.
- Grafik: net rezervin **önceki güne/haftaya göre değişimi** çubukları (artış yeşil --up, azalış kırmızı — kullanıcı isteği 04.12.2026; sıfır çizgisi; kullanıcı isteği 04.12.2026 — önceden stok gösteriliyordu), ilk gün/hafta referans, çubuğu çizilmez; swap hariçte yabancı MB swaplarının yeni ay sonu değeri o ayın son günündeki değişime yansır; x ekseni yalnızca veri olan günler. Değişim sağ panelde (Rezerv bölümündeki gibi). Tooltip: net rezerv + önceki güne/haftaya göre değişim. Tarih: 1W…Tümü, varsayılan YTD; veri 2015'ten.
- Sağ panel: seçili aralık ya da tıklanan çubuk için pasta + liste: Dış varlıklar (A02) + Dış yükümlülükler (−, A11) + Kamu ve diğer döviz mevduatı (−, A13) + Bankalar döviz mevduatı (−, A14) [+ swap hariçte: Alım yönlü swap stoku (−) + Satım yönlü swap stoku (+)] = Net rezerv değişimi. Kalemler aynı günün kuruyla $'a çevrilir. Denklik A10 = A11 + A13 + A14 (kontrol edildi, ±1 bin TL). İkinci tıklama aralığa döner.
- **Swap hariç (kullanıcı onayladı 04.12.2026):** net rezerv − (TP.SWAPTEKTAR.TOTALSTOKALIMYONLU − TP.SWAPTEKTAR.TOTALSTOKSATIMYONLU) − yabancı MB swapları. Yurt içi swaplar bie_swaptektarf (iş günü, milyon $, 04.01.2021'den).
  - Yabancı merkez bankalarıyla swaplar (Katar, Çin, G. Kore…) EVDS'te ayrı seri değil; **Uluslararası Rezervler ve Döviz Likiditesi tablosu** (bie_ulusdovlkd, aylık, milyon $, 2000-08'den, ~6 hafta gecikmeli) üzerinden: $$\text{YMB}_m = -\text{TP.DOVVARNC.K15}_m - \text{AlımYönlüSwapStoku}_{\text{ay sonu}}$$ (K15 = 2.2.1 TL karşılığı döviz forward/future kısa pozisyonları, swapların vadeli bacağı dahil; K19 fazla pozisyonlar hep 0, satım yönlü swaplar 2.2'de görünmüyor; K14 = K15 + K19 denkliği fetch_evds.py'de kontrol edilir). 2026: Mar 16.380 · Haz 16.567 · Eyl 16.500 · Eki 16.554 — basındaki 16,63 ile uyumlu.
  - Günlük/haftalık satırda o güne kadar yayımlanmış son ay sonu değeri taşınır; sayfada hangi ayın tablosu olduğu yazılır (üst kutu, tooltip, sağ panel). 2 Aralık 2026: 26,52 − 15,87 − 16,55 = −5,90 milyar $ (basın −5,97; fark YMB tutarı).
  - **Kullanıcı isteği: uluslararası rezervler tablosu önemli, daha sık bakılacak.** Rezerv konularında önce bu tabloya (bie_ulusdovlkd, 113 seri: 1 resmi rezervler, 2 önceden belirlenmiş net döviz çıkışları, 3 olası çıkışlar, 4 ek kalemler) bakılır; yeni ay yayımlanınca YMB değeri kontrol edilir.
- Veri: site data/kaynak.json (fetch_evds.py); artifact scripts/artifact_loader_kaynak.js (önce son 2 yıl, eski tarih seçilince 2 yıllık parçalarla 2015'e kadar).

### Swap bölümü (27.11.2026'da kullanıcı isteğiyle açıldı; menüde Rezerv kaynakları'nın altında)
- Menüde alt başlıklar: nav.js SECTIONS satırında `sub: true` → girintili, "· " önekli, küçük yazı. İlk alt başlık: **BIST Swap Piyasası** (sayfa swap-bist/).
- **BIST Swap Piyasası sayfası:** seri TP.SWAPTEKTAR.BISWAPSTOKUSDTUTAR (stok, milyon $ → milyar $ gösterim, iş günü, 04.01.2021'den; Ocak 2022'den beri 0). Üstte iki kutu: stok, önceki iş gününe göre değişim. Grafik: stok çubukları (koyu zeytin yeşili --olive, kullanıcı isteği: daha önce kullanılmamış renk), ilk çubuk referans günü, iş günü ekseni. Sağ kutu: seçili aralıkta stok değişimi (başlangıç, son, fark); bir güne tıklanınca o günün önceki iş gününe göre değişimi; ikinci tıklama aralığa döner. Tarih: 1W…5Y, Tümü; varsayılan **Tümü** (stok 2022'den beri sıfır olduğu için). Günlük işlem tutarı (BISWAPUSDTUTAR) henüz kullanılmıyor. Veri: data/swapbist.json; artifact scripts/artifact_loader_swapbist.js.
- Swap ana sayfası (swap/) şimdilik yalnızca başlık ("Bu bölüm hazırlanıyor"); alt başlıklar kullanıcı istedikçe eklenir. Kullanıcı isteği ilerleyişi: madde madde ("1-… 2-…") talimat veriyor.
- BIST swap doğrulaması (27.11.2026): sayfadaki günlük stok değişimi EVDS'in "Fark" formülüyle (formulas=2) birebir aynı (ör. 16.12.2021 −1.057,65 milyon $). Stok değişimi ≠ günlük işlem tutarı (fark = vadesi dolan swaplar).
- Aday veri grubu: bie_swaptektarf (TCMB Taraflı Swap İşlemleri, iş günü, milyon $, 04.01.2021'den, 22 seri): döviz karşılığı TL swap piyasası (akım/stok), BIST swap piyasası, TL karşılığı altın swap piyasası, döviz karşılığı TL swap geleneksel ihaleleri (alım/satım yönlü), miktar ihaleleri, altın karşılığı TL swap ihaleleri, döviz karşılığı altın swap (net alım), toplam stok alım/satım yönlü (TOTALSTOKALIMYONLU / TOTALSTOKSATIMYONLU), depo işlemine dönenler.

### Mevduat bölümü — sayfa özellikleri (29.11.2026)
- Kullanıcı isteği: tek çubuk grafikte aynı para grubundaki mevduat kırılımları farklı renklerle; YP için ayrı düğme.
- **Kullanıcı isteği (29.11.2026): BDDK haftalık bültenindeki gibi 3 bileşen** (BDDK: gerçek kişiler, ticari kuruluşlar, resmi ve diğer kuruluşlar; bankalararası ayrı, toplama girmez — haber rakamlarında 3 bileşen toplamı = toplam mevduat). Eşleştirme (Claude önerisi, onay bekliyor): TL gerçek = .3, ticari = .6, resmi ve diğer = .9 + .12 + .15 + .21 (yurt dışı yerleşikler); YP (EVDS tüzel kişiyi ayırmıyor) gerçek = .3, tüzel = .8, yurt dışı yerleşikler = .16. Bankalar (.18/.24 TL, .13/.21 YP) hariç. Not: BDDK yurt dışı şubeleri de kapsar, EVDS yalnızca yurt içi şubeler → tutarlar BDDK ile birebir aynı olmaz. Kullanıcı ayrıca BDDK sitesinin de kaynak olarak kullanılabileceğini söyledi (henüz kullanılmadı; daha uzun geçmiş için aday — BDDK haftalık bülten).
- **TL mevduat / YP mevduat** düğmeleri. Seriler haftalık (Cuma), yurt içi şubeler, Haziran 2024'ten:
  - TL (bie_hpbitablo3, bin TL → trilyon TL): toplam TP.HPBITABLO3.1 = gerçek kişiler .3 + ticari kuruluşlar .6 + resmi kuruluşlar .9 + kâr amacı olmayan kuruluşlar (HHKAOK) .12 + banka dışı finansal kuruluşlar .15 + yurt içi bankalar .18 + yurt dışı yerleşikler .21 + yurt dışı bankalar .24.
  - YP (bie_hpbitablo4, milyon $ → milyar $): toplam TP.HPBITABLO4.1 = gerçek kişiler .3 + tüzel kişiler .8 + yurt içi bankalar .13 + yurt dışı yerleşikler .16 + yurt dışı bankalar .21. (Gerçek/tüzel kişiler için ayrıca USD, euro, diğer, kıymetli maden kırılımı var; henüz kullanılmıyor.)
  - Denklik 20.11.2026 için birebir tuttu; fetch_evds.py her güncellemede kontrol eder (fark > 1 ise hata).
- Üstte iki kutu: toplam, önceki haftaya göre değişim. Grafik: yığılmış haftalık çubuk, 3 bileşen ayrı renk (koyu mavi, turuncu, teal), ilk çubuk referans haftası. Tooltip: toplam + her kalem (pay %). Sağ kutu: seçili aralıkta (ya da tıklanan haftada, önceki haftaya göre) her kalemin son değeri, payı, değişimi ve toplam; ikinci tıklama aralığa döner. Tarih: 1M · 3M · YTD · 1Y · Tümü, varsayılan YTD.
- Veri: data/mevduat.json; artifact scripts/artifact_loader_mevduat.js (15 seri, tek istekte).

### Döviz İşlemleri bölümü (doviz/, 01.12.2026)
- **Sağ üst kutu yalnızca grafikte bir güne tıklanınca görünür** (kullanıcı isteği, 01.12.2026; aynı güne ikinci tıklama kapatır; aralık özeti artık gösterilmez). Aynısı Uzlaşmalı Vadeli Döviz ve BIST Repo sayfalarında.
- Kaynak: bie_tldov Bankaların Türk Lirası Karşılığı Döviz İşlem Hacimleri (iş günü, milyon $ → milyar $ gösterim, 14.10.2002'den, ~1 hafta gecikmeli). TL karşılığı **tüm dövizler** (ağırlıkla USD/TRY; yalnızca USD/TRY serisi EVDS'te yok). Bankalar arası çift taraflı. Seriler: TP.TLDOV0{1..4}.{SPT,FWD,SWP} karşı taraflar (1 yurt içi interbank, 2 yurt içi müşteriler, 3 yurt dışı merkez ve şubeler, 4 yurt dışı banka, kuruluş ve müşteriler), TP.TLDOV05.* toplam; TP.TLDOV06.EFK efektif (kullanılmıyor). Denklik toplam = 1+2+3+4 (19-20.11.2026 birebir; fetch_evds.py her güncellemede kontrol eder, fark > 1 hata).
- Düğmeler **Spot / Vadeli / Swap**. Üstte değer kutusu yok (son gün hacmi ve önceki iş gününe göre değişim kullanıcı isteğiyle kaldırıldı, 01.12.2026). İmleç TradingView gibi: ince kesikli dikey (güne oturur) + yatay çizgi, sol eksende imlecin hizasındaki değer etiketi (kullanıcı isteği). **Fare tekerleği yakınlaştırır/uzaklaştırır** (kullanıcı isteği): imlecin altındaki gün sabit kalır, aralık daralır/genişler (en az 10 iş günü), tarih kutuları güncellenir, hazır düğme seçimi kalkar; grafik dışına taşmaz (kullanıcı isteği): çizim grafik alanına kırpılır, aralık verinin ilk/son gününü aşmaz (artifact'te eski veri henüz yüklenmediyse geriye genişleyip yükler, 2002/2021 sınırında durur), sayfa kaymaz. **Basılı tutup sürükleme yatayda kaydırır** (kullanıcı isteği, TradingView gibi): aralık uzunluğu sabit, veri sınırında durur, artifact'te geriye kayınca eski veriyi yükler; sürüklemeden tıklama günü seçer. Aynı davranışlar Uzlaşmalı Vadeli Döviz sayfasında. Grafik (01.12.2026 son hali, kullanıcı isteği: "grafiği günlüğe çevir ve 1 aylık ortalamayı çizgi grafik olarak ekle"; araya denenen çizgi+20 gün ve dönem toplamı çubukları beğenilmedi): **günlük toplam hacim çubukları** (koyu mavi, en fazla 18 px) + **1 aylık ortalama** turuncu çizgi = (t − 1 takvim ayı, t] aralığındaki iş günlerinin ortalama hacmi; geçmişte bir aylık veri yoksa boş. Tooltip yalnızca tarih, günlük hacim ve 1 aylık ortalama (kırılım grafikte gösterilmez, kullanıcı isteği). Sağ kutu (sadeleştirildi; kullanıcı isteğiyle sayfanın sağ üst köşesinde, başlığın yanında, 20px aşağıda — grafik tam genişlikte; tooltip küçük yazı 12px): başlık, tarih, büyük toplam (mr $), 4 karşı taraf satırı (renk kutucuğu, ad, tutar, pay %; koyu mavi/turuncu/gri/teal), altta günlük ortalama ve iş günü sayısı. Bir güne tıklanınca o günün kırılımı; ikinci tıklama aralığa döner. Grafik altında kısa tanım notu. Tarih 1W…10Y, Tümü; varsayılan YTD.
- Veri data/doviz.json (15 seri, anahtarlar s1..s4,st / f1..ft / w1..wt); artifact scripts/artifact_loader_doviz.js (önce son 2 yıl, eski tarih seçilince 2 yıllık parçalarla 2002'ye kadar).
- Diğer adaylar: bie_tluzvdov TL uzlaşmalı vadeli döviz satım pozisyonu (VİOP + TCMB, 2021'den, milyon $; hacim değil pozisyon), bie_pydovef (Haziran 2026'da durmuş), BIS üç yıllık anket, VİOP USD/TRY vadeli hacmi.

### Uzlaşmalı Vadeli Döviz bölümü (uzlasmali/, 01.12.2026)
- Kullanıcı isteği: "döviz işlemleri başlığı altına uzlaşmalı vadeli döviz işlemlerini ekle, sadece tcmb ve bist uzlaşmalı olanları". Seriler (bie_tluzvdov, iş günü, milyon $): TP.TLUZVADDOV.S1 BIST VİOP nezdinde (2021-01'den; 2025-03'ten beri hep 0), .S2 TCMB nezdinde (2023-04-14'ten) TL uzlaşmalı vadeli döviz **satım işlemleri — günlük yeni işlem (akım)**. .S3 "Toplam döviz satım pozisyonu" = açık pozisyon stoku (ör. 23–30.11.2026 S2'nin birikimi: 595 → 5.464,5), kullanıcı istemediği için kullanılmıyor (öneri olarak sunulabilir).
- Sayfa Döviz İşlemleri düzeninin aynısı: değer kutusu yok; sağ üstte kutu (seçili aralık ya da tıklanan gün: toplam mn $, VİOP ve TCMB tutar + pay %, günlük ortalama); grafik tam genişlik, günlük yığılmış çubuk (VİOP koyu mavi altta, TCMB turuncu üstte), kesikli imleç, fare tekerleğiyle yakınlaştırma, küçük tooltip (tarih + günlük satış toplamı). Hareketli ortalama yok. Tarih 1W…5Y, Tümü; varsayılan YTD. Birim milyon $ (1 ondalık).
- Veri data/uzlasmali.json (anahtarlar b, c); artifact scripts/artifact_loader_uzlasmali.js.

### BIST Repo bölümü (bist-repo/, 01.12.2026)
- Kullanıcı isteği: "evds'den ortalama faiz ve işlem hacmini ekle". bie_onrepofbap Borsa İstanbul Gecelik Repo: TP.AOFOBAP ağırlıklı ortalama faiz (%), TP.IHBAP işlem hacmi (TL → milyar TL gösterim), iş günü, 27.12.2018'den. Diğer aday: bie_rtrnr repo ve ters repo işlemleri (TP.RP01.MYR müşterilerle repo, .RP02 ters repo, .RP03 mali kuruluşlararası repo, .RP04 ters repo; 1999'dan), bie_pyrepo açık piyasa repo (aylık).
- Başlık altında yalnızca "Borsa İstanbul gecelik repo piyasası" (kullanıcı isteği). Düzen Döviz İşlemleri'yle aynı (değer kutusu yok, sağ üst kutu, kesikli imleç, tekerlek yakınlaştırma, sürükle-kaydır, küçük tooltip). Grafik: hacim çubukları (koyu mavi, sol eksen milyar TL) + faiz turuncu çizgi (sağ eksen %, 0'dan). Tooltip: tarih, faiz, hacim. Sağ kutu: aralıkta son gün faizi, aralığın hacim ağırlıklı ortalama faizi = Σ(faiz × hacim) ÷ Σ hacim (Claude önerisi, onay bekliyor), toplam hacim, günlük ortalama hacim; tıklanan günde faiz ve hacim. Tarih 1W…5Y, Tümü; varsayılan YTD.
- Veri data/bistrepo.json (v, r); artifact scripts/artifact_loader_bistrepo.js.

### Ödemeler Dengesi bölümü (odemeler-dengesi/, 02.12.2026)
- Kullanıcı isteği: "cari işlemler hesabına ait cari işlemler, enerji net, enerji ve altın hariç olanları ekle, butonla geçiş olsun". Kaynak bie_hariccariacik (Cari İşlemler Hesabı, Parasal Olmayan Altın ve Enerji Dış Ticareti; aylık, milyon $ → milyar $ gösterim, 1996-01'den, ~2 ay gecikmeli): TP.HARICCARIACIK.K1 cari işlemler hesabı (= TP.ODANA6.Q01), .K7 enerji (27. fasıl) net, .K10 altın ve enerji hariç cari; ayrıca .K4 altın net (denklik için çekilir, gösterilmez), .K2/.K3 altın ihracat/ithalat, .K5/.K6 enerji ihracat/ithalat, .K8 altın hariç, .K9 enerji hariç. Denklik K10 = K1 − K4 − K7 (Eylül 2026: 2.720 − 625 + 5.246,96 = 7.341,96 birebir; fetch_evds.py her güncellemede kontrol eder, fark > 1 hata).
- Düğmeler (kullanıcı isteği: EVDS başlığındaki 1-7-8-9-10) **Cari işlemler (K1) / Enerji net (K7) / Altın hariç (K8) / Enerji hariç (K9) / Altın ve enerji hariç (K10)** — görünüm (kullanıcı isteği "kutuların görünümünü iyileştir", 02.12.2026): tek parça sekmeli seçici (açık gri zemin, ince çerçeve; seçili sekme beyaz, kalın, hafif gölgeli; diğerleri gri yazı). Yalnızca bu sayfada; diğer sayfaların düğmeleri eski stilde. Düzen Döviz İşlemleri ailesi: değer kutusu yok, kesikli imleç, tekerlek yakınlaştırma, sürükle-kaydır, küçük tooltip (ay + seçili gösterge). Grafik: aylık çubuk, **fazla yeşil (--up), açık kırmızı** (kullanıcı isteği 02.12.2026), sıfır çizgisi, eksen negatif değerleri kapsar. Okunurluk (kullanıcı isteği, ör. enerji net): eksenin üstünde "milyar $" birimi, daha sık ızgara (~8 çizgi; adım < 1 ise 1 ondalık), çubuk aralığı ≥ 26 px olduğunda her çubuğun ucunda değer (1 ondalık), aralık 2 yıla kadar her ay etiketi ("Tem 26"), kısa aralıkta çubuklar genişler (en çok 56 px, grafik en az 6 ay genişliğinde). Sağ üst kutu yalnızca bir aya tıklanınca: o ayın beş göstergesi (seçili olan kalın, + yeşil, − kırmızı). Tarih 3M · YTD · 1Y · 3Y · 5Y · 10Y · Tümü (3M ve YTD kullanıcı isteğiyle eklendi; 3M = son 3 ay, İngilizce kısaltma kullanıcı isteği); varsayılan 3Y. Başlangıç/bitiş seçicileri **aylık** (input type=month, kullanıcı isteği); grafik altındaki aralık satırı "Mart 2025 – Eylül 2026" biçiminde. Grafik altındaki açıklama notu kullanıcı isteğiyle kaldırıldı (02.12.2026). **Dönem toplamı kutusu** (kullanıcı isteği "tarih aralığı seçildiğinde o dönemki toplam da gözüksün"): tarih düğmelerinin sağında küçük kutu — seçili göstergenin seçili aylardaki toplamı (Σ aylık değer, milyar $, + yeşil / − kırmızı), altında "Ocak 2026 – Eylül 2026 · 9 ay"; aralık, gösterge, tekerlek ya da sürüklemeyle değişince güncellenir.
- Diğer aday: bie_odana6 analitik sunum (38 seri, 1975'ten), bie_odeayrsunum6 ayrıntılı sunum (1984'ten).
- Veri data/odemeler.json (c, e, g, n, h, a); artifact scripts/artifact_loader_odemeler.js (3 seri, tek istekte 1996'dan).

### Ayrıntılı Sunum bölümü (odemeler-ayrintili/, 03.12.2026)
- Kullanıcı isteği: "ödemeler dengesi altına ayrıntılı sunum sekmesi aç ve 4 başlıktan uygun grafik veya tablo oluştur". Kaynak bie_odeayrsunum6 (Ödemeler Dengesi – Ayrıntılı Sunum, aylık, milyon $ → milyar $ gösterim, 1984-12'den, 209 seri). Kullanılan kodlar TP.ODEAYRSUNUM6.: Q1 cari işlemler hesabı = Q4 dış ticaret dengesi + Q20 hizmetler + Q68 birincil gelir + Q92 ikincil gelir; Q99 sermaye hesabı; Q101 finans hesabı = Q102 doğrudan yatırımlar + Q114 portföy + Q214 finansal türevler (2014'ten) + Q136 diğer yatırımlar + Q204 rezerv varlıklar; Q210 net hata ve noksan. Denklik Q101 = Q1 + Q99 + Q210 (BPM6; Eylül 2026: 2.720 + 10 + 964 = 3.694 birebir). fetch_evds.py üç denkliği her güncellemede kontrol eder (fark > 2 hata). Finans hesabında + net varlık edinimi, − net yükümlülük oluşumu (sayfada lejantta yazılı).
- Sekmeler **1. Cari İşlemler Hesabı / 2. Sermaye Hesabı / 3. Finans Hesabı / 4. Net Hata ve Noksan** (sekmeli seçici). Cari ve Finans: bileşenlerin yığılmış (artı yukarı, eksi aşağı) aylık çubukları (renkler: koyu mavi, teal, turuncu, gri, mor --c5) + başlık toplamı siyah çizgi ve noktalar; grafiğin altında "Seçili dönem toplamları" tablosu (bileşenler + toplam, + yeşil / − kırmızı). Sermaye ve Net hata ve noksan: tek seri, pozitif yeşil / negatif kırmızı çubuk, değer etiketleri. Tooltip: ay, toplam, bileşenler. Sağ üst kutu yalnızca aya tıklanınca: bileşenler ve toplam. Dönem toplamı kutusu, aylık tarih seçici, 3M · YTD · 1Y · 3Y · 5Y · 10Y · Tümü (varsayılan 3Y), kesikli imleç, tekerlek, sürükle — Ödemeler Dengesi'yle aynı.
- Veri data/odemelerayr.json (anahtarlar Q kodları); artifact scripts/artifact_loader_odemelerayr.js (13 seri, tek istekte 1984-12'den).

### Yurtdışı Borçlanma bölümü (yurtdisi-borclanma/, 02.12.2026)
- Kullanıcı isteği: "yurtdışında ihraç edilen borçlanma senetlerini çubuk tek grafikte ana para ve faiz ödemeleri anlaşılacak şekilde çiz". Kaynak: Dış borç geri ödemeleri (ödemeler dengesi), **tahvil** kalemleri, aylık, milyon $ → milyar $ gösterim, 1998-12'den (diğer sektör ana para 2013-12'den, faiz 2011-05'ten). Ana para bie_todeapara: TP.TODEAPARA.A122 genel hükümet, .A132 bankalar, .A142 diğer sektör. Faiz bie_todedfaiz: TP.TODEDFAIZ.A1122 genel hükümet, .A1132 bankalar, .A1142 diğer sektör. EVDS'te boş ay = o ay ödeme yok → 0 sayılır. (Gelecek ödeme takvimi/projeksiyon değil, gerçekleşen ödemeler.)
- Sekmeli seçici **Toplam / Genel hükümet / Bankalar / Diğer sektörler** (Ödemeler Dengesi'ndeki stil). Grafik: aylık yığılmış çubuk — ana para koyu çivit (--ap #3a3f9c) altta, faiz kehribar (--fz #e9a91b) üstte (renk kullanıcı isteğiyle iki kez değiştirildi: mavi/turuncu → deniz yeşili/mercan → çivit/kehribar, 02.12.2026); çubuk aralığı yeterliyse üstünde toplam (1 ondalık). Tooltip: ay, ana para, faiz, toplam. Sağ üst kutu yalnızca aya tıklanınca: **yalnızca ana para ve faiz** (toplam ve sektör kırılımı kullanıcı isteğiyle kaldırıldı, 02.12.2026). Dönem toplamı kutusu: toplam, altında ana para · faiz · ay sayısı. Diğer davranışlar Ödemeler Dengesi'yle aynı (aylık tarih seçici, 3M · YTD · 1Y · 3Y · 5Y · 10Y · Tümü, varsayılan 3Y, kesikli imleç, tekerlek, sürükle).
- Diğer adaylar: bie_ebondvade / bie_ydosbavade (Eurobond vade ve para dağılımı, haftalık — ileriye dönük vade profili), bie_dbafod (Hazine/TCMB dış borç anapara+faiz ödemeleri, haftalık), bie_oderoll (dış borç çevirme oranları).
- Veri data/yurtdisiborc.json (ag, ab, ad, fg, fb, fd); artifact scripts/artifact_loader_yurtdisiborc.js (6 seri, tek istekte 1998-12'den).

### Banka-Kredi İstatistikleri bölümü (kart/, 30.11.2026)
- Kaynak: EVDS Banka Kartı ve Kredi Kartı İstatistikleri — işlem adedi bie_kkislade (TP.KKISLADE.KA*), harcama tutarı bie_kkhartut (TP.KKHARTUT.KT*, bin TL). Haftalık (Cuma), her değer haftalık akım (aggregation kümülatif), Mart 2014'ten. 1 = toplam; sektörler 2–25 ve 49 (Diğer): araba kiralama, araç kiralama-satış/servis/yedek parça, benzin, çeşitli gıda, doğrudan pazarlama, eğitim/kırtasiye, elektrik-elektronik, giyim, havayolları, hizmet, konaklama, kulüp/dernek, kumarhane/içkili yerler, kuyumcular, market ve AVM, mobilya, müteahhit işleri (18), sağlık/kozmetik, seyahat/taşımacılık, sigorta, telekom, yapı malzemeleri, yemek, kamu/vergi (25, 2015'ten), diğer. 50 internet, 51 mektup/telefon = "bilgi için" (toplama girmez; 50 panelde bilgi satırı).
- **Kullanıcı onayladı (30.11.2026, "önerdiklerini uygula"):** Düğmeler **İşlem adedi / Harcama tutarı / Ortalama işlem tutarı** ve **Haftalık / Yıllık değişim %**.
  - Ortalama işlem tutarı (TL) = $$\frac{\text{Harcama tutarı (bin TL)} \times 1000}{\text{İşlem adedi}}$$
  - Yıllık değişim % = $$\left(\frac{X_t}{X_{t-52\,hafta}} - 1\right) \times 100$$ (364 gün önceki Cuma).
  - Haftalık görünümde çubuklar + 4 haftalık hareketli ortalama çizgisi (turuncu).
- Üstte iki kutu: son hafta değeri, geçen yılın aynı haftasına göre %. Grafik: haftalık görünümde çubuk (koyu mavi) + 4 haftalık ortalama; yıllık değişimde koyu pembe-bordo (#c2185b) çizgi (renk kullanıcı isteğiyle mordan değiştirildi) + sıfıra kadar hafif dolgu (kullanıcı isteği: çubuk karıştırıyordu), x ekseni gg.aa. (yıl değişiminde altında yıl). Sağ kutu (adet/tutar): halka grafik — sektörler büyükten küçüğe, birikimli pay %75'e ulaşana kadar ayrı gösterilir, kalanlar "Diğer sektörler (N)" başlığında toplanır (kullanıcı isteği, 30.11.2026; önceki %10 kuralının yerine); halkaya tıklayınca yalnızca halkada ayrı yazmayan kalemler ("Diğer sektörler" içeriği: değer, pay, yıllık) açılır/kapanır (kullanıcı isteği). İnternet alışverişi halkanın altında tek satır bilgi. Ortalama işlem tutarında halka yok, tüm sektörlerin sıralı listesi. Kapsam: seçili aralık ya da tıklanan hafta (yatay çubuk, değer, pay %, yıllık % — aynı haftaların bir yıl önceki toplamına göre), toplam ve internet bilgi satırı; ikinci tıklama aralığa döner. Tarih 1M · 3M · YTD · 1Y · 3Y · 5Y · Tümü, varsayılan YTD.
- Birimler: adet milyon işlem, tutar milyar TL (nominal), ortalama TL/işlem. Veri data/kart.json (54 seri; fetch_evds.py toplam ile sektörler toplamını karşılaştırıp yazdırır); artifact scripts/artifact_loader_kart.js.

### Likidite bölümü — sayfa özellikleri
- Seriler (bie_apifon, iş günü, milyon TL / %): TP.APIFON1.TOP (fonlama), TP.APIFON2.TOP (sterilizasyon), TP.APIFON3 (net fonlama = A−B, TCMB yayımlar), TP.APIFON4 (AOFM). 2011'den beri.
- Üstte net fonlama ve AOFM kutuları; tarih kontrolleri Rezerv'le aynı (1W…Tümü, varsayılan YTD).
- Grafik 1: yalnızca net fonlama çubukları (pozitif koyu mavi, negatif kırmızı), sıfır çizgisi. Grafik 2: AOFM düz çizgi grafiği.
- Grafikler tam genişlikte; x ekseni yalnızca veri olan iş günlerinden oluşur (tatil/hafta sonu boşluğu yok), çubuk en fazla 18 px. Tooltip: tarih, net fonlama, AOFM. Özet paneli ve gün seçimi kullanıcı isteğiyle kaldırıldı. Grafiklerin altında kaynak olarak yalnızca "Kaynak: EVDS" yazar.

### Çek bölümü — sayfa özellikleri
- Seriler (bie_btocek, aylık, 2008'den): TP.BTO1 toplam ibraz edilen çek adedi, TP.BTO2 toplam ibraz edilen çek tutarı (bin TL), TP.BTO3 karşılıksız çek adedi, TP.BTO4 karşılıksız çek tutarı (bin TL). Tutarlar milyar TL gösterilir (÷10⁶), nominal.
- **Adet / Tutar** düğmeleri tüm sayfayı değiştirir. Üstte üç kutu: karşılıksız, toplam ibraz, karşılıksız oranı (son ay).
- Tek grafik: karşılıksız çek (adet ya da tutar) açık altın/kum rengi çubuklar (--bar), sol eksen sıfırdan + karşılıksız oranı (karşılıksız ÷ toplam ibraz × 100) koyu petrol yeşili düz çizgi (--rate), sağ eksen. Formül sayfada gösterilmez (kullanıcı isteği).
- Tarih: ay seçici + YTD · 1Y · 3Y · 5Y · 10Y · Tümü; varsayılan 3Y. Grafik altında "Kaynak: EVDS".

### Altın bölümü — sayfa özellikleri
- Seri: TP.GOLDIMPRT.V1 (BİST altın ithalatı, kg, aylık, Temmuz 1995'ten). Fiyat: TP.ALTINPIYASA.KAP03 (BİST USD/ons, Temmuz 2018'den), kur: TP.DK.USD.A.YTL; ikisi de aylık ortalama (site: günlük verinin aylık ortalaması; artifact: EVDS frequency 5 + avg).
- Formül (Claude önerisi, kullanıcı onayı bekliyor): USD karşılığı = kg × 32,1507466 × ons fiyatı; TL karşılığı = USD karşılığı × USD/TL. 2018-07 öncesi karşılıklar boş.
- Üstte üç kutu: son ay ithalat (kg), USD karşılığı (milyon $), TL karşılığı (milyar TL). Grafik: aylık kg çubukları (altın rengi). Altında tablo: ay, kg, ons, ons fiyatı, USD karşılığı, USD/TL, TL karşılığı. Tablo tek satır: varsayılan seçili tarih aralığının toplamı (kg, USD ve TL toplamı; ons miktarı sütunu yok; ons fiyatı = ΣUSD÷Σons, kur = ΣTL÷ΣUSD, ithalat ağırlıklı). Her ay kendi ayının aylık ortalama fiyatı ve kuruyla hesaplanıp toplanır. Grafikte bir aya tıklanınca tablo o ayı gösterir (çubuk çerçevelenir, diğerleri soluklaşmaz); aynı aya ikinci tıklama aralık toplamına döner.

### Kur bölümü — sayfa özellikleri
- Seri: TP.DK.USD.A.YTL (USD/TRY, TCMB döviz alış, günlük; sitede 1987'den). Üstte iki kutu: son kur; önceki iş gününe göre fark (büyük: bps = kur farkı × 10.000, ör. 50,5866 − 50,5531 = 335 bps; altında % ve yıllıklandırılmış %; pozitif yeşil, negatif kırmızı).
- Üstte **Kur / Yıllıklandırılmış değişim** düğmeleri tek grafiği değiştirir. Kur: USD/TRY çizgi (iş günü ekseni). Yıllıklandırılmış: her gün için kayan pencere değişiminin yıllıklandırılmış hali, çizgi, sıfır çizgisi; pencere düğmeleri 1 hafta · 1 ay · 3 ay (varsayılan 3 ay) ve Basit / Bileşik yöntem düğmeleri (varsayılan basit; Claude önerisi 3 ay + bileşik).
- Formül (Claude önerisi, onay bekliyor): günlük değişim % = (K_t ÷ K_önceki − 1) × 100; bps = (K_t − K_önceki) × 10.000 (kullanıcı tanımı); yıllıklandırılmış % = pencere değişimi % (K_t ÷ pencere başındaki ya da öncesindeki son iş günü kuru − 1) × 365 ÷ aradaki takvim günü (basit) ya da (1 + r)^(365 ÷ gün) − 1 (bileşik). Kullanıcı isteği: günlük yerine haftalık (günlük grafik kötüydü); bileşik sürüm de yanlış bulundu.
- Tarih kontrollerinin sağında küçük kutu: seçili aralığın ilk ve son iş günü arasındaki fark (bps = kur farkı × 10.000, altında %; ilk gün = başlangıç tarihindeki ya da öncesindeki son iş günü). Her iki görünümde de görünür.
- Eksen %1–%99 dilimiyle sınırlanır; dışarıda kalan değerler eksen sınırında kesilir, tooltip'te tam değer.
- Tarih: EVDS tarihleri kullanılır (TCMB kuru bir gün önce 15:30'da ilan edilir; EVDS'te uygulanacağı günün tarihini taşır). Kullanıcı ilan gününü kastedebilir.
- Tarih kontrolleri: 1W…Tümü, varsayılan YTD. "Kaynak: EVDS".

### Rezerv bölümü — sayfa özellikleri
- **Brüt / Net** düğmeleriyle iki görünüm. Üstte yalnızca son değer ve tarih; değişim pencereleri (1W/1M/YTD/1Y kutuları) ve alt bölümler kullanıcı isteğiyle kaldırıldı.
- Tarih: başlangıç/bitiş seçimi + kısayollar 1W · 1M · YTD · 1Y · 3Y · 5Y · 10Y · Tümü. Varsayılan YTD. Grafiğin ilk çubuğu her zaman referans (başlangıç) haftasıdır; panel ile grafik aynı tarihleri kullanır.
- **Brüt görünüm:** haftalık yığılmış çubuk (altın altta, döviz koyu mavi üstte), çubuk toplamlarından geçen pürüzsüz kırmızı toplam çizgisi. Kısa aralıkta çubuklar en fazla 16 px, eksen en az ~4 ay (sağ boş kalabilir). İmleç normal ok. Tooltip: tarih, toplam, altın (%pay), döviz (%pay).
- **Sağ panel (brüt):** seçili aralık ya da tıklanan hafta için üç dilimli pasta + dikey çizginin yanında alt alta toplanan liste: Altın fiyat etkisi + Altın miktar değişimi + Döviz değişimi = Brüt rezerv değişimi (milyar $, oran yok). Aynı haftaya ikinci tıklama seçimi kaldırır ve aralığa döner.
- **Net görünüm:** haftalık net rezerv çubukları (pozitif koyu mavi, negatif kırmızı), sıfır çizgisi her zaman görünür. Tooltip yalnızca net rezerv. Panel: Dış varlıklardaki değişim + Döviz yükümlülüklerindeki değişim (−) = Net rezerv değişimi.

### Onaylanmış formüller
- Haftalık altın miktarı: $$Q_t = \frac{\text{Altın rezervi}_t}{\text{Altın fiyatı}_t}$$ (TP.AB.C1 ÷ TP.ALTINPIYASA.KAP03, Cuma veya önceki son kapanış; fiyat Temmuz 2018'de başlar).
- Fiyat etkisi = Σ Q_{k−1}(P_k − P_{k−1}); miktar değişimi = Σ (Q_k − Q_{k−1})P_k — haftalık hesaplanıp toplanır (zincirleme). "Miktar değişimi" net satış/alım, altın swapları, altın zorunlu karşılıkları vb. kapsar; "rezerv satışı" denmez.
- Net rezerv (PDF s.48): $$\frac{\text{TP.AB.A02} - \text{TP.AB.A10}}{\text{TP.DK.USD.A.YTL} \times 1000}$$ milyon $; seriler haftalık (frequency 3, aggregation last → Cuma).

### Seri kataloğu — bulunan ama henüz kullanılmayan veri grupları
- **Özel sektör borçlanma senetleri** (EVDS Tüm Seriler: Parasal ve Finansal İstatistikler → Menkul Kıymet İstatistikleri (TCMB) → Genel Yönetim Dışı Sektörlerin Yurt İçi / Yurt Dışı Borçlanma Senedi İhraçları). Haftalık (Cuma, aggregation last), Eylül 2020'den.
  - Yurt içi (milyon TL): bie_yiosbayazdeg (yazılı değer/stok), bie_yiosbapiydeg (piyasa değeri), bie_yiosbavade (vade dağılımı).
  - Yurt dışı / Eurobond (milyon $): bie_ydosbayazdeg, bie_ydosbapiydeg, bie_ydosbavade (vade ve para dağılımı).
  - ÇSY (yeşil/sürdürülebilir, Eylül 2023'ten): bie_yiesgyazdeg (yurt içi, milyon TL), bie_ydesgyazdeg (yurt dışı, milyon $).
  - Yazılı değer gruplarında 80'er seri; kırılım ihraççı (finansal olmayan / finansal kuruluşlar) × elinde tutan sektör. Toplamlar: TP.YIOSBAYAZDEG.S11T, TP.YDOSBAYAZDEG.S11T. Seri listesinin tamamı kullanıcıyla henüz gözden geçirilmedi.
  - Öneri (onay bekliyor): "Özel sektör borçlanma" bölümü — toplam stok kutuları (TL, $), ihraççıya göre yığılmış çubuk, vade dağılımı.

- **Mevduat** (29.11.2026 tarandı, kullanıcıyla henüz seçilmedi): haftalık — bie_hpbitablo3 TL mevduat (bin TL, 2024-06'dan), bie_hpbitablo4 YP mevduat (milyon $, 2024-06'dan), bie_hpbitablo5 YP mevduatta haftalık değişim ve parite etkisi (milyon $, 2014'ten), bie_tldthvade ZK'ya tabi TL mevduat ve DTH vade dağılımı (2005'ten), bie_mt100h mevduat faizleri (akım, 2002'den); aylık — bie_kkm kur korumalı mevduat (2021-12'den), bie_kmmbtmv türlerine göre, bie_kmmbkmv sektörlere göre, bie_kmmbgmv vade gruplarına göre (1986'dan), bie_mt210ags mevduat faizleri (stok).

### Açık konular
- **Rezerv kaynakları bölümü yarım kaldı:** kullanıcı 27.11.2026'da "doğru yapmadın, tekrar döneceğiz" dedi; neyin yanlış olduğu henüz konuşulmadı. Döndüğümüzde önce kullanıcının beklentisi sorulacak, sonra değişiklik yapılacak. O zamana kadar sayfaya dokunulmaz.
- Basındaki net rezerv rakamları bizimkinden ~4,8 milyar $ yüksek (yöntem yayımlanmamış). Hakan Kara ve "507" hesaplarının yöntemi araştırılacak; kullanıcı onaylamadan formül değiştirilmez.
- Bu aşamada sayfada veri yorumu yapılmaz, yalnızca görselleştirilir.
- Kur – yıllıklandırma: kullanıcı haftalık değişimin yıllıklandırılmasını istedi (uygulandı); daha da pürüzsüz istenirse aylık pencere ya da hareketli ortalama seçenekleri var.
- Altın ve Kur formülleri (Claude önerisi) henüz açıkça onaylanmadı.
