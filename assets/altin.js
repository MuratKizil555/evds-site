// OTOMATİK ÜRETİLİR (scripts/build_altin.py) — elle değiştirmeyin; kaynak: swap-altin/index.html
// altinEngine({data, UR}): data = seri adı -> Map(ms, değer); dönüş: rowsW() haftalık satırlar (ton), full30(v)
window.altinEngine=function({data,UR}){
let CACHE={};const OZ=31.1034768,DAY=864e5,MINS={w:Date.UTC(2021,0,8)},domT=()=>0;
const me=ms=>{const t=new Date(ms);return Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+1,0)},ms0=ms=>{const t=new Date(ms);return Date.UTC(t.getUTCFullYear(),t.getUTCMonth(),1)};
const S=k=>CACHE['s_'+k]||(CACHE['s_'+k]=[...data[k].entries()].sort((a,b)=>a[0]-b[0]));const PS=()=>CACHE.ps||(CACHE.ps=lbmaPx(S('px')));
const at=(arr,d)=>{let lo=0,hi=arr.length-1,v=null;while(lo<=hi){const m=(lo+hi)>>1;if(arr[m][0]<=d){v=arr[m][1];lo=m+1}else hi=m-1}return v};
// TCMB'ye ait altın E = fiziki altın (A11) − bankalara ait altın (ZK + altın mevduatı + teminat + yurt dışı bankaların altın hesabı) + swapla verilen altın (bankalar + yurt dışı) − swapla bankalardan gelen altın (g6 + g14 + g18; Temmuz 2024'te bitti)
//   Akımlar (ton; + TCMB'ye altın girdi, − çıktı):  alım/satım = ΔE ; bankalarla swap = −Δdom ; yurt dışı swap = −Δab ; bankalara ait = Δbank
//   Denklik: ΔA11 = alım/satım + bankalarla swap + yurt dışı swap + bankalara ait altın değişimi + standart dışı altından çevrilen (−ΔA161)
//   23.12.2026: g18 (döviz karşılığı altın swapı, net alım) da düşülüyor; önceden atlanıyordu ve Ağustos 2024 öncesinde E'yi 15–38 ton yüksek gösteriyordu.
//   Sınama: E + swapla gelen = TCMB finansal tablosu (TCMB + Hazine), 2023 sonu 510,2 + 64,0 = 524,1 + 50,1. 30 t taşınmadan önce çeyrek sonlarında Dünya Altın Konseyi'nin Türkiye rakamlarıyla fark ≤ 1,3 ton (2021 Ç4 – 2024 Ç4), çoğunda 0,0.
const gsum=(k,d)=>k.reduce((t,x)=>t+(at(S(x),d)||0),0),ALIM=['g6','g14','g18'];
// Hazine'nin TCMB'deki altını (ton): P3112 (TP.BL0823) 31.12.2021'de açıldı; öncesinde aynı altın TP.BL1111 satırındaydı (son değeri 44,33 t = yeni satırın ilk değeri)
const HZ=d=>{const x=at(S('hz'),d)??at(S('hz0'),d);return x==null?null:x/1e6};
// Yurt dışı bankaların altın hesabı (P4.2, ton; TCMB ya da Hazine malı değil, 23.12.2026'da kullanıcı onayıyla "Bankalara ait"e taşındı). Nisan–Mayıs 2023'te geldi, haftası yayımlanmadı:
//   Mart 2023'te kısa vadeli dış borç (TP.KVDB01, altınsız) P4 satırıyla birlikte arttı → altın yok; Haziran 2023'te TP.KVDB01 − TP.KALVADBG.K12 = 1.856 mn $ = 30 t × fiyat ve ödemeler dengesinde (ODEAYRSUNUM6.Q144) haziranda giriş yok → 31 Mayıs'ta oradaydı.
const YB0=Date.UTC(2023,2,31),YB1=Date.UTC(2023,4,31),YB=d=>{const y=S('yb'),a=S('yba');if(!y.length&&!a.length)return null;if(d<=YB0)return 0;if(d<YB1)return null;const v=at(y,d)??at(a,d)??(y[0]||a[0])[1];return v/1e6};
// Uluslararası standartta olmayan TCMB altını (A161, ton). Standarda çevrilince A11 artar; alım-satım sayılmaz (18.12.2026 haftası: 2,832 → 0,319 t, A11'e +2,514 t). 2013'ten beri ikinci hareket (ilki 13.12.2019).
const NSD=(d,mon)=>{const x=mon&&data.nsa&&at(S('nsa'),d)||data.ns&&at(S('ns'),d);return x==null||x===undefined?null:x/1e6};
// Ortak alanlar: bk = yurt içi bankalara ait altın; win = 30 tonun gelip gelmediği bilinmeyen tarih (30 t ayrılmaz, E boş kalır)
function own0(r){const y=YB(r.d);r.win=r.d>YB0&&r.d<YB1;r.yb=y||0;r.bank=r.bk+r.yb;r.E0=r.ab==null?null:r.a-r.bk+r.dom+r.ab;r.E=r.E0==null||r.win?null:r.E0-r.yb;r.ns=NSD(r.d,r.mon);return r}
// TCMB'nin altın fiyatı ($/ons): altın rezervinin değeri ÷ ons (haftalık)
const tpx=d=>{const c=data.c1.get(d),a=data.wa.get(d);return c&&a?c/(a/1e6/OZ):null},LB0=Date.UTC(2025,0,1);
// Altın rezervinin sahibi ve saklandığı yer, yıl sonu, ton: TCMB finansal tabloları, Tablo 3.4.2.1.1 (Faaliyet Raporu 2022, 2024, 2025). Yılda bir elle eklenir.
// [TCMB, Hazine, bankaların zorunlu karşılığı, bankaların mevduatı ve teminatı] × [Borsa İstanbul, İngiltere Merkez Bankası, TCMB kasası]; toplam = A11
const YER2={2021:[[348.739410,78.123482,34.015936],[44.326615,0,0],[102.035961,38.950131,0],[11.535107,0,0]],2022:[[368.428904,160.540787,34.015936],[50.110333,0,0],[103.450212,54.016306,0],[16.251501,0,0]],2023:[[381.966224,108.084060,34.015936],[50.110333,0,0],[66.319900,42.531602,0],[43.347921,0,0]],2024:[[363.099755,111.769886,34.015936],[61.077506,0,0],[61.140166,61.902183,0],[73.711999,0,0]],2025:[[382.926774,119.200980,34.015944],[45.280460,0,0],[65.504558,85.499869,0],[78.990655,0,0]]};
// Bankalardaki müşteri altını (kıymetli maden depo hesapları: gerçek kişi + tüzel kişi + yurt dışı yerleşik), mn $; Haziran 2024'ten
const MK=d=>{const x=['mk1','mk2','mk3'].map(k=>at(S(k),d));return x.includes(null)?null:x[0]+x[1]+x[2]};
// Müşteri altını, ton: tutar ÷ aynı Cuma'nın TCMB altın fiyatı (yoksa Londra); d'den önceki 6 gün içinde veri yoksa boş. i: tek kalem (0 gerçek kişi, 1 şirket, 2 yurt dışı yerleşik)
const MKT=(d,i)=>{for(let j=0;j<7;j++){const q=d-j*DAY,x=['mk1','mk2','mk3'].map(k=>data[k].get(q));if(x.some(v=>v==null))continue;const m=i==null?x[0]+x[1]+x[2]:x[i],p=tpx(q)??at(PS(),q);return p?[m/p*OZ,m/1000]:null}return null};
// Aylık (ay sonu): aylık vaziyet + Uluslararası Rezervler tablosu (K44 = swapla verilen altının piyasa değeri, K40 = geri ödenecek döviz, K10 = altın rezervinin değeri → TCMB'nin altın fiyatı)
function monthly(){if(CACHE.m)return CACHE.m;const ps=PS(),out=[];let p=null;
  for(const [k] of S('ma')){const d=me(k);if(d<Date.UTC(2021,0,31)||at(S('g16'),d)==null)continue;const u=UR.m.get(d)||{};
    const a=data.ma.get(k)/1e6,bk=((data.mz.get(k)||0)+(data.mb.get(k)||0)+(data.mt.get(k)||0))/1e6,k10=data.k10.get(k)??u.au,px=k10?k10/(a/OZ):at(ps,d);if(!px)continue;
    const al=gsum(ALIM,d)/px*OZ,g16=at(S('g16'),d)||0,k44=data.k44.get(k)??u.f,k40=data.k40.get(k)??u.e;let ab=null,dom=g16/px*OZ-al;
    if(al>0)ab=0;else if(k44!=null&&k40!=null){ab=Math.abs(k40)<1?0:p&&p.k40===k40&&p.ab>0?p.ab:Math.max(0,(k44-g16)/px*OZ);dom=k44/px*OZ-ab}
    const q=d<LB0?S('wa').filter(x=>x[0]>=k&&x[0]<=d).map(x=>[x[0],tpx(x[0])]).filter(x=>x[1]):ps.filter(x=>x[0]>=k&&x[0]<=d),r=own0({d,s:k,px,fpx:q.length?q.reduce((t,x)=>t+x[1],0)/q.length:px,a,bk,dom,ab,k40:al>0?0:k40,mon:true});
    flow(r,p);out.push(r);p=r}
  return CACHE.m=out}
function flow(r,p){r.prev=p;if(!p)return;r.fa=r.a-p.a;r.yu=r.win||!!p.win;const y=r.yu?0:r.yb-p.yb;r.fbank=r.bk-p.bk+y;r.fdom=-(r.dom-p.dom);r.fab=r.ab!=null&&p.ab!=null?-(r.ab-p.ab):null;r.fns=r.ns!=null&&p.ns!=null?p.ns-r.ns:0;r.ftr=r.E0!=null&&p.E0!=null?r.E0-p.E0-y-r.fns:null;r.funk=r.ftr==null?r.fa-r.fbank-r.fdom-r.fns:null}
const rowsM=()=>monthly().slice(1);
function rowsW(){if(CACHE.w)return CACHE.w;const ps=PS(),ga=(k,d)=>at(S(k),d)||0,MM=new Map(monthly().map(r=>[r.d,r]));
  // günlük swap akımının birikimli tonu (o günün $ değişimi ÷ o günün fiyatı): iki ay sonu tablosu arasında köprü için
  const CF=[];{let cum=0,pv=null;for(const [dd] of S('g16')){const q=at(ps,dd),v=ga('g16',dd)-gsum(ALIM,dd);if(pv!=null&&q)cum+=(v-pv)/q*OZ;pv=v;CF.push([dd,cum])}}
  // Yurt dışı swapın resmî gözlemleri: ay sonları + haftalık tablolar (II.3.e = geri ödenecek $). Ton: e = 0 ise 0; e bir önceki gözlemle aynıysa swap değişmemiştir, ton aynı; değiştiyse (f − g16) ÷ fiyat.
  const px$=d=>{const u=UR.w.get(d),c=at(S('c1'),d),a=at(S('wa'),d);return u&&u.au&&u.oz?u.au/u.oz:c&&a?c/(a/1e6/OZ):at(ps,d)};
  const AN=[];for(const [d,r] of MM)if(r.ab!=null)AN.push({d,k:r.k40||0,ab:r.ab});for(const [d,u] of UR.w)if(u.e!=null&&!MM.has(d))AN.push({d,k:u.e,f:u.f,x:u.x});AN.sort((a,b)=>a.d-b.d);
  AN.forEach((x,i)=>{if(x.ab!=null)return;const q=AN[i-1],n=AN.slice(i+1).find(y=>y.f==null&&y.ab!=null);x.ab=Math.abs(x.k)<1?0:q&&q.k===x.k&&q.ab>0?q.ab:n&&n.k===x.k?n.ab:x.x?Math.abs(x.k)/px$(x.d)*OZ:x.f!=null?Math.max(0,(x.f-ga('g16',x.d))/px$(x.d)*OZ):null});
  // İki gözlem arasındaki hafta: iki uçta da swap yoksa 0; geri ödenecek tutar aynıysa ton aynı; farklıysa hangi hafta değiştiği bilinmez
  const abAt=d=>{let q=null,n=null;for(const x of AN){if(x.d<=d)q=x;else{n=x;break}}if(q&&d-q.d<=0)return q.ab;if(n&&n.d-d<=2*DAY)return n.ab;return q&&n&&q.ab!=null&&q.k===n.k?q.ab:null};
  const out=[];let p=null;
  for(const d of [...data.wa.keys()].sort((a,b)=>a-b)){if(d<MINS.w)continue;const px=at(ps,d);if(px==null||at(S('g16'),d)==null)continue;const T=x=>x/px*OZ,al$=gsum(ALIM,d);
    // $ karşılığı 2025 öncesinde TCMB'nin altın fiyatıyla (LBMA tablosu 2025'te başlıyor; kullanıcı onayı 23.12.2026), ton hesabı değişmez
    const r={d,s:d-6*DAY,px:d<LB0?tpx(d)??px:px,a:data.wa.get(d)/1e6,bk:((data.wz.get(d)||0)+(data.wb.get(d)||0)+(data.wt.get(d)||0))/1e6};
    r.dg=domT(d);r.dom=T(ga('g16',d)-al$);r.ab=al$>0?0:null;
    const u=UR.w.get(d)||(me(d)-d<=2*DAY?UR.m.get(me(d)):null),e1=me(d),e0=ms0(d)-DAY,M0=MM.get(e0),M1=MM.get(e1);
    if(!al$){r.ab=abAt(d);const o=AN.filter(x=>x.d<=d).pop();if(r.ab!=null&&o)r.ue=o.k;if(u&&u.x)r.est='e'}
    if(u&&u.f!=null&&r.ab!=null&&!al$){
      // Kullanıcı onayı 20.12.2026 ("çevir"): swaptaki altın, TCMB Uluslararası Rezervler tablosundaki "geri alınacak altın"dan (II.3.f, piyasa değeri)
      //   toplam ton = f ÷ TCMB altın fiyatı (altın rezervinin değeri ÷ ons) × 31,1035. Bankalarla = toplam − yurt dışı.
      r.ue=u.e;r.dom=u.f/px$(d)*OZ-r.ab}
    else if(M0&&M1){
      // Haftalık tablo yoksa iki ay sonu tablosu arasında köprü: ileri = önceki ay sonu tonu + günlük akım, geri = bu ay sonu tonu − sonraki akım; ay sonuna uzaklıkla ağırlıklı
      const c=at(CF,d),c0=at(CF,e0),c1=at(CF,e1),w=(e1-d)/(e1-e0);if(c!=null&&c0!=null&&c1!=null)r.dom=w*(M0.dom+c-c0)+(1-w)*(M1.dom-(c1-c))}
    if(p)out.push(r);else out.first=r;p=r}
  // Haftalık tablosu bulunamayan haftalar (kullanıcı onayı 23.12.2026 "ekle ama kaynakları iyi araştır"): iki resmî gözlem arasındaki swap değişiminin haftası.
  //   1) O haftanın TCMB bülteninde "altın swapları kaynaklı net alacak" (n) varsa: (bankalarla + yurt dışı ton) × fiyat ÷ 31,1035 − |geri ödenecek $| iki durumdan hangisine yakınsa o (est 'b')
  //   2) Yoksa alım-satımların toplam büyüklüğünü en küçük yapan hafta (est 'e', sayfada tahmini). Katsayı ya da sabit yok.
  {const R=out.first?[out.first,...out]:out,B=r=>r.a-r.bk+r.dom;delete out.first;
    for(let i=1;i<AN.length;i++){const q=AN[i-1],n=AN[i];if(q.ab==null||n.ab==null)continue;const ix=[];R.forEach((r,j)=>{if(r.ab==null&&r.d>q.d&&r.d<n.d)ix.push(j)});if(!ix.length||!ix[0])continue;
      const nt=j=>UR.w.get(R[j].d)?.n,df$=(j,x)=>Math.abs((R[j].dom+x.ab)*px$(R[j].d)/OZ-Math.abs(x.k)-nt(j)),end=ix[ix.length-1]+1;let best=null;
      for(let k=0;k<=ix.length;k++){let c=0,pr=R[ix[0]-1].ab??q.ab;ix.forEach((j,m)=>{const x=m<k?q:n,o=m<k?n:q;if(nt(j)!=null&&df$(j,x)>df$(j,o))c+=1e4;c+=Math.abs(B(R[j])-B(R[j-1])+x.ab-pr);pr=x.ab});if(R[end])c+=Math.abs(B(R[end])-B(R[end-1])+(R[end].ab??n.ab)-pr);if(!best||c<best.c-1e-9)best={c,k}}
      ix.forEach((j,m)=>{const x=m<best.k?q:n,o=m<best.k?n:q;R[j].ab=x.ab;R[j].ue=x.k;R[j].est=nt(j)!=null&&df$(j,x)<=df$(j,o)?'b':'e'})}
    let z=null;for(const r of R){own0(r);flow(r,z);r.fe=r.est==='e'||!!(z&&z.est==='e');z=r}}
  return CACHE.w=out}
const full30=v=>v.length&&v[0].prev&&!v[0].prev.win&&!v[v.length-1].win&&v.some(r=>r.yu);
return {rowsW,full30,at,S};
};
