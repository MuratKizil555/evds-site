# Not: Cek

- Çek: https://claude.ai/artifact/LGLoTiPtShNDNXLzqTAq2y (slug 9c01fe71-58df-460e-b42f-76b80570c7fa)

### Çek bölümü — sayfa özellikleri
- Seriler (bie_btocek, aylık, 2008'den): TP.BTO1 toplam ibraz edilen çek adedi, TP.BTO2 toplam ibraz edilen çek tutarı (bin TL), TP.BTO3 karşılıksız çek adedi, TP.BTO4 karşılıksız çek tutarı (bin TL). Tutarlar milyar TL gösterilir (÷10⁶), nominal.
- **Adet / Tutar** düğmeleri tüm sayfayı değiştirir. Üstte üç kutu: karşılıksız, toplam ibraz, karşılıksız oranı (son ay).
- Tek grafik: karşılıksız çek (adet ya da tutar) açık altın/kum rengi çubuklar (--bar), sol eksen sıfırdan + karşılıksız oranı (karşılıksız ÷ toplam ibraz × 100) koyu petrol yeşili düz çizgi (--rate), sağ eksen. Formül sayfada gösterilmez (kullanıcı isteği).
- Tarih: ay seçici + **3M · 6M** (kullanıcı isteği 13.12.2026; son 3/6 ay dahil) · YTD · 1Y · 3Y · 5Y · 10Y · Tümü; varsayılan 3Y. Grafik altında "Kaynak: EVDS".
- **Kutular (kullanıcı isteği 13.12.2026):** kullanıcı tarih seçtiyse (hazır düğme, ay kutuları, tekerlek/sürükleme — usr bayrağı) üç kutu seçili aylardaki toplamı gösterir: başlıklar aynı kalır (önündeki "Seçili dönem ·" kullanıcı isteğiyle kaldırıldı 13.12.2026), karşılıksız = Σ karşılıksız, ibraz = Σ ibraz, oran $$\frac{\sum \text{Karşılıksız}}{\sum \text{İbraz}} \times 100$$ (toplamların oranı); altında "Eylül 2026 – Kasım 2026 · 3 ay". Kutu rakamları bir kademe küçük (.tiles .big clamp(26px,3vw,42px); kullanıcı isteği 13.12.2026 "sığmalı"). Seçim yoksa (açılış) son ay. Test: 3M Eyl–Kas 2026 adet 78.990 / 2.854.105 = %2,77.
