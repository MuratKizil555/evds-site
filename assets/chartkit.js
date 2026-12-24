// EVDS Pano ortak grafik davranışları (kullanıcı isteği 04.12.2026, TradingView gibi):
//  • kesikli dikey + yatay imleç, sol eksende imlecin hizasındaki değer etiketi
//  • fare tekerleği: imlecin altındaki tarih sabit kalacak şekilde yakınlaştır / uzaklaştır
//  • basılı tutup sürükleme: aralığı yatayda kaydır (sürüklemeden tıklama sayfanın kendi tıklamasıdır)
// Sayfaların ortak yapısına dayanır: #from/#to tarih kutuları (change → onInput), grafikteki görünmez
// üst katman (rect #hov / .hov) ve sayfanın kendi dikey imleç çizgisi (line #hx / .hx). Kendi imleci olan
// sayfalar (#ch) hariç tutulur.
(function(){
  const st=document.createElement('style');
  st.textContent='svg line#hx,svg line.hx{stroke:var(--mut);stroke-width:1px;stroke-dasharray:3 3}svg rect#hov,svg rect.hov{cursor:crosshair!important}';
  document.head.appendChild(st);
  const NS='http://www.w3.org/2000/svg',DAY=864e5;
  const isOv=el=>el&&el.tagName==='rect'&&(el.id==='hov'||el.classList.contains('hov'))&&!el.ownerSVGElement.querySelector('#ch');
  const num=s=>{s=String(s).replace(/\s/g,'').replace(/−/g,'-').replace(/[^0-9,.\-]/g,'');if(!/\d/.test(s))return NaN;return parseFloat(s.replace(/\./g,'').replace(',','.'))};
  const geo=ov=>({x:+ov.getAttribute('x'),y:+ov.getAttribute('y'),w:+ov.getAttribute('width'),h:+ov.getAttribute('height')});
  // Sol eksen ölçeği: eksen etiketlerinden (text-anchor=end, çizim alanının solunda) doğrusal ölçek çıkarılır
  function scale(svg,g){const t=[];for(const e of svg.querySelectorAll('text[text-anchor="end"]')){const x=+e.getAttribute('x');if(!(x<=g.x))continue;const v=num(e.textContent),y=+e.getAttribute('y');if(isFinite(v)&&isFinite(y))t.push([y-4,v,e.textContent])}
    if(t.length<2)return null;t.sort((a,b)=>a[0]-b[0]);const a=t[0],b=t[t.length-1];if(a[0]===b[0]||a[1]===b[1])return null;
    const dec=Math.max(...t.map(q=>{const m=/,(\d+)/.exec(q[2]);return m?m[1].length:0}));return {f:py=>a[1]+(py-a[0])*(b[1]-a[1])/(b[0]-a[0]),dec:Math.min(dec+1,3),pct:/%/.test(a[2])}}
  function cross(svg){let c=svg.querySelector('g.ckx');if(c)return c;c=document.createElementNS(NS,'g');c.setAttribute('class','ckx');c.setAttribute('pointer-events','none');
    c.innerHTML='<line class="cky" stroke-width="1" stroke-dasharray="3 3"/><rect class="ckb" x="0" height="16" rx="2"/><text class="ckt" text-anchor="end" font-size="11"></text>';svg.appendChild(c);return c}
  function css(v){return getComputedStyle(document.documentElement).getPropertyValue(v).trim()}
  function move(ov,e){const svg=ov.ownerSVGElement,g=geo(ov),r=svg.getBoundingClientRect(),py=e.clientY-r.top;const c=cross(svg);
    if(py<g.y||py>g.y+g.h){c.setAttribute('visibility','hidden');return}c.setAttribute('visibility','visible');
    const l=c.querySelector('.cky'),b=c.querySelector('.ckb'),t=c.querySelector('.ckt');l.setAttribute('x1',g.x);l.setAttribute('x2',g.x+g.w);l.setAttribute('y1',py);l.setAttribute('y2',py);l.setAttribute('stroke',css('--mut'));
    const s=scale(svg,g);if(!s||g.x<20){b.setAttribute('visibility','hidden');t.textContent='';return}
    /* açıkça 'visible' yazılmaz: grubun 'hidden'ını ezer, kutu imleç çıkınca ekranda kalır */b.removeAttribute('visibility');const bw=Math.min(g.x-2,58);b.setAttribute('x',g.x-2-bw);b.setAttribute('width',bw);b.setAttribute('y',py-8);b.setAttribute('fill',css('--ink'));
    t.setAttribute('x',g.x-6);t.setAttribute('y',py+4);t.setAttribute('fill',css('--bg'));t.textContent=s.f(py).toLocaleString('tr-TR',{minimumFractionDigits:s.dec,maximumFractionDigits:s.dec})+(s.pct?'%':'')}
  function hide(svg){const c=svg&&svg.querySelector('g.ckx');if(c)c.setAttribute('visibility','hidden')}
  // Tarih kutuları: date (YYYY-MM-DD) ya da month (YYYY-MM)
  const F=()=>document.getElementById('from'),T=()=>document.getElementById('to');
  const rd=(el,end)=>{const v=el.value;if(!v)return NaN;if(el.type==='month'){const [y,m]=v.split('-').map(Number);return end?Date.UTC(y,m,1)-DAY:Date.UTC(y,m-1,1)}return Date.parse(v+'T00:00:00Z')};
  const wr=(el,t)=>{const d=new Date(t).toISOString();el.value=el.type==='month'?d.slice(0,7):d.slice(0,10)};
  function cur(){const f=F(),t=T();if(!f||!t)return null;const a=rd(f),b=rd(t,true);if(isNaN(a)||isNaN(b))return null;
    const lo=f.min?rd({value:f.min,type:f.type}):-Infinity;const now=new Date();const hi=Math.max(Date.UTC(now.getUTCFullYear(),now.getUTCMonth(),now.getUTCDate()),b);
    return {a,b,lo,hi,month:f.type==='month'}}
  function apply(a,b,R){const span=b-a;if(a<R.lo){a=R.lo;b=Math.min(a+span,R.hi)}if(b>R.hi){b=R.hi;a=Math.max(b-span,R.lo)}
    const f=F(),t=T();const fa=f.value,tb=t.value;wr(f,a);wr(t,b);if(f.value!==fa||t.value!==tb)f.dispatchEvent(new Event('change'))}
  const frac=(ov,cx)=>{const g=geo(ov),r=ov.ownerSVGElement.getBoundingClientRect();return Math.min(1,Math.max(0,(cx-r.left-g.x)/g.w))};
  let raf=0;
  document.addEventListener('wheel',e=>{const ov=e.target;if(!isOv(ov))return;const R=cur();if(!R)return;e.preventDefault();if(raf)return;
    const k=e.deltaY>0?1.25:0.8,span=R.b-R.a,minS=R.month?150*DAY:20*DAY;let ns=Math.max(minS,span*k);ns=Math.min(ns,R.hi-R.lo);if(Math.abs(ns-span)<DAY)return;
    const f=frac(ov,e.clientX),anc=R.a+f*span;raf=requestAnimationFrame(()=>{raf=0;apply(anc-f*ns,anc-f*ns+ns,R)})},{passive:false});
  let drag=null,justDragged=false;
  document.addEventListener('mousedown',e=>{if(e.button!==0||!isOv(e.target))return;const R=cur();if(!R)return;e.preventDefault();drag={x:e.clientX,R,w:geo(e.target).w,moved:false,svg:e.target.ownerSVGElement}});
  window.addEventListener('mousemove',e=>{if(isOv(e.target))move(e.target,e);else if(!drag){const s=e.target&&e.target.closest&&e.target.closest('svg');if(!s||!s.querySelector('g.ckx'))document.querySelectorAll('g.ckx').forEach(c=>c.setAttribute('visibility','hidden'))}
    if(!drag)return;const dx=e.clientX-drag.x;if(Math.abs(dx)>3)drag.moved=true;if(!drag.moved||raf)return;
    const R=drag.R,sh=-dx/drag.w*(R.b-R.a);raf=requestAnimationFrame(()=>{raf=0;if(drag)apply(R.a+sh,R.b+sh,R)})});
  window.addEventListener('mouseup',()=>{if(!drag)return;justDragged=drag.moved;drag=null;if(justDragged)setTimeout(()=>justDragged=false,0)});
  document.addEventListener('click',e=>{if(justDragged&&isOv(e.target)){e.stopPropagation();e.preventDefault();justDragged=false}},true);
  document.addEventListener('mouseout',e=>{if(isOv(e.target)&&!(e.relatedTarget&&isOv(e.relatedTarget)))hide(e.target.ownerSVGElement)});
})();
