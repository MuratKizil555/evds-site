// Claude artifact sürümünün veri yükleyicisi: veriyi görüntüleyenin TCMB EVDS bağlantısından canlı çeker.
// 33 haftalık seri (Eylül 2020'den) "-" ile birleştirilip 4 istekte gelir (25.12.2026; önce 33 ayrı istekti, bir kısmı gelmeyince Stok boş kalıyordu).
// Geçici hatada istek kendiliğinden bir kez yinelenir; yine olmazsa "Tekrar dene" düğmesi çıkar, gelen veriyle sayfa çizilir.
const SERVER='TCMB MCP',TOOL='get_series_data';let first=true;
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function pdate(s){let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(s);if(m)return Date.UTC(+m[3],+m[2]-1,+m[1]);m=/^(\d{4})-(\d{2})-(\d{2})/.exec(s);if(m)return Date.UTC(+m[1],+m[2]-1,+m[3]);m=/^(\d{4})-(\d{1,2})$/.exec(s);return m?Date.UTC(+m[1],+m[2]-1,1):null}
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
// Tablo başlığındaki seri adına göre okur (TP_KKHARTUT_KT1 → TP.KKHARTUT.KT1); boş hücre atlanır. Dönüş: okunan değer sayısı
function load(p){let H=null,n=0;for(const s of strs(p))for(const line of s.split('\n')){if(line.trim()[0]!=='|')continue;const c=line.trim().split('|').slice(1,-1).map(z=>z.trim());
    if(c[0]==='Tarih'){H=c.map(z=>z.replace(/_/g,'.'));continue}const d=pdate(c[0]);if(d==null||!H)continue;
    for(let i=1;i<c.length;i++){const v=parseFloat(c[i]);if(data[H[i]]&&c[i]!==''&&isFinite(v)){data[H[i]].set(d,v);n++}}}return n}
// Her görünümün serileri ayrı istekte: haftalık değişim, stok, pay (2 istek; tanım en çok 245 karakter)
const GRP=[];for(const m of['c','s','p']){let g=[];for(const c of new Set(Object.values(IT).flatMap(x=>x[m]?x[m].flat(3):[]))){if(g.length&&[...g,c].join('-').length>245){GRP.push(g);g=[]}g.push(c)}GRP.push(g)}
const REQ=GRP.map(g=>({q:g.join('-'),ok:false,busy:false,tried:false,err:null,off:null}));
const WHY={needs_reauth:'TCMB bağlantınızın oturumu dolmuş; Claude ayarlarındaki Bağlantılar bölümünden yeniden bağlanın.',server_not_connected:'TCMB bağlantısı hesabınızda bulunamadı; Claude ayarlarındaki Bağlantılar bölümünden ekleyin.',selection_required:'Aynı adla birden fazla TCMB bağlantısı var; kullanılacak olanı seçin.',not_in_manifest:'Bu sayfanın TCMB bağlantısını kullanmasına izin verilmemiş.',approval_required:'TCMB bağlantısını kullanmak için onayınız gerekiyor.',blocked_by_policy:'TCMB bağlantısı kuruluş ayarlarınızca engellenmiş.',server_unavailable:'EVDS şu an yanıt vermiyor.',tool_error:'EVDS isteğe hata döndürdü.',bos:'EVDS boş yanıt döndürdü.'};
const DENY=['needs_reauth','server_not_connected','selection_required','not_in_manifest','approval_required','blocked_by_policy'];
let mcp=null;
function done(){memo={};if(REQ.some(r=>r.busy)){status('EVDS\'ten yükleniyor… '+REQ.filter(r=>r.ok).length+'/'+REQ.length);return}
  if(REQ[0].ok){if(first){first=false;setPreset(preset??'ytd')}else render()}
  const bad=REQ.filter(r=>r.err);
  if(!bad.length){status('Canlı EVDS verisi · güncellendi '+new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}));return}
  const all=bad.every(r=>!r.ok)&&bad.length===REQ.length;
  status((WHY[bad[0].err]||'EVDS bağlantısında hata ('+bad[0].err+').')+(all?' ':' Verinin bir kısmı eksik ya da eski. '),true);
  const b=document.createElement('button');b.type='button';b.textContent='Tekrar dene';b.style.cssText='font:inherit;color:inherit;background:none;border:1px solid currentColor;border-radius:4px;padding:2px 10px;margin-left:6px;cursor:pointer';
  b.onclick=()=>{for(const r of bad){r.tried=false;ask(r)}};$('status').append(b)}
function fail(r,code,again,ms){if(again&&!r.tried){r.tried=true;setTimeout(()=>ask(r),(ms||1500)+Math.random()*1500);return}
  r.busy=false;r.err=code;if(DENY.includes(code))r.ok=false;done()}
function ask(r){if(r.off)r.off();r.off=null;r.busy=true;r.err=null;done();
  r.off=mcp.watchTool(SERVER,TOOL,{series_code:r.q,start_date:iso(MIN),end_date:iso(today),full_data:true},ev=>{
    if(ev.type==='data'){if(load(ev.result&&ev.result.payload)){r.ok=true;r.busy=false;r.err=null;done()}else fail(r,'bos',true)}
    else if(ev.type==='error'){const e=ev.error||{};fail(r,e.code||'bilinmiyor',e.retryable===true,e.retryAfterMs)}})}
(async()=>{status('EVDS bağlantısı kuruluyor…');try{mcp=await window.claude.use('mcp')}catch(e){}
  if(!mcp){status('Bu sayfa verileri sizin TCMB EVDS bağlantınızla çeker. Bağlantı bu görünümde kullanılamıyor.',true);return}
  for(const r of REQ)r.busy=true;for(const r of REQ)ask(r)})();
