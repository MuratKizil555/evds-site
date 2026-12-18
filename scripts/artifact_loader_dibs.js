// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
// DİBS yazılı değer, haftalık Cuma, 11.09.2020'den (tek istekte ~330 gözlem).
const SERVER='TCMB MCP',TOOL='get_series_data';const pending=new Set();let first=true;
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,+m[3]):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
(async()=>{status('EVDS bağlantısı kuruluyor…');let mcp=null;try{mcp=await window.claude.use('mcp')}catch(e){}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  for(const c in NS){pending.add(c);
    mcp.watchTool(SERVER,TOOL,{series_code:c,start_date:iso(MIN),end_date:iso(today),full_data:true},ev=>{
      if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[c].set(d,v);pending.delete(c);
        status(pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));
        if(first&&!pending.size){first=false;setPreset(preset??'ytd')}else if(!first)render()}
      else if(ev.type==='error'){pending.delete(c);status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}})();
// USD/TRY (TCMB döviz alış, iş günü) — DİBS değişimlerinin dolar karşılığı için, 2 yıllık parçalarla 2020-08'den
(async()=>{let mcp=null;try{mcp=await window.claude.use('mcp')}catch(e){}if(!mcp)return;
  const y0=2020,y1=today.getUTCFullYear();for(let y=y0;y<=y1;y+=2){const a=y===y0?'2020-08-01':y+'-01-01',b=Math.min(y+1,y1)+'-12-31';
    mcp.watchTool(SERVER,TOOL,{series_code:'TP.DK.USD.A.YTL',start_date:a,end_date:b,full_data:true},ev=>{if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))KUR.set(d,v);KS=null;if(!first)render()}})}})();
