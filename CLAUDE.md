# EVDS Pano — proje rehberi

Bu dosya her mesajda okunur, bu yüzden KISA kalır (hedef: 20 KB altı). Ayrıntı `notlar/` klasöründedir ve yalnızca gerektiğinde açılır.

## Başlangıç
Depoya bağlan (add_repo MuratKizil555/evds-site, push) → `git pull` → bu dosyayı oku → yalnızca çalışılacak sayfanın not dosyasını aç (aşağıdaki dizin). Bütün notları baştan okuma. Kullanıcı finans kökenli, Türkçe yazar, kısa talimat verir; sayfaları Claude panosunda (artifact) görür. Yanıt her zaman Türkçe ve sade.

## Hız kuralları (25.12.2026, kullanıcı: "sorulara yavaş cevap veriyorsun")
- Bir sayfaya dokunmadan önce o sayfanın notu okunur ("geri eklenmez" kararları orada). Adı `-arsiv` ile biten dosyalar eski hâllerdir (dosyanın başında neyin geçerli olduğu yazar); yalnızca geçmiş bir karar aranırken `grep` ile bakılır.
- Küçük görünüm isteğinde tek hızlı kontrol yeter. Kapsamlı sınama yalnızca rakam, formül ya da veri değiştiğinde yapılır.
- Not yazarken yeni durum ilgili sayfanın dosyasına yazılır, geçersiz kalan eski anlatım aynı anda silinir ya da `-arsiv` dosyasına taşınır. Bu dosyaya sayfa ayrıntısı ve "kaldığımız yer" kaydı eklenmez.
- Büyük tablo ve dosyalar sohbete dökülmez; dosyada işlenir, yalnızca sonuç okunur.
- Sohbet uzadığında ya da konu değiştiğinde "kaydet" sonrası yeni sohbete geçmek önerilir.

## Değişiklik akışı
`git pull --rebase --autostash` → sayfayı düzenle → `python3 scripts/build_artifact.py` → `get_artifact` ile canlı sürümü al; bilinen son sürüm değilse canlı index.html'i indir, depodakiyle karşılaştır, farkı önce kaynağa işle → `publish_files` (as: index.html, base_version) → değişen yeri tek kez kontrol et → sayfanın notunu güncelle → commit, `git pull --rebase`, push → ilgisiz artifact/ çıktılarını geri al.
- Rezerv artifact'ine `artifact/rezerv-birlesik.html` gider. publish_files dakikada ~20 çağrıyla sınırlı, /tmp altındaki dosyayı kabul etmez.
- Bulut kabuğu github.io, hmb.gov.tr, tcmb.gov.tr'ye ulaşamaz. Yayın durumu: `gh api repos/MuratKizil555/evds-site/actions/runs`.
- Yeni sayfa: klasör + index.html, `assets/nav.js` SECTIONS satırı, `scripts/build_artifact.py` PAGES satırı, yeni artifact (veri çekecekse declare_capabilities ile TCMB MCP), sonra menü için bütün artifact'ler depodan pull + build ile yenilenir. Bu dosyadaki dizine satır, `notlar/` altına dosya eklenir.
- Veri ve yayın: veri.yml "Veriyi güncelle" (hafta içi 16:37 ve 19:37 TR, fetch_*.py değişince; ~40 dk) → deploy.yml "Siteyi yayınla" (her push'ta, ~1 dk). seed.yml her gün 07:23 TR. Ayrıntı: notlar/altyapi.md.
- **İki yerden çalışılıyor:** git erişimi olmayan başka bir sohbet Mac'teki `Pertavsız/evds-dashboard/` kopyasını ve artifact'leri doğrudan değiştirebilir. Üstüne yazma; önce farkı depoya al.

## "Kaydet" / "her şeyi kaydet"
1. GitHub push.
2. Mac yedeği: önce Mac klasörünü son evds-site-*.tgz ile karşılaştır, başka sohbetin değiştirdiği dosya varsa depoya al; sonra paketi (sayfalar, artifact/, assets/, scripts/, seed/, notlar/, .github/, PROJE_NOTLARI.md = CLAUDE.md, SKILL.md; + `git fetch --unshallow` sonrası tam git bundle) `yedek/` klasörüne koy ve klasöre aç. Yer: `/Users/quantummk/Claude Projeler/Pertavsız/evds-dashboard/` (notlar/pertavsiz-klasoru.md).
3. Bellek dosyası; tohum verisi yeniyse Enerji ve Hanehalkı artifact'i.

**Kullanıcının kalıcı kuralları:**
- Rakam uydurulmaz, sayfaya konan her rakam resmî kaynaktan teyit edilir (EVDS, TCMB, BDDK, HMB, TÜİK…; haber sitesi değil). Yayımlanmış bir rakama ulaşmak için sabit ya da katsayı eklenmez.
- Formül ve tahmin önce veriyle sınanır, sonra önerilir; kullanıcı onaylamadan sayfaya girmez.
- Az grafik, tek sade tablo, ayrıntı tıklayınca açılır. Büyük tasarım değişikliğinde önce taslak. Küçük istekte yalnızca istenen değişir. Kaldırttığı şey geri eklenmez ("geri eklenmez" notlarına bak).
- Başlıkta soru cümlesi, etikette zamir (bu, buna, bunun, o) yok; sayfada yorum yok; altta yalnızca "Kaynak: …". Bilgi kutusu çubukların üstüne binmez. İşlemler dikey kesirle.
- Hep aynı yığılmış çubuk kalıbı kullanılmaz. Altın swapı iki yönlüdür. Carry trade stokunun tanımı kullanıcınındır (notlar/swap-doviz-carry.md › KESİN TANIM).
- TEFAS'a otomatik sorgu yok (izin bekleniyor). Depo ve site görünürlüğüne, kullanıcı GitHub Pro'ya geçtiğini söyleyene kadar dokunulmaz. Kredi sayfasının tasarımına dönülünce önce beklentisi sorulur. Anahtarlar yalnızca repo secret; sohbette istenmez.
- "Yayımladım" denmez, "güncelledim" denir.
- Formüller dikey kesirle: $$\left(\frac{X_t}{X_{t-12}} - 1\right) \times 100$$ Ham seriler değiştirilmez, eksik veri uydurulmaz, hesap ayrı katmanda yapılır (notlar/proje-tanimi.md).
- Pano proaktif olmalı: seyrek ya da gecikmeli gösterge için daha güncel tahmin yolu önerilir, onaysız konmaz.
- Dönem kuralları (hafta = Cumartesi–Cuma, açılış = başlangıçtan önceki son gözlem, orta kutular son veri) notlar/ortak-kurallar.md dosyasındadır.
- Isı haritası kırmızı–yeşil tonlarında olur.
- Araç sınırları: VAP sayfasında kimlik/çerez okuyan kod çalıştırılmaz; web.archive.org engelli, dolanılmaz; zamanlanmış görev yalnızca kullanıcının açık onayıyla kurulur ya da değiştirilir.

**Zamanlanmış görevler (sohbetten bağımsız çalışır):** Carry trade sayfası hafta içi 10:17 · Günlük altın fiyatı ve döviz tahmini hafta içi 13:42 · Kredi sayfası Cuma 10:47. Kullanıcı istemeden değiştirilmez.

**Yanıt bekleyen sorular ve öneriler (onaysız uygulanmaz):**
- Altın (swap-altin): altın stoku çubuğunu TCMB / Hazine yerine swapta olan / olmayan diye bölmek · dar ekrandaki "Menü" düğmesini bütün sayfalara yaymak.
- Altın (ithalat): Darphane düğmesi. Döviz alım-satım tahmini ve Likidite içeriği: "Net rezerv" yerine "Net döviz pozisyonu" adı.
- SFİ › Gün başı likidite: "TCMB'nin gün içi net işlemi" ve "Ertesi iş günü başı serbest mevduat" satırları kalsın mı. Ödeme endeksi: "Reel endeks" kutusu kalsın mı.
- TCMB › Kredi: haftalık kırılım. Hanehalkı › Borçluluk: kredi kartı görünümü, borç ÷ gelir. Kart: vergi hariç, artan/azalan sektör, internet payı, ortalama tutarda haftalık kalem.
- Carry: ABS ve IYR doğru fonlar mı; üç fonun günlük izlenmesi (portföy şirketlerinin siteleri, kullanım koşulu bakılmadı); aylık dört satırlı döküm; g14/g16'nın TCMB TL swapına girip girmeyeceği BDDK tablo 14 ile sınanmadı.
- Fon: fiyat arşivi. Giriş: 13:42 görevine eklemek. TÜİK: hangi veriden başlanacağı.
- Proje geneli: haftalık döviz haritası, Enflasyon bölümü, reel faiz, faiz koridoru, kısa vadeli dış borcu karşılama, menü gruplama, Kart'taki hata düzeltmesini bütün yükleyicilere yaymak.

**Tarihli kontroller:** Ocak başı BDDK Kasım aylık verisi (yabancı swap pozisyonu beklentisi 26,7 ± 2,3) · yılbaşında Altın sayfasında "Yılbaşından beri" ve Aralık 2026'nın ayrı ay kalması · Ocak 3. haftası MKK Aralık yabancı fon bakiyesi (üç fon hipotezi) ve VAP fon verisi · 27.01.2027 Hazine altın tahvili listesi · her ay elle: Traktör (OSD), PTF, TBB · Nisan: YER2 yıl sonu satırı · Mayıs: yeni FİR satırı.

## Sayfa dizini
Artifact slug'ı son sütunda; bağlantılar scripts/build_artifact.py PAGES listesindedir. Notlar `notlar/` klasöründedir.

| Menü | Klasör | Not dosyası | Artifact slug |
|---|---|---|---|
| Giriş | giris/ | giris.md | `bac92299-2e02-44d0-a4da-45e5457e1dc3` |
| Rezerv | rezerv/ | rezerv.md | `49d4a565-13ab-48c7-a104-0f98a491fc3e` |
| · Net rezerv (Rezerv sayfasında sekme) | kaynak/ | net-rezerv.md | `88bf8eae-2be7-4968-af65-eae9db0151bc` |
| · Döviz alım-satım tahmini | doviz-tahmin/ | doviz-tahmin.md | `44e9ce14-bd83-4f77-b319-64f48cdda278` |
| Swap | swap/ | swap.md | `bb8a23dd-bb4e-4d84-b1ff-3955788871a3` |
| · Döviz | swap-doviz/ | swap-doviz.md · carry: swap-doviz-carry.md | `a357b9aa-33e8-4fb6-a94b-199b78a4fca7` |
| · Altın | swap-altin/ | swap-altin.md | `8c0f3020-63dc-4137-b381-b69fcf020adf` |
| · BIST Swap Piyasası | swap-bist/ | swap.md | `a52ea804-d249-4f2c-97d3-810fe3876f42` |
| Likidite | likidite/ | likidite.md | `8c915683-5b5f-4dee-ae3a-4a0a19e90ccb` |
| · Net fonlama kırılımı (sekme) | net-fonlama/ | likidite.md | `6dcc3a17-81cb-4fc9-a96c-497f5c3e49d7` |
| · Likidite içeriği (sekme) | likidite-kopru/ | likidite.md | `6e0b7823-795b-4523-877a-934829c059ff` |
| · Serbest mevduat | serbest-mevduat/ | serbest-mevduat.md | `fa58a1be-ee46-441b-91db-f0b2ae34fb40` |
| · SFİ | sfi/ | sfi.md | `eb15bde0-c06c-4fcd-8dd0-93dddcc54bb2` |
| · BIST Repo | bist-repo/ | bist-repo.md | `2d8ebcab-ac17-4063-bf6a-6c6a2c8d5b7b` |
| Çek | cek/ | cek.md | `9c01fe71-58df-460e-b42f-76b80570c7fa` |
| Altın | altin/ | altin-ithalat.md | `bec51bae-a7ea-40dc-8755-88921ff0e611` |
| Kur | kur/ | kur.md | `056a9998-6a00-4908-b34c-29a9e42e70fa` |
| Mevduat | mevduat/ | mevduat.md | `5dc065a1-7740-416b-af6b-067fd9652949` |
| · Yurt içi yerleşik mevduat | yurtici-mevduat/ | yurtici-mevduat.md | `b07303cb-6a73-498f-9fbd-e3d5952e40c3` |
| Faiz | faiz-mevduat/ | faiz-mevduat.md | `e2a0c83d-16d5-41f3-99d3-9dea9a97209e` |
| Kredi | kredi/ | kredi.md | `3aba2dde-4da0-486d-bca7-7abf34fe650a` |
| Kart İstatistikleri | kart/ | kart.md | `d19aac81-54b7-4dcb-bb50-ae8150b02f5c` |
| · Ödeme endeksi | odeme-endeksi/ | odeme-endeksi.md | `ea45d3e5-0405-4b2d-b34f-80c8fd7f749f` |
| Döviz İşlemleri | doviz/ | doviz.md | `939662e0-71c3-4eea-836b-abba609f2589` |
| · Uzlaşmalı Vadeli Döviz | uzlasmali/ | uzlasmali.md | `0c283029-1704-4edf-a041-9daac739cf41` |
| · Depo | depo/ | depo.md | `ed6ec834-fc6c-4890-b051-75bd76fa31f6` |
| Ödemeler Dengesi | odemeler-dengesi/ | odemeler-dengesi.md | `ae13655b-b3d3-442a-bb63-0ec03ed3dec2` |
| · Ayrıntılı Sunum | odemeler-ayrintili/ | odemeler-ayrintili.md | `67012f00-c5ce-4612-b0c0-5b14aae92fdf` |
| · Yurtdışı Borçlanma | yurtdisi-borclanma/ | yurtdisi-borclanma.md | `160b51fa-9ffd-4461-9084-557ecba637c9` |
| Menkul Kıymet İstatistikleri | menkul/ | menkul.md | `b48dd993-4996-450b-9d78-0c8ac7839e45` |
| · DİBS | dibs/ | dibs.md | `89bafe2d-cd55-461f-9bc8-5493c43c7276` |
| · TCMB | tcmb-menkul/ | tcmb-menkul.md | `4ae95707-466d-4411-9a93-b19145a47b0f` |
| · Yabancı yatırımcı | yabanci/ | yabanci.md | `e0d82579-bb57-48e2-8bcb-77fed951061f` |
| Kamu | kamu/ | — | `f784a84f-c039-4692-ad25-d0906423346d` |
| · Mevduat | kamu-mevduat/ | kamu-mevduat.md | `c7365ff3-bd22-424e-b50e-80e6b559dce4` |
| Enerji | enerji/ | enerji.md | `25b42556-90c1-4b1a-9d63-c2bc37da38e4` |
| Konut | konut/ | konut.md | `09b60bb6-0280-4c97-a767-0b6fe5bb7d64` |
| · Fiyat endeksi | konut-fiyat/ | konut-fiyat.md | `cf9a68bc-596f-4979-9738-701cce178d03` |
| HMB | hmb/ | hmb.md | `a866853d-af53-4a44-a6fd-68c5c87d0a89` |
| Para | para/ | para.md | `ddb23bb3-f21a-4f45-a1e6-97633b4812d3` |
| Tarım | tarim/ | tarim.md | `c7a512d3-d4c9-4188-b1de-6864da58f895` |
| · Traktör | traktor/ | traktor.md | `923e8281-2321-43fb-b87d-b5112e99a656` |
| Hanehalkı | hanehalki/ | hanehalki.md | `4715a8a8-a284-4296-a253-9333b80f60c3` |
| Fon | fon/ | fon.md | `f212ec21-1ba8-4a44-81ab-adb11515c1bb` |

## Ortak not dosyaları
- `ortak-kurallar.md` haftalık dönem ve tarih standardı, orta kutular, chartkit, bilgi kutusu, renkler
- `altyapi.md` site, yayın akışı, tohum verisi, TÜİK, GitHub gizleme kararı
- `proje-tanimi.md` amaç, formül bulma sırası, gösterge tanımı, EVDS'te veri bulma
- `seri-katalogu.md` bulunan ama kullanılmayan seriler, BDDK bülten uç noktaları
- `pertavsiz-klasoru.md` Mac klasörünün yeri · `kayit-gunlugu.md` eski "kaldığımız yer" kayıtları
- Arşiv: `swap-altin-arsiv.md`, `swap-doviz-arsiv.md`, `rezerv-arsiv.md`
