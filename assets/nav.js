{
  // Sitenin sol menüsü. Yeni bölüm eklemek için SECTIONS listesine bir satır ekle.
  const SECTIONS = [
    { id: 'giris', title: 'Giriş', href: '../giris/' },
    { id: 'rezerv', title: 'Rezerv', href: '../rezerv/', also: ['kaynak'] },
    { id: 'doviz-tahmin', title: 'Döviz alım-satım tahmini', href: '../doviz-tahmin/', sub: true },
    { id: 'swap', title: 'Swap', href: '../swap/' },
    { id: 'swap-doviz', title: 'Döviz', href: '../swap-doviz/', sub: true },
    { id: 'swap-altin', title: 'Altın', href: '../swap-altin/', sub: true },
    { id: 'swap-bist', title: 'BIST Swap Piyasası', href: '../swap-bist/', sub: true },
    { id: 'likidite', title: 'Likidite', href: '../likidite/', also: ['net-fonlama', 'likidite-kopru'] },
    { id: 'serbest-mevduat', title: 'Serbest mevduat', href: '../serbest-mevduat/', sub: true },
    { id: 'sfi', title: 'SFİ', href: '../sfi/', sub: true },
    { id: 'bist-repo', title: 'BIST Repo', href: '../bist-repo/', sub: true },
    { id: 'cek', title: 'Çek', href: '../cek/' },
    { id: 'altin', title: 'Altın', href: '../altin/' },
    { id: 'kur', title: 'Kur', href: '../kur/' },
    { id: 'mevduat', title: 'Mevduat', href: '../mevduat/' },
    { id: 'yurtici-mevduat', title: 'Yurt içi yerleşik mevduat', href: '../yurtici-mevduat/', sub: true },
    { id: 'faiz-mevduat', title: 'Faiz', href: '../faiz-mevduat/' },
    { id: 'kredi', title: 'Kredi', href: '../kredi/' },
    { id: 'kart', title: 'Kart İstatistikleri', href: '../kart/' },
    { id: 'odeme-endeksi', title: 'Ödeme endeksi', href: '../odeme-endeksi/', sub: true },
    { id: 'doviz', title: 'Döviz İşlemleri', href: '../doviz/' },
    { id: 'uzlasmali', title: 'Uzlaşmalı Vadeli Döviz', href: '../uzlasmali/', sub: true },
    { id: 'depo', title: 'Depo', href: '../depo/', sub: true },
    { id: 'odemeler-dengesi', title: 'Ödemeler Dengesi', href: '../odemeler-dengesi/' },
    { id: 'odemeler-ayrintili', title: 'Ayrıntılı Sunum', href: '../odemeler-ayrintili/', sub: true },
    { id: 'yurtdisi-borclanma', title: 'Yurtdışı Borçlanma', href: '../yurtdisi-borclanma/', sub: true },
    { id: 'menkul', title: 'Menkul Kıymet İstatistikleri', href: '../menkul/' },
    { id: 'dibs', title: 'DİBS', href: '../dibs/', sub: true },
    { id: 'tcmb-menkul', title: 'TCMB', href: '../tcmb-menkul/', sub: true },
    { id: 'yabanci', title: 'Yabancı yatırımcı', href: '../yabanci/', sub: true },
    { id: 'kamu', title: 'Kamu', href: '../kamu/' },
    { id: 'kamu-mevduat', title: 'Mevduat', href: '../kamu-mevduat/', sub: true },
    { id: 'enerji', title: 'Enerji', href: '../enerji/' },
    { id: 'konut', title: 'Konut', href: '../konut/' },
    { id: 'konut-fiyat', title: 'Fiyat endeksi', href: '../konut-fiyat/', sub: true },
    { id: 'hmb', title: 'HMB', href: '../hmb/' },
    { id: 'para', title: 'Para', href: '../para/' },
    { id: 'tarim', title: 'Tarım', href: '../tarim/' },
    { id: 'traktor', title: 'Traktör', href: '../traktor/', sub: true },
    { id: 'hanehalki', title: 'Hanehalkı', href: '../hanehalki/' },
    { id: 'fon', title: 'Fon', href: '../fon/' },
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

// Grafik bilgi kutusu grafiği kapatmasın (kullanıcı isteği 11.12.2026: "eskisi gibi yapıp grafikte çubuk olmayan yerde göster"):
// sayfalar kutuyu (.fig>.tip) yine kendileri doldurur ve konumlar; bu kod konumu, grafikteki çubuk, çizgi, nokta ve
// yazılara çarpmayan, imlece en yakın boş alana taşır. Boşluk yoksa en az örten yeri seçer.
(function () {
  const CELL = 6, PAD = 4;
  function build(fig) {
    const W = fig.clientWidth, H = fig.clientHeight, cw = Math.max(1, Math.ceil(W / CELL)), ch = Math.max(1, Math.ceil(H / CELL));
    const g = new Uint8Array(cw * ch), fr = fig.getBoundingClientRect();
    const mark = (x0, y0, x1, y1) => {
      const a = Math.max(0, Math.floor((x0 - PAD) / CELL)), b = Math.max(0, Math.floor((y0 - PAD) / CELL));
      const c = Math.min(cw - 1, Math.floor((x1 + PAD) / CELL)), d = Math.min(ch - 1, Math.floor((y1 + PAD) / CELL));
      for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) g[y * cw + x] = 1;
    };
    for (const svg of fig.querySelectorAll('svg')) {
      if (svg.closest('.tip')) continue;
      const ctm = svg.getScreenCTM(); if (!ctm) continue;
      const P = (x, y) => { const q = new DOMPoint(x, y).matrixTransform(ctm); return [q.x - fr.left, q.y - fr.top]; };
      for (const el of svg.querySelectorAll('rect,circle,ellipse,text,path,polyline,polygon,line')) {
        if (el.id === 'hov' || el.closest('.ckx') || el.closest('defs')) continue;
        const cs = getComputedStyle(el);
        if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
        const tag = el.tagName.toLowerCase(), fill = cs.fill || '';
        if (tag === 'line' && (el.id === 'hx' || el.classList.contains('hx') || parseFloat(cs.strokeWidth) < 1.4 || (cs.strokeDasharray && cs.strokeDasharray !== 'none'))) continue;
        const noFill = fill === 'none' || fill === 'transparent' || /rgba\([^)]*,\s*0\)$/.test(fill) || +cs.fillOpacity === 0;
        if (tag === 'rect' && noFill) continue;
        if (tag === 'line') { const [x0, y0] = P(+el.getAttribute('x1') || 0, +el.getAttribute('y1') || 0), [x1, y1] = P(+el.getAttribute('x2') || 0, +el.getAttribute('y2') || 0); mark(Math.min(x0, x1), Math.min(y0, y1), Math.max(x0, x1), Math.max(y0, y1)); continue; }
        let b; try { b = el.getBBox(); } catch (e) { continue; }
        if ((tag === 'path' || tag === 'polyline' || tag === 'polygon') && (b.width > 30 || b.height > 30)) {
          if (!noFill && +cs.fillOpacity >= 0.5) { const [x0, y0] = P(b.x, b.y), [x1, y1] = P(b.x + b.width, b.y + b.height); mark(Math.min(x0, x1), Math.min(y0, y1), Math.max(x0, x1), Math.max(y0, y1)); continue; }
          const L = el.getTotalLength ? el.getTotalLength() : 0, n = Math.min(800, Math.ceil(L / 3));
          for (let k = 0; k <= n; k++) { const q = el.getPointAtLength(L * k / n), [x, y] = P(q.x, q.y); mark(x - 1, y - 1, x + 1, y + 1); }
          continue;
        }
        const [x0, y0] = P(b.x, b.y), [x1, y1] = P(b.x + b.width, b.y + b.height);
        if (tag === 'rect' && Math.abs(x1 - x0) > W * 0.9 && Math.abs(y1 - y0) > H * 0.5) continue;
        mark(Math.min(x0, x1), Math.min(y0, y1), Math.max(x0, x1), Math.max(y0, y1));
      }
    }
    const S = new Uint32Array((cw + 1) * (ch + 1));
    for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) S[(y + 1) * (cw + 1) + x + 1] = g[y * cw + x] + S[y * (cw + 1) + x + 1] + S[(y + 1) * (cw + 1) + x] - S[y * (cw + 1) + x];
    return { S, cw, ch, W, H };
  }
  function place(tip) {
    const fig = tip.parentElement; if (!fig || tip.style.display === 'none' || !tip.style.display) return;
    if (!fig._occ || fig._occ.W !== fig.clientWidth || fig._occ.H !== fig.clientHeight) fig._occ = build(fig);
    const { S, cw, ch, W, H } = fig._occ, w = tip.offsetWidth, h = tip.offsetHeight;
    if (!w || !h) return;
    const tw = Math.ceil(w / CELL), th = Math.ceil(h / CELL);
    const mx = fig._mx != null ? fig._mx : (parseFloat(tip.style.left) || 0) + w / 2, my = fig._my != null ? fig._my : (parseFloat(tip.style.top) || 0) + h / 2;
    let best = null, bs = Infinity;
    for (let cy = 0; cy + th <= ch; cy++) for (let cx = 0; cx + tw <= cw; cx++) {
      const x = cx * CELL, y = cy * CELL; if (x + w > W || y + h > H) continue;
      const o = S[(cy + th) * (cw + 1) + cx + tw] - S[cy * (cw + 1) + cx + tw] - S[(cy + th) * (cw + 1) + cx] + S[cy * (cw + 1) + cx];
      const covers = mx >= x - 6 && mx <= x + w + 6 && my >= y - 6 && my <= y + h + 6;
      const dx = Math.max(x - mx, 0, mx - (x + w)), dy = Math.max(y - my, 0, my - (y + h));
      const sc = o * 1e7 + (covers ? 5e6 : 0) + dx * dx + dy * dy;
      if (sc < bs) { bs = sc; best = [x, y]; }
    }
    // grafikte boş yer yoksa kutu grafiğin hemen üstüne (lejant satırının üzerine) çıkar; çubukların üstüne binmez
    if (bs >= 1e7) for (let x = 0; x + w <= W; x += CELL) {
      const y = -h - 6, dx = Math.max(x - mx, 0, mx - (x + w)), dy = my - y, sc = 2e6 + dx * dx + dy * dy;
      if (sc < bs) { bs = sc; best = [x, y]; }
    }
    if (!best) return;
    const L = best[0] + 'px', T = best[1] + 'px';
    tip._pl = L + ',' + T;
    if (tip.style.left !== L) tip.style.left = L;
    if (tip.style.top !== T) tip.style.top = T;
  }
  function hook(tip) {
    if (tip._hooked) return; tip._hooked = true;
    const fig = tip.parentElement;
    fig.addEventListener('mousemove', e => { const r = fig.getBoundingClientRect(); fig._mx = e.clientX - r.left; fig._my = e.clientY - r.top; }, true);
    fig.addEventListener('mouseleave', () => { fig._mx = fig._my = null; });
    new MutationObserver(ms => {
      for (const m of ms) { const t = m.target; if (t.nodeType === 1 && (t.closest && (t.closest('.ckx') || t.closest('.tip')))) continue; if (t === tip || (t.tagName && t.tagName.toLowerCase() === 'line')) continue; fig._occ = null; break; }
    }).observe(fig, { childList: true, subtree: true, attributes: true, attributeFilter: ['d', 'height', 'width', 'x', 'y', 'visibility'] });
    let busy = false;
    new MutationObserver(() => {
      if (busy) return;
      if (tip._pl === tip.style.left + ',' + tip.style.top && tip.style.display !== 'none') return;
      busy = true; try { place(tip); } finally { busy = false; }
    }).observe(tip, { attributes: true, attributeFilter: ['style'], childList: true, subtree: true, characterData: true });
  }
  const scan = () => document.querySelectorAll('.fig>.tip').forEach(hook);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', scan); else scan();
  new MutationObserver(scan).observe(document.documentElement, { childList: true });
})();

// Haftalık dönem standardı (kullanıcı onayı 20.12.2026, tüm pano): hafta = Cumartesi–Cuma; günlerinin çoğu (en az 4 günü)
// seçili dönemde olan hafta sayılır. Dönen aralık [ilk haftanın Cumartesi'si, son haftanın Cuma'sı]; hiçbir hafta girmiyorsa aralık aynen döner.
window.wkSnap = function (from, to) {
  const D = 864e5, fri = t => t + ((5 - new Date(t).getUTCDay() + 7) % 7) * D;
  let a = fri(from); if (Math.min(a, to) - from < 3 * D) a += 7 * D;
  let b = fri(to); if (to - Math.max(b - 6 * D, from) < 3 * D) b -= 7 * D;
  return a > b ? [from, to] : [a - 6 * D, b];
};
