// Claude artifact sürümünün veri yükleyicisi: görüntüleyenin TCMB EVDS bağlantısından canlı.
// Likidite köprüsü: iş günü serileri (APIFON3, A25, A18, A17, A02, A10, USD/TL, swap stokları, BİST altın) 2 yıllık parçalarla; önce son 2 yıl, eski tarih seçilince 2021'e kadar.
// Haftalık vaziyet altın kalemleri (wa, wz, wb, wt) 2020-12'den tek istekte.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null,loadedFrom=null;const pending=new Set();
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,+m[3]):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
let first=true;
function watch(k,s,e){const tag=k+s;pending.add(tag);
  mcp.watchTool(SERVER,TOOL,{series_code:NS[k],start_date:iso(s),end_date:iso(e),full_data:true},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[k].set(d,v);pending.delete(tag);
      status(pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));
      if(first&&!pending.size){first=false;setPreset(preset??'m3')}else if(!first)render()}
    else if(ev.type==='error'){pending.delete(tag);status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}
const D0=Date.UTC(2020,11,20);
function chunk(s,e){for(const k in NS)if(!WEEKLY.has(k))watch(k,Math.max(s,D0),e)}
function ensure(from){if(!mcp||loadedFrom==null)return;while(loadedFrom>from&&loadedFrom>D0){const e=loadedFrom-864e5;const s=new Date(loadedFrom);s.setUTCFullYear(s.getUTCFullYear()-2);const st=Math.max(s.getTime(),D0);chunk(st,e);loadedFrom=st}}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  const s=new Date(today);s.setUTCFullYear(s.getUTCFullYear()-2);chunk(s.getTime(),today.getTime());loadedFrom=s.getTime();
  for(const k of WEEKLY)watch(k,D0,today.getTime())})();
