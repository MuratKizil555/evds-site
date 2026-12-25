# Not: Pertavsiz klasoru

## Pertavsız klasörünün konumu (20.12.2026'da taşındı)
- **Gerçek konum:** `/Users/quantummk/Claude Projeler/Pertavsız` (kaynak kütüphanesi + `evds-dashboard/` kopyası ve `evds-dashboard/yedek/`). Yedekler ve dosya okuma/yazma için bu adres kullanılır.
- `/Users/quantummk/Desktop/Pertavsız` artık bu klasöre giden **sembolik bağlantıdır** (kopya değil). **Bağlantı silinmez, yerine yeni Pertavsız klasörü açılmaz.**
- Cihaz köprüsü bağlantı üzerinden bağlanamıyor (eski Masaüstü adresi "failed to mount"; device_commit_files bağlantı üzerinden yolu reddeder) → oturumda klasör yoksa `device_request_folder_access` ile **yeni adres** istenir. Kabukta bağlama adı `$HOME/mnt/Claude Projeler--Pertavsız` (20.12.2026'da okuma doğrulandı, yedek klasörü yazılabilir).
- "Kaydet" adımındaki Mac yedeği: `/Users/quantummk/Claude Projeler/Pertavsız/evds-dashboard/yedek/`; açma: `cd "$HOME/mnt/Claude Projeler--Pertavsız/evds-dashboard" && tar --overwrite -xzf yedek/...`.
- İndirilenler'deki 5 Aralık yedekleri: `/Users/quantummk/Claude Projeler/EVDS yedek`. Oyun projesi ayrıdır: `/Users/quantummk/Claude Projeler/Oyun`. Klasördeki not: `Pertavsız/KONUM_DEGISTI.md`.
- Aşağıda "Masaüstündeki Pertavsız klasörü" diye geçen yerler bu konumu kasteder.
