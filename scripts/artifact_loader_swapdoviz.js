// Claude artifact sürümünün veri yükleyicisi.
// EVDS (TCMB swap stokları, uluslararası rezervler tablosu) görüntüleyenin TCMB EVDS bağlantısından canlı çekilir.
// BDDK bülten verisi artifact'e yayın anında gömülür (artifact BDDK'ya bağlanamaz); build_artifact.py doldurur.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;const pending=new Set();
BD=/*BDDK-JSON*/null;
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
function rowsOf(p){const r=[];for(const s of strs(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdate(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
function ensure(){}
let first=true;
const bddkNote=()=>BD?' · BDDK verisi '+new Date(BD.updated).toLocaleDateString('tr-TR')+' tarihli (yayında gömülü)':'';
function watch(k,s,e,extra){const tag=k+s;pending.add(tag);
  mcp.watchTool(SERVER,TOOL,{series_code:NS[k],start_date:iso(s),end_date:iso(e),full_data:true,...(extra||{})},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload))data[k].set(d,v);pending.delete(tag);
      status((pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}))+bddkNote());
      if(first&&!pending.size){first=false;setTab(tab)}else if(!first)render()}
    else if(ev.type==='error'){pending.delete(tag);status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('TCMB verileri sizin EVDS bağlantınızla çekilir; bağlantı bu görünümde kullanılamıyor. BDDK sekmeleri çalışır.'+bddkNote(),true);setTab('m');return}
  // İş günü swap stokları: EVDS ~1000 gözlem sınırı → 2 yıllık parçalar (2021'den)
  const t=today.getTime();let s=MINS.d;while(s<=t){const e=Math.min(Date.UTC(new Date(s).getUTCFullYear()+2,0,1)-864e5,t);watch('swA',s,e);watch('swS',s,e);s=e+864e5}
  watch('rk',MINS.d,t);watch('swAm',MINS.d,t,{frequency:'5',aggregation:'last'});
  // Carry trade (16.12.2026): TCMB TL uzlaşmalı vadeli satış stoku (iş günü, 2 yıllık parçalar), firmaların türevleri (aylık), yabancıların DİBS/ters repo/ÖST (haftalık)
  s=MINS.d;while(s<=t){const e=Math.min(Date.UTC(new Date(s).getUTCFullYear()+2,0,1)-864e5,t);watch('uz',s,e);watch('g14',s,e);watch('g16',s,e);watch('g18',s,e);s=e+864e5}
  const s0=Date.UTC(2020,0,1);for(const k of ['fva','fvy','di','rp','os','te','n8','n9','n10','n12','kv','uv'])watch(k,s0,t);
  // 19.12.2026: TL mevduat (yurt dışı yerleşikler / bankalar, haftalık, 2024-06'dan) ve USD/TL (haftalık son değer)
  const s1=Date.UTC(2024,5,1);watch('dm',s1,t);watch('db',s1,t);watch('usd',s0,t,{frequency:'3',aggregation:'last'})})();
