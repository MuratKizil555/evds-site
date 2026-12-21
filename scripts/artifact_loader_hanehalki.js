// Claude artifact sürümünün veri yükleyicisi: hanehalkı finansal varlıkları (EVDS Finansal Hesaplar, S.14, üç aylık, 2010'dan) ve yurt dışı portföyü (TP.PYASENS.K8/K15, 2001'den) ile akım tablosu (TP.FINHESTNKS62014, net alım ve değer etkisi için) — 22 seri, her biri tek istekte, görüntüleyenin TCMB EVDS bağlantısından canlı.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;const pending=new Set();
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
// Çeyrek tarihi "2026-Q2" → çeyreğin son günü; gün/ay biçimleri de çeyrek sonuna oturtulur
function qEnd(y,m0){return Date.UTC(y,(Math.floor(m0/3)+1)*3,0)}
function pdate(s){let m=/^(\d{4})-Q([1-4])$/.exec(s);if(m)return Date.UTC(+m[1],+m[2]*3,0);m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return qEnd(+m[3],+m[2]-1);m=/^(\d{4})-(\d{1,2})(?:-\d{2})?$/.exec(s);return m?qEnd(+m[1],+m[2]-1):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
function ensure(){}
let first=true;
// BDDK haftalık bülten verisi artifact'e gömülür (build_artifact.py; artifact BDDK'ya bağlanamaz, yeniden yayına kadar donar)
setBorc(/*BORC-JSON*/null);
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  for(const k in NS){pending.add(k);
    mcp.watchTool(SERVER,TOOL,{series_code:NS[k],start_date:'2001-10-01',end_date:iso(today.getTime()),full_data:true},ev=>{
      if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[k].set(d,v);pending.delete(k);
        status(pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));
        if(first&&!pending.size){first=false;setPreset(preset??'5')}else if(!first)render()}
      else if(ev.type==='error'){pending.delete(k);status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}})();
