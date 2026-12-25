# Not: Swap

- Swap: https://claude.ai/artifact/QAB9sc1EuL6LyJSzPJeb7g (slug bb8a23dd-bb4e-4d84-b1ff-3955788871a3) — şimdilik yer tutucu, veri yok; mcp yeteneği veri eklenince declare_capabilities ile tanımlanacak (PAGES'te yükleyici None).

- BIST Swap Piyasası (Swap'ın alt başlığı): https://claude.ai/artifact/MQ3tBnXDdCKRH8P4Zk45SZ (slug a52ea804-d249-4f2c-97d3-810fe3876f42).

### Swap bölümü (27.11.2026'da kullanıcı isteğiyle açıldı; menüde Rezerv kaynakları'nın altında)
- Menüde alt başlıklar: nav.js SECTIONS satırında `sub: true` → girintili, "· " önekli, küçük yazı. İlk alt başlık: **BIST Swap Piyasası** (sayfa swap-bist/).
- **BIST Swap Piyasası sayfası:** seri TP.SWAPTEKTAR.BISWAPSTOKUSDTUTAR (stok, milyon $ → milyar $ gösterim, iş günü, 04.01.2021'den; Ocak 2022'den beri 0). Üstte iki kutu: stok, önceki iş gününe göre değişim. Grafik: stok çubukları (koyu zeytin yeşili --olive, kullanıcı isteği: daha önce kullanılmamış renk), ilk çubuk referans günü, iş günü ekseni. Sağ kutu: seçili aralıkta stok değişimi (başlangıç, son, fark); bir güne tıklanınca o günün önceki iş gününe göre değişimi; ikinci tıklama aralığa döner. Tarih: 1W…5Y, Tümü; varsayılan **Tümü** (stok 2022'den beri sıfır olduğu için). Günlük işlem tutarı (BISWAPUSDTUTAR) henüz kullanılmıyor. Veri: data/swapbist.json; artifact scripts/artifact_loader_swapbist.js.
- Swap ana sayfası (swap/) şimdilik yalnızca başlık ("Bu bölüm hazırlanıyor"); alt başlıklar kullanıcı istedikçe eklenir. Kullanıcı isteği ilerleyişi: madde madde ("1-… 2-…") talimat veriyor.
- BIST swap doğrulaması (27.11.2026): sayfadaki günlük stok değişimi EVDS'in "Fark" formülüyle (formulas=2) birebir aynı (ör. 16.12.2021 −1.057,65 milyon $). Stok değişimi ≠ günlük işlem tutarı (fark = vadesi dolan swaplar).
- Aday veri grubu: bie_swaptektarf (TCMB Taraflı Swap İşlemleri, iş günü, milyon $, 04.01.2021'den, 22 seri): döviz karşılığı TL swap piyasası (akım/stok), BIST swap piyasası, TL karşılığı altın swap piyasası, döviz karşılığı TL swap geleneksel ihaleleri (alım/satım yönlü), miktar ihaleleri, altın karşılığı TL swap ihaleleri, döviz karşılığı altın swap (net alım), toplam stok alım/satım yönlü (TOTALSTOKALIMYONLU / TOTALSTOKSATIMYONLU), depo işlemine dönenler.

- **Öncelik (kullanıcı, 05.12.2026): "swap meselesi bu panodaki en önemli mesele."** Swap bölümü (Döviz, Altın, BIST alt başlıkları) ve rezervdeki swap etkisi (Rezerv kaynakları › swap hariç) en öncelikli iş.
