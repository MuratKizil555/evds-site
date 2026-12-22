// Claude artifact sürümünün veri yükleyicisi: taşıt ve konut kredileri (EVDS aylık banka kredileri + haftalık banka ve finansman şirketi toplamları) — 10 seri, 2024 Haziran'dan, görüntüleyenin TCMB EVDS bağlantısından canlı.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;const pending=new Set();
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
// "2026-10" → ayın son günü; "11-12-2026" → gün
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2],0):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=/^-?\d+(\.\d+)?$/.test(c[c.length-1])?+c[c.length-1]:NaN;if(d!=null&&isFinite(n))r.push([d,n])}return r}
let first=true;
(async()=>{render();status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  for(const k in NS){pending.add(k);
    mcp.watchTool(SERVER,TOOL,{series_code:NS[k],start_date:'2024-06-01',end_date:new Date().toISOString().slice(0,10),full_data:true},ev=>{
      if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[k].set(d,v);pending.delete(k);
        status(pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));
        if(!pending.size){if(first){first=false;ready()}else{build();render()}}}
      else if(ev.type==='error'){pending.delete(k);status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}})();
