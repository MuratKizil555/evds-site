// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
// Her düğmenin serileri ilk açılışta yüklenir. İş günü serileri 900 günlük parçalarla (EVDS ~1000 gözlem sınırı); depo piyasası aylık toplam olarak tek istekte.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;const asked={},pend={s:0,i:0,p:0},bad={};
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{1,2})(?:-(\d{2}))?$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,+(m[3]||1)):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
function say(){if(bad[mode])status('EVDS bağlantısında hata: '+bad[mode],true);else status(pend[mode]>0?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}))}
function watch(m,k,s,e,extra){let open=true;pend[m]++;const done=()=>{if(open){open=false;pend[m]--}};
  mcp.watchTool(SERVER,TOOL,{series_code:NS[k],start_date:iso(s),end_date:iso(e),full_data:true,...extra},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[k].set(d,v);done()}
    else if(ev.type==='error'){done();bad[m]=String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor')}else return;
    if(m!==mode)return;say();if(!pend[m]){if(preset)setPreset(preset);else render()}})}
function ensure(m){if(!mcp)return;if(!asked[m]){asked[m]=true;const M=MODES[m],end=M.end??today.getTime();
    for(const k of M.keys)if(m==='p')watch(m,k,M.min,end,{frequency:'5',aggregation:'sum'});else for(let s=M.min;s<=end;s+=900*DAY)watch(m,k,s,Math.min(end,s+899*DAY))}
  say()}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  ensure(mode)})();
