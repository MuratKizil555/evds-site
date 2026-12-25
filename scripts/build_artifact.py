"""Sayfaların Claude artifact sürümlerini üretir (artifact/<sayfa>.html).

Site sürümü veriyi data/*.json'dan okur; artifact sürümü aynı sayfayı görüntüleyenin
TCMB EVDS bağlantısıyla canlı çalıştırır. Tasarım ve hesaplar tek kaynaktan gelir;
yalnızca veri yükleyici (LOADER bloğu) ve menü bağlantıları değişir.
"""
import os, sys
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")
# sayfa -> (artifact yükleyicisi, artifact adresi)
PAGES = {
    "giris": ("artifact_loader_giris.js", "https://claude.ai/artifact/Q4myM4fWU7im5goMLkQpXt"),  # panonun özeti (22.12.2026)
    "rezerv": ("artifact_loader.js", "https://claude.ai/artifact/A7nL8d26HsA2VptJCKMDS5"),
    "kaynak": ("artifact_loader_kaynak.js", "https://claude.ai/artifact/HtQNrqBE3Bre4y2wbVEa5h"),
    "swap": (None, "https://claude.ai/artifact/QAB9sc1EuL6LyJSzPJeb7g"),  # henüz veri yok (yer tutucu sayfa)
    "menkul": ("artifact_loader_menkul.js", "https://claude.ai/artifact/PJ9NBqiEt4Zki5MoS9Lc4L"),
    "dibs": ("artifact_loader_dibs.js", "https://claude.ai/artifact/J1SNYK6LhWcz97pv71mnbF"),  # 18.12.2026
    "tcmb-menkul": ("artifact_loader_tcmbmenkul.js", "https://claude.ai/artifact/AFXJz2P7yDaaUrRTDhGPmg"),  # 18.12.2026
    "yurtici-mevduat": ("artifact_loader_yurticimevduat.js", "https://claude.ai/artifact/NnkDaPaRp5H74y7E2dWn4S"),
    "kamu": (None, "https://claude.ai/artifact/XZkKaBaWu9yggS5c7RccmJ"),  # yer tutucu
    "kredi": ("artifact_loader_kredi.js", "https://claude.ai/artifact/8FcNJ46JBTEPUfW9jQwRTf"),  # taşıt ve konut kredilerinin kaynağı (22.12.2026)
    "tarim": ("artifact_loader_tarim.js", "https://claude.ai/artifact/ResfqLn1oTrRPkDKLiLY2Q"),  # yer tutucu (16.12.2026)
    "traktor": (None, "https://claude.ai/artifact/K4QzFhchhT5YuvGVokoht9"),  # yer tutucu (16.12.2026)
    "hanehalki": ("artifact_loader_hanehalki.js", "https://claude.ai/artifact/9n7cydJrHKs1XiMVhKEHdt"),  # 21.12.2026
    "fon": ("artifact_loader_fon.js", "https://claude.ai/artifact/WtkmAcxhPJhWwJrVf8rc34"),  # Vergi hesaplayıcısı (22.12.2026)
    "serbest-mevduat": ("artifact_loader_serbestmevduat.js", "https://claude.ai/artifact/Xv15uzhXrg3ju1sMHHeGiK"),  # yer tutucu (14.12.2026)
    "hmb": ("artifact_loader_hmb.js", "https://claude.ai/artifact/Mo6jazbAh1JkmGxXZ3edGk"),  # yer tutucu (11.12.2026)
    "para": ("artifact_loader_para.js", "https://claude.ai/artifact/UNor6s3kvhHtnWdBFoa2sL"),  # yer tutucu (14.12.2026)
    "enerji": ("artifact_loader_enerji.js", "https://claude.ai/artifact/5f39yoM49cmfdNW89fyRU7"),
    "konut": ("artifact_loader_konut.js", "https://claude.ai/artifact/2CZ1TqCDpouSYbiM2SoNCK"),
    "konut-fiyat": ("artifact_loader_konutfiyat.js", "https://claude.ai/artifact/SdsaFawzk55DTuWMaKsrEW"),  # yer tutucu (19.12.2026)
    "doviz-tahmin": ("artifact_loader_dovizahmin.js", "https://claude.ai/artifact/9WZfBXjQfK6Q2qiZMEXVEP"),
    "kamu-mevduat": ("artifact_loader_kamumevduat.js", "https://claude.ai/artifact/Rbn3VyDuSLVVAGWr15W7aB"),
    "swap-doviz": ("artifact_loader_swapdoviz.js", "https://claude.ai/artifact/MAsiqX2QsF42RwrCpAatcv"),
    "swap-altin": ("artifact_loader_swapaltin.js", "https://claude.ai/artifact/JJ7o2ZSnnv6u6vf1m3PE5L"),
    "swap-bist": ("artifact_loader_swapbist.js", "https://claude.ai/artifact/MQ3tBnXDdCKRH8P4Zk45SZ"),
    "sfi": ("artifact_loader_sfi.js", "https://claude.ai/artifact/W2hXg74tFFkvVWP8bkGt3B"),
    "bist-repo": ("artifact_loader_bistrepo.js", "https://claude.ai/artifact/6dHfN53KirkpnbXdRacsz2"),
    "likidite": ("artifact_loader_likidite.js", "https://claude.ai/artifact/JMkyzuvXxi3eBdbDdC3nE6"),
    "likidite-kopru": ("artifact_loader_likiditekopru.js", "https://claude.ai/artifact/Eb9jCQppsQw915hFzXRz6S"),  # 15.12.2026
    "net-fonlama": ("artifact_loader_netfonlama.js", "https://claude.ai/artifact/EZP7Bjs2fgNVz1rfTGep2A"),
    "cek": ("artifact_loader_cek.js", "https://claude.ai/artifact/LGLoTiPtShNDNXLzqTAq2y"),
    "altin": ("artifact_loader_altin.js", "https://claude.ai/artifact/QZK3PkxNXgnW3XNqkqoKqS"),
    "kur": ("artifact_loader_kur.js", "https://claude.ai/artifact/1fnytfkzMBygSbW9XF5Teq"),
    "mevduat": ("artifact_loader_mevduat.js", "https://claude.ai/artifact/CaTVdpZBiw7Ls2o459fDJG"),
    "faiz-mevduat": ("artifact_loader_faizmevduat.js", "https://claude.ai/artifact/Uz8Y1zmfFacb3VbBM57Na1"),
    "kart": ("artifact_loader_kart.js", "https://claude.ai/artifact/StCogxfoc6E1FEPQUNDf1u"),
    "odeme-endeksi": ("artifact_loader_odemeendeksi.js", "https://claude.ai/artifact/Vvt9zcM129pM1mQRjYKRSN"),  # 24.12.2026
    "doviz": ("artifact_loader_doviz.js", "https://claude.ai/artifact/KE2ywtEPHEM1aAQMTc3pp8"),
    "odemeler-ayrintili": ("artifact_loader_odemelerayr.js", "https://claude.ai/artifact/DijELU2x6RZKAnfunUQzeJ"),
    "yurtdisi-borclanma": ("artifact_loader_yurtdisiborc.js", "https://claude.ai/artifact/3itC9hs2VqbSeF3QyNheQG"),
    "odemeler-dengesi": ("artifact_loader_odemeler.js", "https://claude.ai/artifact/NVkFwwEvRC5WBKLtsjAQXs"),
    "uzlasmali": ("artifact_loader_uzlasmali.js", "https://claude.ai/artifact/2W52R9eoDm6TSbG56YKtWc"),
    "depo": ("artifact_loader_depo.js", "https://claude.ai/artifact/WKWpAitaVs5ajYXVcVUFKK"),  # 24.12.2026
}
import subprocess
subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_altin.py")], check=True)  # assets/altin.js (Altın sayfasındaki ortak hesap)
al_src = open(os.path.join(ROOT, "assets", "altin.js"), encoding="utf-8").read()
nav_src = open(os.path.join(ROOT, "assets", "nav.js"), encoding="utf-8").read()
# Deposu henüz olmayan sayfalar (diğer sohbette hazırlanıyor): yalnızca artifact menüsüne girer, GitHub sitesinde kırık bağlantı olmaz.
# Sayfa depoya işlenince buradaki satır silinir, assets/nav.js ve PAGES'e eklenir.
EK_MENU = [("tcmb-menkul", "{ id: 'yabanci', title: 'Yabancı yatırımcı', href: 'https://claude.ai/artifact/UmMa4MHAXCXXEJPjQ92ozv', sub: true },")]
for once, satir in EK_MENU:
    if "id: 'yabanci'" not in nav_src:
        nav_src, _n = re.subn(rf"(\n\s*\{{ id: '{once}',[^\n]*)", lambda m: m.group(1) + "\n    " + satir, nav_src, count=1)
        assert _n == 1
ck_src = open(os.path.join(ROOT, "assets", "chartkit.js"), encoding="utf-8").read()
os.makedirs(os.path.join(ROOT, "artifact"), exist_ok=True)
for page, (loader_file, _) in PAGES.items():
    html = open(os.path.join(ROOT, page, "index.html"), encoding="utf-8").read()
    if loader_file:
        loader = open(os.path.join(ROOT, "scripts", loader_file), encoding="utf-8").read()
        if "/*BDDK-JSON*/" in loader:
            # BDDK bülten verisi gömülür: önce data/bddkswap.json (fetch_bddk.py), yoksa seed/ dosyaları
            bp = os.path.join(ROOT, "data", "bddkswap.json")
            if os.path.exists(bp):
                bd = open(bp, encoding="utf-8").read()
            else:
                import json as _j
                bd = _j.dumps({"updated": "", "m": _j.load(open(os.path.join(ROOT, "seed", "bddkswap_aylik.json"))),
                               "w": _j.load(open(os.path.join(ROOT, "seed", "bddkswap_haftalik.json")))}, separators=(",", ":"))
            loader = loader.replace("/*BDDK-JSON*/null", bd)
        if "/*KAP-JSON*/" in loader:
            loader = loader.replace("/*KAP-JSON*/{}", open(os.path.join(ROOT, "seed", "kap_fonlar.json"), encoding="utf-8").read())
        if "/*BORC-JSON*/" in loader:
            # BDDK haftalık tüketici kredileri / kart / takipteki alacaklar (fetch_bddk.py ya da tarayıcıdan çekilen seed) gömülür
            bp = os.path.join(ROOT, "data", "bddkborc.json")
            loader = loader.replace("/*BORC-JSON*/null", open(bp if os.path.exists(bp) else os.path.join(ROOT, "seed", "bddk_borc.json"), encoding="utf-8").read())
        if "/*KREDI-JSON*/" in loader:
            # Kredi › Taşıt / Konut: banka grupları (BDDK) ve tasarruf finansman toplamı (FKB) gömülür
            loader = loader.replace("/*KREDI-JSON*/null", open(os.path.join(ROOT, "seed", "bddk_kredi.json"), encoding="utf-8").read())
            loader = loader.replace("/*FKB-JSON*/null", open(os.path.join(ROOT, "seed", "fkb_tasarruf.json"), encoding="utf-8").read())
        if "/*GEL-JSON*/" in loader:
            # Giriş: aylık verilerin geldiği gün (build_giris.py kaydı, seed.yml her sabah siteden alır)
            loader = loader.replace("/*GEL-JSON*/null", open(os.path.join(ROOT, "seed", "giris_gel.json"), encoding="utf-8").read().strip())
        if "/*URDL-JSON*/" in loader:
            # TCMB haftalık uluslararası rezervler tablosu (fetch_urdl.py) gömülür; yoksa seed
            up = os.path.join(ROOT, "data", "urdl.json")
            ud = open(up if os.path.exists(up) else os.path.join(ROOT, "seed", "urdl_haftalik.json"), encoding="utf-8").read()
            loader = loader.replace("/*URDL-JSON*/null", ud)
        if "/*TAHVIL-JSON*/" in loader:
            # Hazine altın tahvili listesi (fetch_hmb.py ya da seed) gömülür
            tp = os.path.join(ROOT, "data", "altin_tahvil.json")
            loader = loader.replace("/*TAHVIL-JSON*/null", open(tp if os.path.exists(tp) else os.path.join(ROOT, "seed", "altin_tahvil.json"), encoding="utf-8").read().strip())
        if "/*HMB-JSON*/" in loader:
            # HMB Hazine nakit gerçekleşmeleri (fetch_hmb.py ya da tarayıcıdan çekilen seed) gömülür
            hp = os.path.join(ROOT, "data", "hmb_nakit.json")
            hd = open(hp if os.path.exists(hp) else os.path.join(ROOT, "seed", "hmb_nakit.json"), encoding="utf-8").read()
            loader = loader.replace("/*HMB-JSON*/null", hd)
        if "/*SINIR-JSON*/" in loader:
            # Sınır hatları günlük akış (fetch_sinir.py ya da tarayıcıdan çekilen seed) gömülür
            sp = os.path.join(ROOT, "data", "sinir.json")
            sp = sp if os.path.exists(sp) else os.path.join(ROOT, "seed", "sinir.json")
            if os.path.exists(sp):
                loader = loader.replace("/*SINIR-JSON*/null", open(sp, encoding="utf-8").read())
        if "/*EPIAS-JSON*/" in loader:
            # EPİAŞ geçici güncel veri (fetch_epias.py çıktısı ya da tarayıcıdan alınan seed) gömülür; artifact'te yeniden yayına kadar donar
            ep = os.path.join(ROOT, "data", "epias.json")
            ep = ep if os.path.exists(ep) else os.path.join(ROOT, "seed", "epias.json")
            if os.path.exists(ep):
                loader = loader.replace("/*EPIAS-JSON*/null", open(ep, encoding="utf-8").read())
        html = re.sub(r"/\*LOADER-START\*/.*?/\*LOADER-END\*/\n", lambda m: loader, html, flags=re.S)
    nav = nav_src
    for p, (_, url) in PAGES.items():
        nav = nav.replace(f"href: '../{p}/'", f"href: '{url}'")
    nav = nav.replace("if (here.includes(s.id) || (s.also || []).some(x => here.includes(x)))", f"if (s.id === '{page}' || (s.also || []).includes('{page}'))")
    for p, (_, url) in PAGES.items():
        html = html.replace(f'href="../{p}/"', f'href="{url}"')
    html = html.replace('<script src="../assets/nav.js"></script>', "<script>\n" + nav + "\n</script>")
    html = html.replace('<script src="../assets/chartkit.js"></script>', "<script>\n" + ck_src + "\n</script>")
    html = html.replace('<script src="../assets/altin.js"></script>', "<script>\n" + al_src + "\n</script>")
    if '<script src="../assets/lbma.js"></script>' in html:
        import subprocess, tempfile
        _t = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
        _t.write(open(os.path.join(ROOT, "assets", "lbma.js"), encoding="utf-8").read()); _t.close()
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "embed_lbma.py"), _t.name], check=True, capture_output=True)
        html = html.replace('<script src="../assets/lbma.js"></script>', "<script>\n" + open(_t.name, encoding="utf-8").read() + "\n</script>")
    assert "chartkit.js" not in html and 'src="../assets/' not in html
    assert (not loader_file or "watchTool" in html or page == "hmb") and "data/" not in html.split("<script>")[-1] and "nav.js" not in html
    open(os.path.join(ROOT, "artifact", page + ".html"), "w", encoding="utf-8").write(html)
    print(f"artifact/{page}.html yazıldı")

# Birleşik Rezerv artifact'i (kullanıcı isteği 11.12.2026): Brüt rezerv ve Net rezerv sayfaları tek artifact'te,
# her biri aynı kökenli srcdoc iframe'de; sekme tıklaması sayfa değiştirmeden görünümü değiştirir, tarih aralığı
# ortak localStorage'dan (evds.rezerv.aralik) uygulanır (window.__rApply). Diğer menü bağlantıları üst belgeden açılır.
# Çıktı: artifact/rezerv-birlesik.html → Rezerv artifact'ine (A7nL…) yayımlanır. Geri dönüş: yedek/oncesi-birlestirme/.
import json as _json
_r = open(os.path.join(ROOT, "artifact", "rezerv.html"), encoding="utf-8").read()
_k = open(os.path.join(ROOT, "artifact", "kaynak.html"), encoding="utf-8").read()
_enc = lambda s: _json.dumps(s, ensure_ascii=False).replace("</", "<\\/")
_wrap = """<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rezerv · EVDS Pano</title>
<style>html,body{margin:0;height:100%;overflow:hidden;background:#fff}@media (prefers-color-scheme:dark){html,body{background:#0e0e0e}}
iframe{position:fixed;inset:0;width:100%;height:100%;border:0;display:none}iframe.on{display:block}</style></head>
<body><iframe id="f-rezerv" class="on" title="Brüt rezerv"></iframe><iframe id="f-kaynak" title="Net rezerv"></iframe>
<script>
(()=>{
const P={rezerv:__R__,kaynak:__K__};
const ID={rezerv:'A7nL8d26HsA2VptJCKMDS5',kaynak:'HtQNrqBE3Bre4y2wbVEa5h'};
const INJ='<script>try{if(!window.claude&&parent.claude)window.claude=parent.claude}catch(e){}<\\/script>';
const made={};
function make(id){if(made[id])return;made[id]=true;const f=document.getElementById('f-'+id);
  f.addEventListener('load',()=>hook(id,f));f.srcdoc=P[id].replace(/<head>/i,'<head>'+INJ)}
function show(id){for(const k in ID)document.getElementById('f-'+k).classList.toggle('on',k===id);
  if(!made[id])make(id);else{try{const w=document.getElementById('f-'+id).contentWindow;w.__rApply&&w.__rApply()}catch(e){}}
  document.title=(id==='kaynak'?'Net rezerv':'Brüt rezerv')+' · EVDS Pano'}
function hook(id,f){const d=f.contentDocument;if(!d)return;
  d.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;const h=a.getAttribute('href')||'';
    const tgt=Object.keys(ID).find(k=>h.includes(ID[k]));
    if(tgt&&a.closest('.vtabs')){e.preventDefault();e.stopImmediatePropagation();if(tgt!==id)show(tgt);return}
    if(tgt===id){e.preventDefault();return}
    if(/^https?:/.test(h)){e.preventDefault();const b=document.createElement('a');b.href=h.split('#')[0];if(a.target)b.target=a.target;document.body.appendChild(b);b.click();b.remove()}
  },true)}
make('rezerv');
})();
</script></body></html>"""
open(os.path.join(ROOT, "artifact", "rezerv-birlesik.html"), "w", encoding="utf-8").write(_wrap.replace("__R__", _enc(_r)).replace("__K__", _enc(_k)))
print("artifact/rezerv-birlesik.html yazıldı")
