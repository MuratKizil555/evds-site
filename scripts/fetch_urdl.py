"""TCMB'nin HAFTALIK "Uluslararası Rezervler ve Döviz Likiditesi" tablosundan altın swap kalemlerini çeker → data/urdl.json.

Neden: EVDS'te bu tablo yalnızca AYLIK (bie_ulusdovlkd). Yurt dışı karşı taraflarla yapılan altın swapları
tablonun II.3 "Diğer" satırında görünür (kullanıcı onayı 06.12.2026):
  II.3.e Diğer borç hesapları (−)  = swap vadesinde geri ödenecek $        (EVDS aylık: TP.DOVVARNC.K40)
  II.3.f Diğer alacak hesapları (+) = vadede geri alınacak altının değeri  (EVDS aylık: TP.DOVVARNC.K44)
Her dosya bir önceki ay sonunu + o ayın haftalarını (Cuma) içerir. TCMB sayfasında yalnızca son hafta durur;
bu yüzden geçmiş haftalar birikimli tutulur: seed/urdl_haftalik.json + yayındaki data/urdl.json + yeni dosya.

Kaynak sayfa: https://www.tcmb.gov.tr/.../Odemeler+Dengesi+ve+Ilgili+Istatistikler/Uluslararasi+Rezervler+ve+Doviz+Likiditesi/
Dosya: URDL_<yyyymmdd>.zip → URDL_<yyyymmdd>.xlsx (tek sayfa). Anahtar gerekmez.
TCMB'ye ulaşılamazsa seed + önceki yayınla devam eder (yayın durmaz) ve uyarı yazar.
"""
import datetime as dt
import io
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.join(os.path.dirname(__file__), "..")
SEED = os.path.join(ROOT, "seed", "urdl_haftalik.json")
OUT = os.path.join(ROOT, "data", "urdl.json")
PAGE = ("https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Istatistikler/"
        "Odemeler+Dengesi+ve+Ilgili+Istatistikler/Uluslararasi+Rezervler+ve+Doviz+Likiditesi/")
PUBLISHED = "https://muratkizil555.github.io/evds-site/data/urdl.json"
UA = {"User-Agent": "Mozilla/5.0 (evds-site)"}
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
# satır etiketinin başı → anahtar (etiketler "II.3.e Diğer borç hesapları (-)" biçiminde)
ROWS = {"II.3.e": "e", "II.3.e.i": "e1", "II.3.e.ii": "e2", "II.3.e.iii": "e3",
        "II.3.f": "f", "II.3.f.i": "f1", "II.3.f.ii": "f2", "II.3.f.iii": "f3",
        "I.A.4": "au", "I.A.4.i": "oz",
        # II.2 TL karşılığı döviz forward/future açık pozisyonları (swapların vadeli bacağı dahil) — Net rezerv sayfası
        # yabancı merkez bankası swaplarını buradan haftalık hesaplar (satır kodları II.3.e örneğine göre; 21.12.2026)
        "II.2.a": "k", "II.2.a.i": "k1", "II.2.a.ii": "k2", "II.2.a.iii": "k3"}
AYLAR = ["ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık"]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def col_of(ref):
    return re.match(r"[A-Z]+", ref).group(0)


def parse_xlsx(raw):
    z = zipfile.ZipFile(io.BytesIO(raw))
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    sheet = sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))[0]
    rows = []
    for r in ET.fromstring(z.read(sheet)).iter("{%s}row" % NS["m"]):
        cells = {}
        for c in r.findall("m:c", NS):
            v = c.find("m:v", NS)
            if c.get("t") == "inlineStr":
                cells[col_of(c.get("r"))] = "".join(t.text or "" for t in c.iter("{%s}t" % NS["m"]))
                continue
            if v is None:
                continue
            cells[col_of(c.get("r"))] = ss[int(v.text)] if c.get("t") == "s" else v.text
        rows.append(cells)
    head = next(r for r in rows if "milyon abd" in str(r.get("B", "")).lower())
    cols = sorted((c for c in head if c != "B"), key=lambda c: (len(c), c))
    dates = {}
    for c in cols:
        h = str(head[c]).strip()
        m = re.match(r"([^\d\s]+)\s+(\d{4})", h)
        if m and m.group(1).lower() in AYLAR:  # ay sonu sütunu
            y, mo = int(m.group(2)), AYLAR.index(m.group(1).lower()) + 1
            dates[c] = ("m", (dt.date(y + mo // 12, mo % 12 + 1, 1) - dt.timedelta(days=1)).isoformat())
        else:
            dates[c] = ("w", (dt.date(1899, 12, 30) + dt.timedelta(days=int(float(h)))).isoformat())
    out = {"w": {}, "m": {}}
    for r in rows:
        lab = str(r.get("B", "")).strip()
        key = None
        for pre, k in ROWS.items():
            if lab.startswith(pre + " ") or lab == pre:
                key = k
        if not key:
            continue
        for c, (kind, d) in dates.items():
            if c in r:
                out[kind].setdefault(d, {})[key] = float(r[c])
    return out


def merge(dst, src):
    for kind in ("w", "m"):
        for d, o in (src.get(kind) or {}).items():
            dst[kind].setdefault(d, {}).update(o)


def main():
    data = {"w": {}, "m": {}}
    merge(data, json.load(open(SEED, encoding="utf-8")))
    try:
        merge(data, json.loads(get(PUBLISHED)))
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: yayındaki urdl.json okunamadı ({e}); seed ile devam", file=sys.stderr)
    try:
        html = get(PAGE).decode("utf-8", "replace")
        links = re.findall(r'href="([^"]*URDL_(\d{8})\.zip[^"]*)"', html)
        if not links:
            raise RuntimeError("sayfada URDL_*.zip bağlantısı yok")
        href, day = max(links, key=lambda x: x[1])
        z = zipfile.ZipFile(io.BytesIO(get("https://www.tcmb.gov.tr" + href.replace("&amp;", "&") if href.startswith("/") else href)))
        x = next(n for n in z.namelist() if n.lower().endswith(".xlsx"))
        new = parse_xlsx(z.read(x))
        merge(data, new)
        print(f"URDL {day}: {len(new['w'])} hafta, {len(new['m'])} ay sonu okundu")
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: TCMB haftalık URDL tablosu alınamadı ({e}); önceki veriyle devam", file=sys.stderr)
    # denklik: kalem toplamı = vade dilimleri toplamı
    for kind in ("w", "m"):
        for d, o in data[kind].items():
            for k in ("e", "f", "k"):
                if k in o and all(k + s in o for s in ("1", "2", "3")):
                    fark = o[k] - (o[k + "1"] + o[k + "2"] + o[k + "3"])
                    if abs(fark) > 2:
                        raise RuntimeError(f"URDL {d} {k}: toplam ≠ vade dilimleri (fark {fark})")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "w": dict(sorted(data["w"].items())), "m": dict(sorted(data["m"].items()))}, f, separators=(",", ":"))
    print(f"urdl.json: {len(data['w'])} hafta, son {max(data['w']) if data['w'] else '—'}")


if __name__ == "__main__":
    main()
