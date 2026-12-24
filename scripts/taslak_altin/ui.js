const D=d=>df.format(new Date(d)),n1=x=>nf1.format(x).replace('-','−'),n2=x=>nf2.format(x).replace('-','−'),n0=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:0});
const DM=(d,o)=>new Date(d).toLocaleDateString('tr-TR',{timeZone:'UTC',...(o||{day:'numeric',month:'long'})});
const sg=(x,f=n1)=>Math.abs(x)<.05?'0,0':(x>0?'+':'−')+f(Math.abs(x)),cc=x=>Math.abs(x)<.05?'fl':x>0?'up':'dn';
const addM=(d,n)=>{const t=new Date(d),l=new Date(Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+n+1,0)).getUTCDate();return Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+n,Math.min(t.getUTCDate(),l))};
function yurt(B){const T=[...UR.w,...UR.m].filter(([d,u])=>d<=B.d&&u.e!=null).sort((a,b)=>b[0]-a[0]);if(!T.length||!T[0][1].e)return null;const BK=[['e1',0,1],['e2',1,3],['e3',3,12]],e=T[0][1].e;let lo=B.d,hi=Infinity;for(const [d,u] of T){if(u.e!==e)break;const k=BK.filter(z=>u[z[0]]);if(k.length!==1)break;lo=Math.max(lo,addM(d,k[0][1]));hi=Math.min(hi,addM(d,k[0][2]))}return {lo,hi,$:Math.abs(e)/1000}}
const T=(x,y,t,o={})=>`<text x="${x}" y="${y}" font-size="${o.s||13}" font-weight="${o.w||400}" fill="${o.c||'var(--ink)'}" text-anchor="${o.a||'start'}">${t}</text>`;
const col=x=>Math.abs(x)<.05?'var(--mut)':x>0?'var(--up)':'var(--red)';
function setTab(){CACHE={};const all=rowsW(),L=all[all.length-1],y0=Date.UTC(new Date(L.d).getUTCFullYear(),0,1),v=all.filter(r=>(Math.min(r.d,L.d)-Math.max(r.s,y0))/864e5+1>=4);map(v);seyir(v);ozet(v);gunluk();takvim(L);tablo();yer()}
// 1 · Altın bugün: tek şerit. Üst köşeli ayraç = TCMB ve Hazine'ye ait, alt ayraç = TCMB'de duran; kesişimleri net altın stoku
function map(v){const A=v[0].prev,B=v[v.length-1],s=$('m'),W=s.clientWidth,f=r=>({out:Math.max(0,r.dom),abr:r.ab,net:r.a-r.bank,bk:r.bank,E:r.E,a:r.a}),a=f(A),b=f(B),t=b.out+b.abr+b.net+b.bk,g=3,k=(W-3*g)/t;
  $('mh').textContent=`${D(B.d)} · ton · küçük rakamlar ${D(A.d)} tarihinden beri değişim`;
  const x1=0,x2=x1+b.out*k+g,x3=x2+b.abr*k+g,x4=x3+b.net*k+g,y=92,h=104;let o='';
  const br=(p,q,yy,dir)=>`<path d="M${p+1} ${yy+dir*12}V${yy}H${q-1}V${yy+dir*12}" fill="none" stroke="var(--ink)" stroke-width="1.5"/>`;
  o+=T(0,30,'TCMB ve Hazine altını',{s:15,w:600})+T(0,66,n1(b.E),{s:36,w:800})+T(106,66,sg(b.E-a.E),{s:19,w:700,c:col(b.E-a.E)})+T(174,66,'alım-satım',{s:13,c:'var(--mut)'})+br(0,x4-g,78,1);
  o+=`<rect x="${x1}" y="${y}" width="${b.out*k}" height="${h}" fill="var(--gi)"/><rect x="${x2}" y="${y}" width="${b.abr*k}" height="${h}" fill="var(--ab)"/><rect x="${x3}" y="${y}" width="${b.net*k}" height="${h}" fill="var(--go)"/><rect x="${x4}" y="${y}" width="${b.bk*k}" height="${h}" fill="var(--bk)"/>`;
  o+=T(x3+18,y+30,'Net altın stoku',{s:16,w:700,c:'#1a1200'})+T(x3+18,y+76,n1(b.net),{s:46,w:800,c:'#1a1200'})+T(x3+158,y+76,sg(b.net-a.net),{s:20,w:700,c:'#1a1200'});
  o+=T(x4+18,y+30,'Bankalara ait',{s:16,w:700,c:'#fff'})+T(x4+18,y+76,n1(b.bk),{s:46,w:800,c:'#fff'})+T(x4+158,y+76,sg(b.bk-a.bk),{s:20,w:700,c:'#fff'});
  const yd=y+h,c1=b.out*k/2,c2=x2+b.abr*k/2;
  o+=`<path d="M${c1} ${yd+2}V${yd+72}H${c1+10}" fill="none" stroke="var(--gi)" stroke-width="1.5"/><path d="M${c2} ${yd+2}V${yd+28}H${c2+10}" fill="none" stroke="var(--ab)" stroke-width="1.5"/>`;
  const sw=(x,yy,nme,p,q)=>T(x,yy-9,nme,{s:13,c:'var(--mut)'})+T(x,yy+12,n1(p),{s:19,w:800})+T(x+54,yy+12,sg(p-q),{s:14,w:700});
  o+=sw(c2+16,yd+28,'Swapla yurt dışında',b.abr,a.abr)+sw(c1+16,yd+76,'Swapla bankalarda',b.out,a.out);
  const li=(x,i,l,p,q,w)=>T(x,yd+26+i*20,l,{s:13,c:'var(--mut)'})+T(x+w,yd+26+i*20,n1(p),{s:13,w:700,a:'end'})+T(x+w+52,yd+26+i*20,sg(p-q),{s:13,w:600,a:'end',c:col(p-q)});
  const hz=r=>HZ(r.d),bp=(r,z)=>(data['w'+z].get(r.d)||0)/1e6,gx=Math.max(x3+130,x3+18);
  [['Yalnızca TCMB',b.net-hz(B),a.net-hz(A)],["Hazine'nin altını",hz(B),hz(A)]].forEach((q,i)=>o+=li(gx,i,...q,160));
  [['zorunlu karşılık',bp(B,'z'),bp(A,'z')],['bankaların altın mevduatı',bp(B,'b'),bp(A,'b')],['yurt dışı bankaların hesabı',B.yb,A.yb],['teminat',bp(B,'t'),bp(A,'t')]].forEach((q,i)=>o+=li(x4+18,i,...q,212));
  const yb=yd+118;o+=br(x3,W,yb,-1)+T(x3,yb+38,n1(b.a),{s:36,w:800})+T(x3+106,yb+38,sg(b.a-a.a),{s:19,w:700,c:col(b.a-a.a)})+T(x3+178,yb+36,"TCMB'de duran fiziki altın",{s:15,w:600});
  const mk=r=>{const m=MK(r.d),c=at(S('c1'),r.d);return m==null?null:m/(c/(r.a/OZ))*OZ},mb=mk(B),ma=mk(A);
  if(mb)o+=T(W,yb+26,`Yurt içi bankaların TCMB'deki altınının toplam banka altınına oranı %${n1(B.bk/mb*100)}`,{s:12.5,c:'var(--mut)',a:'end'})+T(W,yb+43,`${D(A.d)}: %${n1(A.bk/ma*100)} · toplam banka altını ${n1(mb)} ton`,{s:12.5,c:'var(--mut)',a:'end'});
  s.setAttribute('height',yb+50);s.innerHTML=o}
function ticksM(v,X,H,o){let p=null;v.forEach((r,i)=>{const t=new Date(r.d-3*864e5),m=t.getUTCMonth();if(m!==p){if(p!=null||(i===0&&new Date(v[Math.min(2,v.length-1)].d-3*864e5).getUTCMonth()===m))o.push(T(X(i),H,DM(r.d-3*864e5,{month:'short'}),{s:12,c:'var(--mut)'}));p=m}});return o}
// 2 · Seyir: üst çizgi TCMB ve Hazine altını, alt çizgi net altın stoku, arası swaptaki altın; altta aynı haftalarda alım-satım
function seyir(v){const s=$('s'),W=s.clientWidth,A=v[0].prev,R=[A,...v],Rr=168,Lf=38,n=R.length,X=i=>Lf+i/(n-1)*(W-Lf-Rr),net=r=>r.a-r.bank,hi=Math.max(...R.map(r=>r.E))+8,lo=Math.min(...R.map(net))-10,H1=250,Y=x=>18+(hi-x)/(hi-lo)*(H1-18);let o='';
  for(let x=Math.ceil(lo/50)*50;x<hi;x+=50)o+=`<line x1="${Lf}" x2="${W-Rr}" y1="${Y(x)}" y2="${Y(x)}" stroke="var(--line)"/>`+T(Lf-8,Y(x)+4,x,{s:12,c:'var(--mut)',a:'end'});
  const P=f=>R.map((r,i)=>`${X(i).toFixed(1)} ${Y(f(r)).toFixed(1)}`),up=P(r=>r.E),mid=P(r=>net(r)+Math.max(0,r.dom)),dn=P(net),area=(a,b,c)=>`<path d="M${a.join('L')}L${[...b].reverse().join('L')}Z" fill="${c}"/>`;
  o+=area(up,mid,'var(--ab)')+area(mid,dn,'var(--gi)')+`<path d="M${up.join('L')}" fill="none" stroke="var(--ink)" stroke-width="2.5"/><path d="M${dn.join('L')}" fill="none" stroke="var(--go)" stroke-width="3.5"/>`;
  const B=v[v.length-1],xe=W-Rr,L=(yy,t,val,c)=>`<circle cx="${xe}" cy="${yy}" r="4" fill="${c}"/>`+T(xe+12,yy-4,t,{s:12.5,c:'var(--mut)'})+T(xe+12,yy+14,n1(val),{s:18,w:800});
  o+=L(Y(B.E)-4,'TCMB ve Hazine altını',B.E,'var(--ink)').replace(`cy="${Y(B.E)-4}"`,`cy="${Y(B.E)}"`)+T(xe+12,(Y(B.E)+Y(net(B)))/2+7,`swapta ${n1(B.dom+B.ab)}`,{s:13,w:600,c:'var(--ab)'})+L(Y(net(B)),'Net altın stoku',net(B),'var(--go)');
  o+=T(X(0)+4,Y(A.E)-8,n1(A.E),{s:12.5,w:700})+T(X(0)+2,Y(net(A))+34,n1(net(A)),{s:12.5,w:700});
  // alım-satım
  const y0=H1+66,mx=Math.max(...v.map(r=>Math.abs(r.ftr))),h2=x=>x/mx*52,bw=Math.max(2,(X(1)-X(0))*.62);o+=T(0,H1+34,'Alım (+) / satış (−), hafta hafta',{s:13.5,w:700});
  o+=`<line x1="${Lf}" x2="${W-Rr}" y1="${y0}" y2="${y0}" stroke="var(--ink)"/>`;
  v.forEach((r,i)=>{const x=X(i+1),q=r.ftr,hh=Math.max(1,Math.abs(h2(q)));o+=`<rect x="${x-bw/2}" y="${q>0?y0-hh:y0}" width="${bw}" height="${hh}" fill="${q>0?'var(--up)':'var(--red)'}"${r.fe?' opacity=".5"':''}/>`;if(Math.abs(q)>=9&&v[i+1]&&v[i-1]&&v[i+1].ftr<-9&&v[i-1].ftr<-9)o+=T(x,y0+hh+14,sg(q),{s:12,w:700,a:'middle'});else if(Math.abs(q)>=9)o+=(rt=>T(x+(rt?bw/2+4:-bw/2-4),y0+hh-1,sg(q),{s:12,w:700,a:rt?'start':'end'}))(i>0&&v[i-1].ftr<-9)});
  const tt=[];ticksM(R,X,y0+78,tt);o+=tt.join('')+T(xe+12,y0+5,'son hafta '+sg(B.ftr),{s:13,w:700,c:col(B.ftr)});if(v.some(r=>r.fe))o+=T(xe+12,y0+24,'soluk: tahmini',{s:12,c:'var(--mut)'});
  s.setAttribute('height',y0+84);s.innerHTML=o}
// 2b · Hesap özeti: net altın stokunun açılış ve kapanışı, arada giren ve çıkan altın
function ozet(v){const A=v[0].prev,B=v[v.length-1],q=(k,s)=>{let t=0,x=0,n=0;for(const r of v)if(r[k]*s>0){t+=r[k];x+=r[k]*r.px;n++}return [t,t?x/t:0,n]},K=[['Alım-satım','ftr','--go'],['Bankalarla swap','fdom','--gi'],['Yurt dışı swap','fab','--ab']],net=r=>r.a-r.bank;let g=0,c=0;
  let h=`<tr class="ba"><td>${D(A.d)}<b>Açılış</b></td><td colspan="2">${n1(net(A))}</td></tr><tr class="hd"><td></td><td>Giren</td><td>Çıkan</td></tr>`;
  for(const [l,k,cl] of K){const a=q(k,1),b=q(k,-1);g+=a[0];c+=b[0];h+=`<tr><td>${l}<small>${k==='ftr'?'ort. fiyat, $/ons':k==='fdom'?'geri gelen · verilen, haftalık net':'geri gelen · verilen'}</small></td><td class="up">${sg(a[0])}${k==='ftr'?`<small>${n0.format(a[1])}</small>`:''}</td><td class="dn">${sg(b[0])}${k==='ftr'?`<small>${n0.format(b[1])}</small>`:''}</td></tr>`}
  h+=`<tr class="to"><td>Toplam</td><td class="up">${sg(g)}</td><td class="dn">${sg(c)}</td></tr><tr class="ba"><td>${D(B.d)}<b>Kapanış</b></td><td colspan="2">${n1(net(B))}</td></tr>`;$('oz').innerHTML=h}
// 3 · Bankalarla swap, gün gün
function gunluk(){const s=$('g'),W=s.clientWidth,all=rowsD(),v=all.slice(-64),Lf=38,Rr=150,n=v.length,bw=(W-Lf-Rr)/n,mx=Math.max(...v.map(r=>r.dom)),H=150,Y=x=>14+(1-x/(mx*1.05))*(H-14);let o='';v.forEach(gross);const mf=Math.max(...v.map(r=>Math.max(r.o,r.i))),y0=H+58,f=x=>x/mf*34;
  for(let x=0;x<=mx;x+=10)o+=`<line x1="${Lf}" x2="${W-Rr}" y1="${Y(x)}" y2="${Y(x)}" stroke="var(--line)"/>`+T(Lf-8,Y(x)+4,x,{s:12,c:'var(--mut)',a:'end'});
  v.forEach((r,i)=>{const x=Lf+i*bw;o+=`<rect x="${x+.5}" y="${Y(r.dom)}" width="${bw-1}" height="${Y(0)-Y(r.dom)}" fill="var(--gi)"/><rect x="${x+.5}" y="${y0-f(r.i)}" width="${bw-1}" height="${f(r.i)}" fill="var(--up)"/><rect x="${x+.5}" y="${y0}" width="${bw-1}" height="${f(r.o)}" fill="var(--red)"/>`});
  const tv=v.map(r=>tlNet(r.d)),tm=Math.max(...tv)*1.08,y1=y0+148,ty=x=>y1-x/tm*76;o+=T(0,y0+58,'Swapla piyasadan çekilen TL, milyar',{s:13.5,w:700});for(let x=0;x<=tm;x+=100)o+=`<line x1="${Lf}" x2="${W-Rr}" y1="${ty(x)}" y2="${ty(x)}" stroke="var(--line)"/>`+T(Lf-8,ty(x)+4,x,{s:12,c:'var(--mut)',a:'end'});
  o+=`<path d="M${tv.map((q,i)=>`${Lf+(i+.5)*bw} ${ty(q)}`).join('L')}" fill="none" stroke="var(--ink)" stroke-width="2"/>`;
  const tt=[];ticksM(v.map(r=>({d:r.d+3*864e5})),i=>Lf+i*bw,y1+20,tt);o+=tt.join('')+`<line x1="${Lf}" x2="${W-Rr}" y1="${y0}" y2="${y0}" stroke="var(--ink)"/>`;
  const L=v[n-1],xe=W-Rr+12;o+=T(xe,Y(L.dom)+2,'bankalarda duran',{s:12.5,c:'var(--mut)'})+T(xe,Y(L.dom)+22,n1(L.dom)+' ton',{s:18,w:800})+T(xe,ty(tv[n-1])-2,'piyasadan çekilen',{s:12.5,c:'var(--mut)'})+T(xe,ty(tv[n-1])+18,n1(tv[n-1])+' mr TL',{s:18,w:800})+T(xe,y0-8,'geri gelen '+sg(L.i),{s:13,w:700,c:'var(--up)'})+T(xe,y0+16,'verilen '+sg(-L.o),{s:13,w:700,c:'var(--red)'});
  $('gh').textContent=`${D(v[0].d)} – ${D(L.d)} · iş günü`;s.setAttribute('height',y1+24);s.innerHTML=o}
// 3b · Dönüş takvimi: açık swapların geri geleceği günler
function takvim(B){const s=$('t'),W=s.clientWidth,dl=S('g16').slice(-1)[0][0],lot=acik('f15','g16',dl).reverse().map(([q,x])=>({d:q+7*864e5,t:lotT([q,x]),tl:x*at(S('usd'),q)/1000})),y=yurt(B),t0=dl,t1=(y?y.hi:lot[lot.length-1].d)+6*864e5,Lf=4,X=d=>Lf+(d-t0)/(t1-t0)*(W-Lf-8),yy=132;let o=`<line x1="${Lf}" x2="${W}" y1="${yy}" y2="${yy}" stroke="var(--ink)" stroke-width="1.5"/>`;
  for(let d=Date.UTC(2027,0,1);d<t1;d=addM(d,1))o+=`<line x1="${X(d)}" x2="${X(d)}" y1="${yy}" y2="${yy+7}" stroke="var(--ink)"/>`+T(X(d)+4,yy+20,DM(d,{month:'long'}),{s:12.5,c:'var(--mut)'});
  const mx=Math.max(...lot.map(l=>l.t)),bw=Math.max(6,X(t0+864e5)-X(t0)-1.5);for(const l of lot)o+=`<rect x="${X(l.d)-bw/2}" y="${yy-l.t/mx*46}" width="${bw}" height="${l.t/mx*46}" fill="var(--gi)"/>`;
  const xa=X(lot[0].d)-bw/2,st=lot.reduce((a,l)=>a+l.t,0),tl=lot.reduce((a,l)=>a+l.tl,0);
  o+=T(xa,18,'Bankalardan',{s:13,c:'var(--mut)'})+T(xa,40,n1(st)+' ton',{s:19,w:800})+T(xa,58,`${n1(tl)} mr TL ödenerek`,{s:12.5,c:'var(--mut)'});
  if(y){const p=X(y.lo),q=X(y.hi);o+=`<rect x="${p}" y="${yy-46}" width="${q-p}" height="46" fill="var(--ab)" opacity=".85"/>`+T((p+q)/2,yy-18,`${DM(y.lo)} – ${DM(y.hi)} arası`,{s:13,w:700,c:'#fff',a:'middle'})+T(p,18,'Yurt dışından',{s:13,c:'var(--mut)'})+T(p,40,n1(B.ab)+' ton',{s:19,w:800})+T(p,58,`${n2(y.$)} mr $ ödenerek · değeri ${n2(B.ab*B.px/OZ/1000)} mr $`,{s:12.5,c:'var(--mut)'})}
  s.setAttribute('height',yy+26);s.innerHTML=o;
  $('tl').innerHTML=lot.map(l=>`<tr><td>${DM(l.d,{day:'numeric',month:'long',weekday:'long'})}</td><td>${n1(l.t)}</td><td>${n1(l.tl)}</td></tr>`).join('');
  const e=PV[PV.length-1];if(e){let f=0,ok=true;for(const r of PV){if(!r.fx){ok=false;break}f+=r.fx.v}$('pv').innerHTML=`${D(PV[0].prev.d+864e5)} – ${D(e.as)}, geçici: bankalarla swap <b class="${cc(-(e.dom-PV[0].prev.dom))}">${sg(-(e.dom-PV[0].prev.dom))} ton</b>`+(ok?` · TL karşılığı döviz ve altın alımı, birlikte, tahmini <b class="${cc(f/1000*20)}">${(f>0?'+':'−')+n2(Math.abs(f)/1000)} mr $</b>`:'')}}
// 4 · Yıl yıl, ay ay
function tablo(){const M=rowsM(),R=[...M],lm=M[M.length-1],lw=[...rowsW()].reverse().find(r=>r.E!=null);if(lw.d>lm.d){const r={...lw,s:lm.d+DAY,fpx:lw.px,part:true};flow(r,lm);R.push(r)}
  const Y=new Map();for(const r of R){const y=new Date(r.d).getUTCFullYear();if(!Y.has(y))Y.set(y,[]);Y.get(y).push(r)}const ys=[...Y.keys()].sort((a,b)=>b-a),td=x=>`<td class="${x==null?'fl':cc(x)}">${x==null?'—':sg(x)}</td>`;freq='m';
  const row=(v,B)=>td(tot(v,'ftr'))+td(tot(v,'fdom'))+td(tot(v,'fab'))+td(tot(v,'fbank'))+td(tot(v,'fa'))+`<td>${n1(B.a-B.bank)}</td><td>${n1(B.E)}</td>`;
  let h='<tr><th></th><th>Alım-satım</th><th>Bankalarla swap</th><th>Yurt dışı swap</th><th>Bankalara ait</th><th>Fiziki altın</th><th>Net altın stoku</th><th>TCMB ve Hazine altını</th></tr>';
  for(const y of ys){const v=Y.get(y);h+=`<tr class="y"><td>${y}${y===2021?', Şubat – Aralık':''}</td>${row(v,v[v.length-1])}</tr>`;if(y===ys[0])for(const r of [...v].reverse())h+=`<tr><td>${DM(r.d,{month:'long'})}${r.part?` (${D(r.d).slice(0,5)} itibarıyla)`:''}</td>${row([r],r)}</tr>`}
  freq='w';$('yt').innerHTML=h}
// 5 · Saklama yeri
function yer(){const s=$('y'),W=s.clientWidth,ys=Object.keys(YER),mx=Math.max(...ys.map(y=>YER[y][0]+YER[y][1]+YER[y][2])),Lf=42,C=['var(--bi)','var(--bo)','var(--kk)'];let o='';ys.forEach((y,i)=>{const yy=6+i*32;let x=Lf;o+=T(0,yy+17,y,{s:13,w:700});YER[y].slice(0,3).forEach((q,j)=>{const w=q/mx*(W-Lf);o+=`<rect x="${x}" y="${yy}" width="${w-2}" height="24" fill="${C[j]}"/>`+T(x+6,yy+16.5,n1(q),{s:12.5,w:700,c:j===1?'#1a1a1a':'#fff'});x+=w})});s.setAttribute('height',6+ys.length*32);s.innerHTML=o}
