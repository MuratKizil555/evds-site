"""HMB Hazine nakit gerçekleşmeleri → data/hmb_nakit.json

Kaynak: https://www.hmb.gov.tr/kamu-finansmani-istatistikleri (JS sayfası). Güncel dosya bağlantısı
/portal/v2/pages?slug=kamu-finansmani-istatistikleri JSON'unda; dosya adı her güncellemede değişir
(Hazine-Nakit-Gerceklesmeleri-2005-<yıl>-<hash>.xls). Her yıl ayrı sayfa; ilk 7 kalem okunur.
HMB'ye ulaşılamazsa seed/hmb_nakit.json kullanılır (tarayıcıdan çekilmiş kopya) ve uyarı yazılır.
"""
import datetime
import io
import json
import os
import re
import shutil
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "data", "hmb_nakit.json")
SEED = os.path.join(ROOT, "seed", "hmb_nakit.json")
PORTAL = "https://www.hmb.gov.tr/portal/v2/pages?slug=kamu-finansmani-istatistikleri"
UA = {"User-Agent": "Mozilla/5.0 (evds-pano)"}
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
KEYS = ["gel", "gid", "fdg", "fo", "fdd", "oz", "nd", "fin", "bn", "dn", "dk", "do", "in", "ik", "io"]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def up(s):
    return re.sub(r"\s+", " ", str(s)).strip().replace("i", "İ").upper()


def classify(L, ctx):
    rules = [(r"^\d+\. ?GELİRLER", "gel"), (r"^\d+\. ?GİDERLER", "gid"), (r"^FAİZ DIŞI GİDERLER", "fdg"),
             (r"^FAİZ ÖDEMELERİ", "fo"), (r"^\d+\. ?FAİZ DIŞI DENGE", "fdd"), (r"^\d+\. ?ÖZELLEŞTİRME VE FON", "oz"),
             (r"^\d+\. ?NAKİT DENGESİ", "nd"), (r"^\d+\. ?FİNANSMAN", "fin"), (r"^\d+\. ?BORÇLANMA \(NET\)", "bn")]
    for p, k in rules:
        if re.match(p, L):
            return k, ctx
    if L.startswith("DIŞ BORÇLANMA"):
        return "dn", "d"
    if L.startswith("İÇ BORÇLANMA"):
        return "in", "i"
    if ctx and L.startswith("KULLANIM"):
        return ctx + "k", ctx
    if ctx and L.startswith("ÖDEME"):
        return ctx + "o", ctx
    return None, ctx


def parse(xls):
    import xlrd
    wb = xlrd.open_workbook(file_contents=xls)
    res = {}
    for sh in wb.sheets():
        if not re.fullmatch(r"\d{4}", sh.name.strip()):
            continue
        year = sh.name.strip()
        hr, cols = None, {}
        for i in range(sh.nrows):
            row = [re.sub(r"\s*\(\d+\)$", "", str(c).strip()) for c in sh.row_values(i)]
            if "Ocak" in row:
                hr = i
                for j, c in enumerate(row):
                    if c in MONTHS and MONTHS.index(c) not in cols:
                        cols[MONTHS.index(c)] = j
                break
        if hr is None:
            print("UYARI HMB: başlık satırı yok", year)
            continue
        got, ctx = set(), None
        for i in range(hr + 1, sh.nrows):
            row = sh.row_values(i)
            lab = next((c for c in row if isinstance(c, str) and c.strip()), None)
            if lab is None:
                continue
            L = up(lab)
            k, ctx = classify(L, ctx)
            if re.match(r"^\d+\.", L) and "BORÇLANMA (NET)" not in L:
                ctx = None
            if not k or k in got:
                continue
            got.add(k)
            for m, c in cols.items():
                v = row[c] if c < len(row) else None
                if isinstance(v, (int, float)):
                    res.setdefault(f"{year}-{m + 1:02d}", {})[k] = round(float(v), 2)
    ds = sorted(res)
    return ds, {k: [res[d].get(k) for d in ds] for k in KEYS}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    try:
        page = json.loads(get(PORTAL))
        links = re.findall(r"https://ms\.hmb\.gov\.tr/uploads/[^\"'\s<>]*Hazine-Nakit-Gerceklesmeleri[^\"'\s<>]*\.xlsx?", json.dumps(page, ensure_ascii=False))
        if not links:
            raise RuntimeError("Hazine nakit dosya bağlantısı bulunamadı")
        url = sorted(set(links))[-1]
        ds, v = parse(get(url))
        # denklik: nakit dengesi = −finansman; borçlanma = dış + iç (son ay)
        i = len(ds) - 1
        if abs((v["nd"][i] or 0) + (v["fin"][i] or 0)) > 2 or abs((v["bn"][i] or 0) - (v["dn"][i] or 0) - (v["in"][i] or 0)) > 2:
            raise RuntimeError("HMB denklik tutmadı " + ds[i])
        json.dump({"kaynak": "HMB Hazine Nakit Gerçekleşmeleri (milyon TL)", "dosya": url.rsplit("/", 1)[-1],
                   "updated": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "d": ds, "v": v},
                  open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print("HMB: ", ds[0], "–", ds[-1], url)
    except Exception as e:  # noqa: BLE001
        print("UYARI HMB'ye ulaşılamadı, seed kullanılıyor:", e, file=sys.stderr)
        shutil.copy(SEED, OUT)


if __name__ == "__main__":
    main()
