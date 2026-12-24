// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
// Seriler "-" ile birleştirilip az sayıda istekte gelir (EVDS ~1000 gözlem sınırı: haftalık 15, iş günü 2 yıllık parçalar); geçici hatada bir kez yinelenir, olmazsa "Tekrar dene" düğmesi çıkar.
let mcp=null,first=true;
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
// Haftalık gözlemler en yakın Cuma'ya oturtulur (kullanıcı 11.12.2026: başlangıç 28.08 seçilince sağ kutuda 22.08 görünüyordu)
function snapFri(d){const w=new Date(d).getUTCDay();let k=5-w;if(k>3)k-=7;if(k<-3)k+=7;return d+k*864e5}
function pdD(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
const WK=['wa','wz','wb','wt','yb','ns'],MK_=['ma','mz','mb','mt','yba','nsa'],MR=['k10','k40','k44'],CODE={...S,...DS,px:'TP.ALTINPIYASA.KAP03'};
const KEY=new Map(Object.entries(CODE).map(([k,c])=>[c.replace(/\./g,'_'),k])),dest=k=>k==='px'?px:S[k]?data[k]:det[k],snap=new Set([...Object.keys(S),...WK]);
// Tablo başlığındaki seri adına göre okur; boş hücre atlanır. Dönüş: okunan değer sayısı
function load(p){let H=null,n=0;for(const s of strings(p))for(const line of s.split('\n')){if(line.trim()[0]!=='|')continue;const c=line.trim().split('|').slice(1,-1).map(z=>z.trim());
    if(c[0]==='Tarih'){H=c.map(z=>KEY.get(z));continue}const d=pdD(c[0]);if(d==null||!H)continue;
    for(let i=1;i<c.length;i++){const v=parseFloat(c[i]);if(H[i]&&c[i]!==''&&isFinite(v)){dest(H[i]).set(snap.has(H[i])?snapFri(d):d,v);n++}}}return n}
// TCMB haftalık Uluslararası Rezervler tablosu (EVDS'te yok) yayın anında gömülür (build_artifact.py)
loadUR(/*URDL-JSON*/null);
const REQ=[],add=(ks,s,e)=>{const r={q:ks.map(k=>CODE[k]).join('-'),s:new Date(s),e:new Date(e),ok:false,busy:true,tried:false,err:null,off:null};REQ.push(r);return r};
const W0=Date.UTC(today.getUTCFullYear()-15,0,1);
{const t=today.getTime();add([...Object.keys(S),...WK],W0,t);add(MK_,Date.UTC(2020,11,1),t);add(MR,Date.UTC(2020,11,1),t);
  let s=DMIN;while(s<=t){const e=Math.min(Date.UTC(new Date(s).getUTCFullYear()+2,0,1)-864e5,t);add(['g6','g14','g16','g18','px'],s,e);add(['A02','A10','usd','swA','swS'],s,e);s=e+864e5}}
// 2011 öncesi haftalık rezerv yalnızca eski tarih seçilince gelir
let old=false;function ensure(from){if(!mcp||old||from>=W0)return;old=true;let e=W0-864e5;while(e>MIN.getTime()){const s=Math.max(MIN.getTime(),Date.UTC(new Date(e).getUTCFullYear()-14,0,1));const r=add(Object.keys(S),s,e);r.old=true;ask(r);e=s-864e5}}
const WHY={needs_reauth:'TCMB bağlantınızın oturumu dolmuş; Claude ayarlarındaki Bağlantılar bölümünden yeniden bağlanın.',server_not_connected:'TCMB bağlantısı hesabınızda bulunamadı; Claude ayarlarındaki Bağlantılar bölümünden ekleyin.',approval_required:'TCMB bağlantısını kullanmak için onayınız gerekiyor.',server_unavailable:'EVDS şu an yanıt vermiyor.',tool_error:'EVDS isteğe hata döndürdü.',bos:'EVDS boş yanıt döndürdü.'};
function done(){pxArr=lbmaPx([...px.entries()].sort((a,b)=>a[0]-b[0]));detVer++;
  if(REQ[0].ok){if(first){first=false;rStart()}else render()}
  if(REQ.some(r=>r.busy)){status('EVDS\'ten yükleniyor… '+REQ.filter(r=>r.ok).length+'/'+REQ.length);return}
  const bad=REQ.filter(r=>r.err);if(!bad.length){status('Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));return}
  status((WHY[bad[0].err]||'EVDS bağlantısında hata ('+bad[0].err+').')+(bad.length<REQ.length?' Verinin bir kısmı eksik. ':' '),true);
  const b=document.createElement('button');b.type='button';b.textContent='Tekrar dene';b.style.cssText='font:inherit;color:inherit;background:none;border:1px solid currentColor;border-radius:4px;padding:2px 10px;margin-left:6px;cursor:pointer';
  b.onclick=()=>{for(const r of bad){r.tried=false;ask(r)}};$('status').append(b)}
function fail(r,code,again,ms){if(again&&!r.tried){r.tried=true;setTimeout(()=>ask(r),(ms||1500)+Math.random()*1500);return}r.busy=false;r.err=code;done()}
function ask(r){if(r.off)r.off();r.off=null;r.busy=true;r.err=null;status('EVDS\'ten yükleniyor… '+REQ.filter(x=>x.ok).length+'/'+REQ.length);
  r.off=mcp.watchTool(SERVER,TOOL,{series_code:r.q,start_date:iso(r.s),end_date:iso(r.e),full_data:true},ev=>{
    if(ev.type==='data'){if(load(ev.result&&ev.result.payload)||r.old){r.ok=true;r.busy=false;r.err=null;done()}else fail(r,'bos',true)}
    else if(ev.type==='error'){const e=ev.error||{};fail(r,e.code||'bilinmiyor',e.retryable===true,e.retryAfterMs)}})}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor; Claude içinde açıp TCMB bağlantısına izin verin.',true);return}
  for(const r of [...REQ])ask(r)})();
