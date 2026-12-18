// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
let mcp=null;const pending=new Set();
// Haftalık gözlemler en yakın Cuma'ya oturtulur (kullanıcı 11.12.2026: başlangıç 28.08 seçilince sağ kutuda 22.08 görünüyordu — artifact'te haftalık tarih etiketleri Cuma'dan kayık geliyordu)
function snapFri(d){const w=new Date(d).getUTCDay();let k=5-w;if(k>3)k-=7;if(k<-3)k+=7;return d+k*864e5}
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function watch(key,s,e){
  const tag=key+iso(s);pending.add(tag);
  const inp={series_code:ALL[key],start_date:iso(s),end_date:iso(e),full_data:true};if(NS[key]){inp.frequency='3';inp.aggregation='last'}
  mcp.watchTool(SERVER,TOOL,inp,ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload,ALL[key]))data[key].set(snapFri(d),v);pending.delete(tag);
      if(preset!=null&&preset!==0&&range.to==null){}
      status(pending.size?'EVDS\'ten yükleniyor…':'Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));
      if(range.to==null){const a=curSeries();if(a.length)rStart();}else render()}
    else if(ev.type==='error'){pending.delete(tag);errors++;status('EVDS bağlantısında hata: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor')+'. Sayfayı yenileyin ya da TCMB bağlantınızı kontrol edin.',true)}
  });
}
function watchPx(s,e){const tag='px'+iso(s);pending.add(tag);
  mcp.watchTool(SERVER,TOOL,{series_code:'TP.ALTINPIYASA.KAP03',start_date:iso(s),end_date:iso(e),full_data:true},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsOf(ev.result&&ev.result.payload,'TP.ALTINPIYASA.KAP03'))px.set(d,v);pxArr=lbmaPx([...px.entries()].sort((a,b)=>a[0]-b[0]));pending.delete(tag);if(!pending.size)status('Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));renderPie()}
    else if(ev.type==='error'){pending.delete(tag);status('Altın fiyatı yüklenemedi: '+String((ev.error&&(ev.error.code||ev.error.message))||'bilinmiyor'),true)}})}
function ensure(from){
  if(!mcp||loadedFrom==null)return;
  while(loadedFrom>from&&loadedFrom>MIN.getTime()){const e=new Date(loadedFrom-864e5);const s=new Date(loadedFrom);s.setUTCFullYear(s.getUTCFullYear()-15);const st=s<MIN?MIN:s;for(const k in ALL)watch(k,st,e);loadedFrom=st.getTime()}
}
// Ayrıştırma verileri (13.12.2026): analitik bilanço ve swap stokları iş günü 2 yıllık parçalarla 2021'e; vaziyet altın kalemleri ve K44 tek istekte;
// TCMB haftalık uluslararası rezervler tablosu yayın anında gömülür (build_artifact.py)
loadUR(/*URDL-JSON*/null);
function pdD(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
function rowsD(p){const r=[];for(const s of strings(p))for(const line of s.split('\n')){const c=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(c.length<2)continue;const d=pdD(c[0]),n=parseFloat(c[c.length-1]);if(d!=null&&isFinite(n))r.push([d,n])}return r}
let detFrom=null;
function dWatch(k,s,e){const tag='d'+k+iso(s);pending.add(tag);
  mcp.watchTool(SERVER,TOOL,{series_code:DS[k],start_date:iso(s),end_date:iso(e),full_data:true},ev=>{
    if(ev.type==='data'){for(const [d,v] of rowsD(ev.result&&ev.result.payload))det[k].set(d,v);detVer++;pending.delete(tag);if(!pending.size)status('Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));renderPie()}
    else if(ev.type==='error'){pending.delete(tag)}})}
detEnsure=function(from){if(!mcp||detFrom==null)return;while(detFrom>from&&detFrom>DMIN){const e=new Date(detFrom-864e5);const s=new Date(detFrom);s.setUTCFullYear(s.getUTCFullYear()-2);const st=s.getTime()<DMIN?new Date(DMIN):s;for(const k in DS)if(!DW.has(k)&&!DM.has(k))dWatch(k,st,e);detFrom=st.getTime()}};
function detStart(){const s=new Date(today);s.setUTCFullYear(s.getUTCFullYear()-2);for(const k in DS)if(!DW.has(k)&&!DM.has(k))dWatch(k,s,today);detFrom=s.getTime();
  for(const k of DW)dWatch(k,new Date(Date.UTC(2020,11,1)),today);dWatch('k44',new Date(Date.UTC(2020,0,1)),today)}
(async()=>{
  status('EVDS bağlantısı kuruluyor…');
  try{mcp=await window.claude.use('mcp')}catch(e){mcp=null}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor; Claude içinde açıp TCMB bağlantısına izin verin.',true);return}
  const s=new Date(today);s.setUTCFullYear(s.getUTCFullYear()-15);
  for(const k in ALL)watch(k,s,today);loadedFrom=s.getTime();
  detStart();
  for(let y=2018;y<=today.getUTCFullYear();y+=3){const a=new Date(Date.UTC(y,6,1)),b=new Date(Date.UTC(y+3,5,30));watchPx(a,b>today?today:b)}
})();
