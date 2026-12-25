# Not: Proje tanimi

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

## Çalışma ilkesi — proaktif ve güncel (kullanıcı isteği 14.12.2026: "hazır verileri çekiyorsun ama benim istediğim daha proaktif ve güncel olması; bunu her zaman aklında tut")
- Yalnızca EVDS'te hazır yayımlanan seriyi göstermekle yetinilmez. Bir gösterge seyrek (haftalık/aylık) ya da gecikmeli yayımlanıyorsa, daha sık ve güncel yayımlanan kalemlerden (ör. analitik bilançonun günlük kalemleri, TCMB haftalık tabloları, BDDK bültenleri, HMB) **güncel tahmin** yolu Claude tarafından kendiliğinden önerilir; tahmin sayfada resmi veriden ayrı adla/tonla gösterilir.
- Her yeni sayfada ve değişiklikte "bu verinin daha güncel hali nereden çıkarılabilir?" sorusu sorulur ve öneri kullanıcıya sunulur. Formül onay kuralı geçerlidir: öneri onaylanmadan siteye konmaz.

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

### Artifact'ler (sayfa başına bir tane; menü bağlantıları birbirine gider)

- Bu aşamada sayfada veri yorumu yapılmaz, yalnızca görselleştirilir.
