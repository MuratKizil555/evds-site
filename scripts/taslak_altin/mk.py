O=open('/home/claude/yedek-altin/index.html',encoding='utf-8').read().split('\n')
a=next(i for i,x in enumerate(O) if x=='{');z=next(i for i,x in enumerate(O) if x.startswith('function setTile'));ld='\n'.join(O[O.index('/*LOADER-START*/'):])
st=next(i for i,x in enumerate(O) if x=='<style>');en=next(i for i,x in enumerate(O) if x=='</style>');css='\n'.join(O[st:en])
css+='''
:root{--go:#e3a81f;--gi:#c9501a;--ab:#8a2347;--bk:#1f5fa8;--bi:#5b5a55;--bo:#c9c6ba;--kk:#111}
.main svg text{font-family:Archivo,system-ui,sans-serif;font-variant-numeric:tabular-nums}.band{max-width:1240px}
h2{font-size:21px;font-weight:800;font-stretch:110%;margin:0}.hs{font-size:13.5px;color:var(--mut);margin:2px 0 10px}
section.sc{padding:26px 0 0;margin-top:26px;border-top:2px solid var(--ink)}svg{display:block;width:100%;overflow:visible}
.two{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:44px}.two.b{grid-template-columns:minmax(0,1fr) minmax(0,.86fr)}
.oz{font-size:15px}.oz td{padding:8px 0;border-bottom:1px solid var(--line);vertical-align:baseline;white-space:normal}.oz small{display:block;font-size:12px;font-weight:400;color:var(--mut)}.oz td+td{font-weight:700;text-align:right;white-space:nowrap;padding-left:12px}
.oz .hd td{font-size:12.5px;font-weight:400;color:var(--mut);padding:8px 0 4px}.oz .ba td{border-bottom:2px solid var(--ink);font-size:13px;color:var(--mut)}.oz .ba b{display:block;font-size:15px;color:var(--ink)}.oz .ba td+td{font-size:27px;font-weight:800;color:var(--ink)}.oz .to td{font-weight:700;border-bottom:2px solid var(--ink)}.oz tr:last-child td{border:0}
.tl{font-size:13.5px;margin-top:8px}.tl td,.tl th{padding:5px 0}.pv{font-size:13.5px;margin:12px 0 0}
.yy td,.yy th{padding:7px 8px;font-size:13.5px;white-space:nowrap}.yy .y td{font-weight:800;background:var(--soft)}.yy td:nth-last-child(-n+2){font-weight:700}.lk{display:flex;gap:16px;font-size:13px;color:var(--mut);margin:0 0 10px}.lk i{display:inline-block;width:11px;height:11px;margin-right:6px;vertical-align:-1px}
.cx{display:flex;justify-content:space-between;align-items:end;gap:20px;flex-wrap:wrap}.cx .presets button{min-height:38px;padding:0 12px}.cx .mode{margin:0}.cx .mode button{min-height:38px;padding:0 14px;font-size:14px}'''
html='''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Taslak</title>'''+css+'''</style></head><body>
<div class="shell"><nav class="nav" id="nav"></nav><div class="main"><div class="band">
<h1>TCMB altın alım-satımı ve swapları</h1>
<div class="cx" style="margin:18px 0 0"><div class="presets"><button>1W</button><button>2W</button><button>1M</button><button>3M</button><button>6M</button><button aria-pressed="true">YTD</button><button>1Y</button><button>3Y</button><button>Tümü</button><button style="margin-left:8px">01.01.2026 – 18.12.2026</button></div><div class="mode"><button aria-pressed="true">Ton</button><button>Milyar $</button></div></div>
<section class="sc" style="margin-top:18px"><h2>Altının sahibi ve yeri</h2><p class="hs" id="mh"></p><svg id="m"></svg></section>
<section class="sc"><div class="two"><div><div class="cx"><h2>Net altın stoku ve swaptaki altın</h2><div class="mode"><button aria-pressed="true">Haftalık</button><button>Aylık</button></div></div><p class="hs">haftalık · ton · iki çizginin arası swaptaki altın: turuncu bankalarda, bordo yurt dışında</p><svg id="s"></svg></div><div><h2>Hesap özeti</h2><p class="hs">net altın stoku, giren ve çıkan altın · ton</p><table class="oz" id="oz"></table></div></div></section>
<section class="sc"><div class="two b"><div><h2>Bankalarla swap, gün gün</h2><p class="hs" id="gh"></p><svg id="g"></svg><p class="pv" id="pv"></p></div><div><h2>Swaptaki altının dönüş takvimi</h2><p class="hs">açık swapların vadesi · bankalarla swap 1 hafta vadeli</p><svg id="t"></svg><table class="tl"><thead><tr><th>Bankalardan dönüş günü</th><th>ton</th><th>mr TL</th></tr></thead><tbody id="tl"></tbody></table></div></div></section>
<section class="sc"><h2>Yıl yıl, ay ay</h2><p class="hs">ay sonundan ay sonuna · ton · yeşil altın girdi, kırmızı altın çıktı</p><div style="overflow-x:auto"><table class="yy" id="yt"></table></div><p class="hs" style="margin-top:10px">Temmuz 2024'e kadar bankalardan swapla gelen altın da net altın stokunun içinde; 2021 – 2023 sonlarında bu yüzden TCMB ve Hazine altınından yüksek.</p></section>
<section class="sc"><h2>TCMB altınının saklandığı yer</h2><p class="hs">yıl sonu · ton · TCMB yılda bir açıklar</p><div class="lk"><span><i style="background:var(--bi)"></i>Borsa İstanbul</span><span><i style="background:var(--bo)"></i>İngiltere Merkez Bankası</span><span><i style="background:var(--kk)"></i>TCMB kasası</span></div><svg id="y" style="max-width:860px"></svg></section>
<p class="src" style="margin-top:26px">Kaynak: EVDS, TCMB, LBMA</p><p class="status" id="status"></p>
</div></div></div>
<script src="../assets/nav.js"></script><script src="../assets/lbma.js"></script>
<script>
'''+'\n'.join(O[a:z])+'\n'+open('ui.js',encoding='utf-8').read()+ld
open('/home/claude/evds-site/_taslak.html','w',encoding='utf-8').write(html)
