"""assets/altin.js dosyasını swap-altin/index.html içindeki ALTIN bloğundan üretir.

Haftalık altın ayrıştırması (alım-satım, bankalarla swap, yurt dışı swap, bankalara ait altın) tek kaynakta durur:
Swap > Altın sayfası. Brüt rezerv sayfası aynı kodu bu dosyadan kullanır; formül iki yerde ayrı yazılmaz.
build_artifact.py her çalıştığında bunu da çalıştırır.
"""
import os, re
ROOT = os.path.join(os.path.dirname(__file__), "..")
html = open(os.path.join(ROOT, "swap-altin", "index.html"), encoding="utf-8").read()
blok = re.search(r"/\*ALTIN-START.*?\*/\n(.*?)/\*ALTIN-END\*/", html, re.S).group(1)
full30 = re.search(r"const full30=(v=>.*?r\.yu\))[,;]", html).group(1)
open(os.path.join(ROOT, "assets", "altin.js"), "w", encoding="utf-8").write(
    "// OTOMATİK ÜRETİLİR (scripts/build_altin.py) — elle değiştirmeyin; kaynak: swap-altin/index.html\n"
    "// altinEngine({data, UR}): data = seri adı -> Map(ms, değer); dönüş: rowsW() haftalık satırlar (ton), full30(v)\n"
    "window.altinEngine=function({data,UR}){\n"
    "let CACHE={};const OZ=31.1034768,DAY=864e5,MINS={w:Date.UTC(2021,0,8)},domT=()=>0;\n"
    "const me=ms=>{const t=new Date(ms);return Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+1,0)},ms0=ms=>{const t=new Date(ms);return Date.UTC(t.getUTCFullYear(),t.getUTCMonth(),1)};\n"
    + blok + "  return CACHE.w=out}\nconst full30=" + full30 + ";\nreturn {rowsW,full30,at,S};\n};\n")
print("assets/altin.js yazıldı")
