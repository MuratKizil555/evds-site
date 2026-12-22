// Claude artifact sürümünün veri yükleyicisi (Giriş): 24 seri frekansına göre 3 istekte canlı gelir (iş günü, hafta, ay).
// LBMA altın fiyatı, TCMB haftalık rezerv tablosu ve HMB verisi build_artifact.py tarafından gömülür, artifact güncellenene kadar donar.
// Geçici hatada istek bir kez kendiliğinden yinelenir; olmazsa nedeni ve "Tekrar dene" düğmesi çıkar, gelen veriyle sayfa çizilir.
const SERVER='TCMB MCP',TOOL='get_series_data';let mcp=null;
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
const KEY=Object.fromEntries(Object.entries(NS).map(([k,c])=>[c,k]));
function load(p){let H=null,n=0;for(const s of strs(p))for(const line of s.split('\n')){if(line.trim()[0]!=='|')continue;const c=line.trim().split('|').slice(1,-1).map(z=>z.trim());
    if(c[0]==='Tarih'){H=c.map(z=>KEY[z.replace(/\\/g,'').replace(/_/g,'.')]);continue}const d=pdate(c[0]);if(d==null||!H)continue;
    for(let i=1;i<c.length;i++){const v=parseFloat(c[i]);if(H[i]&&c[i]!==''&&isFinite(v)){data[H[i]].set(d,v);n++}}}return n}
const back=(y,m)=>{const d=new Date(today);return iso(Date.UTC(d.getUTCFullYear()-y,d.getUTCMonth()-m,1))};
const REQ=[[['A02','A10','usd','swA','swS','px','N','R'],back(0,7)],[['wa','wz','wb','wt','tot','m7','m8','yp','yd','mf','kf','kt'],back(1,1)],[['rk','cpi','ca','ks'],back(3,2)]].map(([g,s])=>({q:g.map(k=>NS[k]).join('-'),s,ok:false,busy:false,tried:false,err:null,off:null}));
const WHY={needs_reauth:'TCMB bağlantınızın oturumu dolmuş; Claude ayarlarındaki Bağlantılar bölümünden yeniden bağlanın.',server_not_connected:'TCMB bağlantısı hesabınızda bulunamadı; Claude ayarlarındaki Bağlantılar bölümünden ekleyin.',selection_required:'Aynı adla birden fazla TCMB bağlantısı var; kullanılacak olanı seçin.',not_in_manifest:'Bu sayfanın TCMB bağlantısını kullanmasına izin verilmemiş.',approval_required:'TCMB bağlantısını kullanmak için onayınız gerekiyor.',blocked_by_policy:'TCMB bağlantısı kuruluş ayarlarınızca engellenmiş.',server_unavailable:'EVDS şu an yanıt vermiyor.',tool_error:'EVDS isteğe hata döndürdü.',bos:'EVDS boş yanıt döndürdü.'};
function done(){if(REQ.some(r=>r.ok))render(!REQ.some(r=>r.busy||r.err));
  if(REQ.some(r=>r.busy)){status('EVDS\'ten yükleniyor… '+REQ.filter(r=>r.ok).length+'/'+REQ.length);return}
  const bad=REQ.filter(r=>r.err);
  if(!bad.length){status('Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));return}
  status((WHY[bad[0].err]||'EVDS bağlantısında hata ('+bad[0].err+').')+(REQ.some(r=>r.ok)?' Verinin bir kısmı eksik ya da eski. ':' '),true);
  const b=document.createElement('button');b.type='button';b.textContent='Tekrar dene';b.style.cssText='font:inherit;color:inherit;background:none;border:1px solid currentColor;border-radius:4px;padding:2px 10px;margin-left:6px;cursor:pointer';
  b.onclick=()=>{for(const r of bad){r.tried=false;ask(r)}};$('status').append(b)}
function fail(r,code,again,ms){if(again&&!r.tried){r.tried=true;setTimeout(()=>ask(r),(ms||1500)+Math.random()*1500);return}r.busy=false;r.err=code;done()}
function ask(r){if(r.off)r.off();r.off=null;r.busy=true;r.err=null;
  r.off=mcp.watchTool(SERVER,TOOL,{series_code:r.q,start_date:r.s,end_date:iso(today),full_data:true},ev=>{
    if(ev.type==='data'){if(load(ev.result&&ev.result.payload)){r.ok=true;r.busy=false;r.err=null;done()}else fail(r,'bos',true)}
    else if(ev.type==='error'){const e=ev.error||{};fail(r,e.code||'bilinmiyor',e.retryable===true,e.retryAfterMs)}})}
loadURW(/*URDL-JSON*/null);
{const H=/*HMB-JSON*/null;if(H)H.d.forEach((m,i)=>{const v=H.v.nd[i];if(v!=null)data.nd.set(Date.UTC(+m.slice(0,4),+m.slice(5,7)-1,1),v)})}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){}
  if(!mcp){render(false);status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  for(const r of REQ)r.busy=true;status('EVDS\'ten yükleniyor…');for(const r of REQ)ask(r)})();
