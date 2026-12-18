// LBMA Gold Price AM (Londra 10:30 ihalesi, $/ons) — TCMB altını analitik bilançoda ve rezervde
// aynı günün LBMA AM fiyatıyla değerler (18.12.2026 testi: TP.AB.C1 ÷ ons = LBMA AM, medyan fark %0,00;
// günlük ΔNR ~ Q·ΔAM katsayı 1,04). Kullanıcı onayı 18.12.2026: altın fiyat etkisinde BİST yerine LBMA AM.
// lbmaPx(arr): arr = [[ms, BİST $/ons], ...] (sıralı). Dönüş: LBMA AM olan günlerde AM;
//   ilk LBMA gününden önce ve son LBMA gününden sonra BİST değişimiyle zincirlenmiş fiyat (seviye kırılmaz).
//   LBMA ihalesi olmayan günlerde (İngiltere tatili) önceki AM taşınır → o gün fiyat etkisi 0 (TCMB de öyle).
var LBMA=/*LBMA-JSON*/null;var LBMA_FIRST=null,LBMA_LAST=null;
function lbmaPx(arr){
  if(!LBMA||!LBMA.am||!arr)return arr;
  const am=Object.entries(LBMA.am).map(([d,v])=>[Date.parse(d+'T00:00:00Z'),+v]).filter(x=>isFinite(x[0])&&x[1]>0).sort((a,b)=>a[0]-b[0]);
  if(!am.length)return arr;
  const f=am[0],l=am[am.length-1];LBMA_FIRST=f[0];LBMA_LAST=l[0];
  const at=t=>{let lo=0,hi=arr.length-1,a=null;while(lo<=hi){const m=(lo+hi)>>1;if(arr[m][0]<=t){a=arr[m][1];lo=m+1}else hi=m-1}return a};
  const bf=at(f[0])||(arr.find(x=>x[0]>=f[0])||[0,null])[1],bl=at(l[0]);
  const out=[];
  if(bf)for(const x of arr)if(x[0]<f[0])out.push([x[0],x[1]*f[1]/bf]);
  for(const x of am)out.push(x);
  if(bl)for(const x of arr)if(x[0]>l[0])out.push([x[0],x[1]*l[1]/bl]);
  return out;
}
