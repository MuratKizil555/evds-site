{
  // Sitenin sol menüsü. Yeni bölüm eklemek için SECTIONS listesine bir satır ekle.
  const SECTIONS = [
    { id: 'rezerv', title: 'Rezerv', href: '../rezerv/', also: ['kaynak'] },
    { id: 'doviz-tahmin', title: 'Döviz alım-satım tahmini', href: '../doviz-tahmin/', sub: true },
    { id: 'swap', title: 'Swap', href: '../swap/' },
    { id: 'swap-doviz', title: 'Döviz', href: '../swap-doviz/', sub: true },
    { id: 'swap-altin', title: 'Altın', href: '../swap-altin/', sub: true },
    { id: 'swap-bist', title: 'BIST Swap Piyasası', href: '../swap-bist/', sub: true },
    { id: 'likidite', title: 'Likidite', href: '../likidite/', also: ['net-fonlama'] },
    { id: 'bist-repo', title: 'BIST Repo', href: '../bist-repo/', sub: true },
    { id: 'cek', title: 'Çek', href: '../cek/' },
    { id: 'altin', title: 'Altın', href: '../altin/' },
    { id: 'kur', title: 'Kur', href: '../kur/' },
    { id: 'mevduat', title: 'Mevduat', href: '../mevduat/' },
    { id: 'yurtici-mevduat', title: 'Yurt içi yerleşik mevduat', href: '../yurtici-mevduat/', sub: true },
    { id: 'faiz-mevduat', title: 'Faiz', href: '../faiz-mevduat/' },
    { id: 'kart', title: 'Kart İstatistikleri', href: '../kart/' },
    { id: 'doviz', title: 'Döviz İşlemleri', href: '../doviz/' },
    { id: 'uzlasmali', title: 'Uzlaşmalı Vadeli Döviz', href: '../uzlasmali/', sub: true },
    { id: 'odemeler-dengesi', title: 'Ödemeler Dengesi', href: '../odemeler-dengesi/' },
    { id: 'odemeler-ayrintili', title: 'Ayrıntılı Sunum', href: '../odemeler-ayrintili/', sub: true },
    { id: 'yurtdisi-borclanma', title: 'Yurtdışı Borçlanma', href: '../yurtdisi-borclanma/', sub: true },
    { id: 'menkul', title: 'Menkul Kıymet İstatistikleri', href: '../menkul/' },
    { id: 'kamu', title: 'Kamu', href: '../kamu/' },
    { id: 'kamu-mevduat', title: 'Mevduat', href: '../kamu-mevduat/', sub: true },
    { id: 'enerji', title: 'Enerji', href: '../enerji/' },
    { id: 'konut', title: 'Konut', href: '../konut/' },
  ];
  const SOON = ['Fiyatlar', 'Parasal', 'Dış istatistikler'];
  const here = location.pathname.split('/').filter(Boolean);
  const nav = document.getElementById('nav');
  if (nav) {
    const brand = document.createElement('p'); brand.className = 'brand'; brand.textContent = 'EVDS Pano';
    const tag = document.createElement('p'); tag.className = 'tag'; tag.textContent = 'TCMB istatistikleri, her gün güncel';
    nav.append(brand, tag);
    for (const s of SECTIONS) {
      const a = document.createElement('a'); a.href = s.href; a.textContent = s.sub ? '· ' + s.title : s.title;
      if (s.sub) { a.style.paddingLeft = '26px'; a.style.fontSize = '14px'; a.style.minHeight = '36px'; a.style.paddingTop = '7px'; a.style.paddingBottom = '7px'; }
      if (here.includes(s.id) || (s.also || []).some(x => here.includes(x))) a.setAttribute('aria-current', 'page');
      nav.append(a);
    }
    for (const t of SOON) { const sp = document.createElement('span'); sp.className = 'soon'; sp.textContent = t + ' · yakında'; nav.append(sp); }
  }
}

// Grafik bilgi kutusu grafiğin üstünü kapatmasın (kullanıcı isteği 11.12.2026):
// sayfaların kendi .tip kutusu gizlenir; içeriği grafiğin hemen üstündeki ayrılmış şeride tek satır olarak yazılır.
(function () {
  const st = document.createElement('style');
  st.textContent = '.fig>.tip{visibility:hidden!important}' +
    '.tipbar{min-height:38px;display:flex;align-items:flex-end;font-size:12.5px;line-height:1.5;color:var(--ink);padding:0 2px 4px;font-variant-numeric:tabular-nums}' +
    '.tipbar .sep{color:var(--mut);padding:0 7px}';
  document.head.appendChild(st);
  function hook(tip) {
    if (tip._bar) return;
    const fig = tip.parentElement, wrap = document.createElement('div'), bar = document.createElement('div');
    bar.className = 'tipbar';
    fig.parentElement.insertBefore(wrap, fig);
    wrap.append(bar, fig);
    tip._bar = bar;
    const sync = () => {
      const on = tip.style.display && tip.style.display !== 'none';
      const h = on ? '<div>' + tip.innerHTML.replace(/<br\s*\/?>/gi, '<span class="sep">·</span>') + '</div>' : '';
      if (bar.innerHTML !== h) bar.innerHTML = h;
    };
    const vis = () => { wrap.style.display = fig.style.display === 'none' ? 'none' : ''; };
    new MutationObserver(sync).observe(tip, { attributes: true, attributeFilter: ['style'], childList: true, subtree: true, characterData: true });
    new MutationObserver(vis).observe(fig, { attributes: true, attributeFilter: ['style'] });
    sync(); vis();
  }
  const scan = () => document.querySelectorAll('.fig>.tip').forEach(hook);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', scan); else scan();
  new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
})();
