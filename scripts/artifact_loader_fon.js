// Fon › Vergi: fon listesi (KAP) gömülü; satış günü kuru görüntüleyenin TCMB EVDS bağlantısından.
const mcpP=(async()=>{try{return await window.claude.use('mcp')}catch(e){return null}})();
function strs(x,o=[]){if(typeof x==='string')o.push(x);else if(Array.isArray(x))x.forEach(y=>strs(y,o));else if(x&&typeof x==='object')Object.values(x).forEach(y=>strs(y,o));return o}
async function getKur(c,t){const mcp=await mcpP;if(!mcp)return null;return new Promise(ok=>{const to=setTimeout(()=>ok(null),15000),fin=v=>{clearTimeout(to);ok(v)};
  mcp.watchTool('TCMB MCP','get_series_data',{series_code:'TP.DK.'+c+'.A.YTL',start_date:iso(t-10*DAY),end_date:iso(t),full_data:true},ev=>{
    if(ev.type==='error')return fin(null);if(ev.type!=='data')return;let b=null;
    for(const s of strs(ev.result&&ev.result.payload))for(const line of s.split('\n')){const k=line.split('|').map(z=>z.trim()).filter(z=>z!=='');if(k.length<2)continue;let m=/^(\d{2})-(\d{2})-(\d{4})$/.exec(k[0]),d=m?U(+m[3],+m[2],+m[1]):pd(k[0].slice(0,10));const n=parseFloat(k[k.length-1]);if(isFinite(d)&&isFinite(n)&&d<=t&&(!b||d>b[0]))b=[d,n]}
    fin(b)})})}
setFunds(/*KAP-JSON*/{});
