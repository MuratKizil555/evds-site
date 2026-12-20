// Claude artifact sürümünün veri yükleyicisi: altın swap stokları ve BİST ons fiyatı görüntüleyenin TCMB EVDS bağlantısından canlı.
// İş günü serileri 2 yıllık parçalarla (EVDS ~1000 gözlem sınırı), 2021'den.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;const pending=new Set();
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
function ensure(){}
let first=true;
// TCMB haftalık Uluslararası Rezervler tablosu (EVDS'te yok) yayın anında gömülür (build_artifact.py; urdl.json ya da seed)
loadUR(/*URDL-JSON*/null);
function watch(k,s,e){const tag=k+s;pending.add(tag);
  mcp.watchTool(SERVER,TOOL,{series_code:NS[k]||NX[k],start_date:iso(s),end_date:iso(e),full_data:true},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[k].set(d,v);pending.delete(tag);
      status(pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));
      if(first&&!pending.size){first=false;setTab(tab)}else if(!first)render()}
    else if(ev.type==='error'){pending.delete(tag);status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  const t=today.getTime();let s=MIN;while(s<=t){const e=Math.min(Date.UTC(new Date(s).getUTCFullYear()+2,0,1)-864e5,t);for(const k in NS)if(!MON.has(k))watch(k,s,e);s=e+864e5}
  for(const k of MON)watch(k,Date.UTC(2020,11,1),t);
  for(const k in NX)watch(k,t-60*864e5,t)})(); // geçici hafta: yalnızca son 60 gün
