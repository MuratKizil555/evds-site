// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
// Seriler "-" ile birleştirilip az sayıda istekte gelir (iş günü serileri 2 yıllık parçalarla, EVDS ~1000 gözlem sınırı); geçici hatada bir kez yinelenir, olmazsa "Tekrar dene" düğmesi çıkar.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null,first=true;
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
const KEY=new Map(Object.entries({...NS,...NX}).map(([k,c])=>[c.replace(/\./g,'_'),k]));
// Tablo başlığındaki seri adına göre okur; boş hücre atlanır. Dönüş: okunan değer sayısı
function load(p){let H=null,n=0;for(const s of strs(p))for(const line of s.split('\n')){if(line.trim()[0]!=='|')continue;const c=line.trim().split('|').slice(1,-1).map(z=>z.trim());
    if(c[0]==='Tarih'){H=c.map(z=>KEY.get(z));continue}const d=pdate(c[0]);if(d==null||!H)continue;
    for(let i=1;i<c.length;i++){const v=parseFloat(c[i]);if(H[i]&&c[i]!==''&&isFinite(v)){data[H[i]].set(d,v);n++}}}return n}
function ensure(){}
// TCMB haftalık Uluslararası Rezervler tablosu (EVDS'te yok) yayın anında gömülür (build_artifact.py; urdl.json ya da seed)
loadUR(/*URDL-JSON*/null);
// Hazine altın tahvili listesi (HMB Excel dosyaları; EVDS'te yok) yayın anında gömülür
loadTH(/*TAHVIL-JSON*/null);
const REQ=[],add=(ks,s,e)=>REQ.push({q:ks.map(k=>NS[k]||NX[k]).join('-'),s,e,ok:false,busy:true,tried:false,err:null,off:null});
{const t=today.getTime();let s=MINS.d;while(s<=t){const e=Math.min(Date.UTC(new Date(s).getUTCFullYear()+2,0,1)-864e5,t);add(['g6','g14','g16','g18','px'],s,e);add(['f5','f13','f15','f17','usd'],s,e);s=e+864e5}
  add(['wa','wz','wb','wt','hz','yb','ns','c1','c2','hz0','mk1','mk2','mk3'],Date.UTC(2020,11,1),t);add(['ma','mz','mb','mt','yba','nsa','hza','hz0a','mdn'],Date.UTC(2020,11,1),t);add(['k40','k44','k10'],Date.UTC(2020,11,1),t);
  add(['A02','A10','usd','swA','swS'],t-60*864e5,t)} // geçici hafta: yalnızca son 60 gün
const WHY={needs_reauth:'TCMB bağlantınızın oturumu dolmuş; Claude ayarlarındaki Bağlantılar bölümünden yeniden bağlanın.',server_not_connected:'TCMB bağlantısı hesabınızda bulunamadı; Claude ayarlarındaki Bağlantılar bölümünden ekleyin.',approval_required:'TCMB bağlantısını kullanmak için onayınız gerekiyor.',server_unavailable:'EVDS şu an yanıt vermiyor.',tool_error:'EVDS isteğe hata döndürdü.',bos:'EVDS boş yanıt döndürdü.'};
function done(){if(REQ.some(r=>r.busy)){status('EVDS\'ten yükleniyor… '+REQ.filter(r=>r.ok).length+'/'+REQ.length);return}
  if(REQ.some(r=>r.ok)){if(first){first=false;setTab(tab)}else render()}
  const bad=REQ.filter(r=>r.err);if(!bad.length){status('Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));return}
  status((WHY[bad[0].err]||'EVDS bağlantısında hata ('+bad[0].err+').')+(bad.length<REQ.length?' Verinin bir kısmı eksik. ':' '),true);
  const b=document.createElement('button');b.type='button';b.textContent='Tekrar dene';b.style.cssText='font:inherit;color:inherit;background:none;border:1px solid currentColor;border-radius:4px;padding:2px 10px;margin-left:6px;cursor:pointer';
  b.onclick=()=>{for(const r of bad){r.tried=false;ask(r)}};$('status').append(b)}
function fail(r,code,again,ms){if(again&&!r.tried){r.tried=true;setTimeout(()=>ask(r),(ms||1500)+Math.random()*1500);return}r.busy=false;r.err=code;done()}
function ask(r){if(r.off)r.off();r.off=null;r.busy=true;r.err=null;done();
  r.off=mcp.watchTool(SERVER,TOOL,{series_code:r.q,start_date:iso(r.s),end_date:iso(r.e),full_data:true},ev=>{
    if(ev.type==='data'){if(load(ev.result&&ev.result.payload)){r.ok=true;r.busy=false;r.err=null;done()}else fail(r,'bos',true)}
    else if(ev.type==='error'){const e=ev.error||{};fail(r,e.code||'bilinmiyor',e.retryable===true,e.retryAfterMs)}})}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  for(const r of REQ)ask(r)})();
