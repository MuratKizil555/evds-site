// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
// Her düğmenin serileri ilk açıldığında istenir. EVDS ~1000 gözlem sınırı: haftalık iki parça (2002–2015, 2016–bugün),
// aylık tek parça, günlük (reeskont/avans) 900 günlük parçalar; eski parçalar yalnızca o tarihler seçilince gelir.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;const G={};
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{1,2})(?:-(\d{1,2}))?$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,+(m[3]||1)):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
function show(g){if(g!==grp)return;const q=G[g];if(q.err)status('EVDS bağlantısında hata: '+q.err,true);
  else status(q.pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}))}
function watch(g,s,e){const q=G[g];for(const [c] of GROUPS[g].ser){const tag=c+s;q.pending.add(tag);
  mcp.watchTool(SERVER,TOOL,{series_code:c,start_date:iso(s),end_date:iso(e),full_data:true},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[c].set(d,v);q.pending.delete(tag)}
    else if(ev.type==='error'){q.pending.delete(tag);q.err=String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor')}
    else return;
    show(g);if(q.pending.size)return;const f=q.first;q.first=false;if(g!==grp)return;if(f&&preset)setPreset(preset);else render()})}}
ensure=from=>{if(!mcp)return;const g=grp,f=GROUPS[g].f,lo=gmin(),end=today.getTime();
  if(!G[g]){G[g]={pending:new Set(),first:true,err:null,from:end+864e5};
    if(!f){watch(g,lo,Date.UTC(2015,11,31));watch(g,Date.UTC(2016,0,1),end)}else if(f==='m')watch(g,lo,end)}
  if(f==='d'){const q=G[g];while(q.from>from&&q.from>lo){const e=q.from-864e5,s=Math.max(lo,e-899*864e5);watch(g,s,e);q.from=s}}
  show(g)};
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  setPreset(preset??'ytd')})();
