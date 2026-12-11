/*LOADER-START*/
// Artifact HMB sitesine bağlanamaz: veri build_artifact.py tarafından gömülür (CI çıktısı ya da seed) ve yeniden yayına kadar donar.
function status(t,err){const s=$('status');s.textContent=t;s.className='status'+(err?' err':'')}
function ensure(){}
const HMB=/*HMB-JSON*/null;
(()=>{if(!HMB){status('Veri gömülmemiş.',true);return}const P=x=>Date.UTC(+x.slice(0,4),+x.slice(5,7)-1,1);
  HMB.d.forEach((ym,i)=>{for(const k in HMB.v){const v=HMB.v[k][i];if(v!=null&&data[k])data[k].set(P(ym),v)}});derive();
  status('Kaynak dosya: '+(HMB.dosya||'HMB')+' · veri bu sayfa yayımlandığında gömüldü');setPreset('3')})();
/*LOADER-END*/
