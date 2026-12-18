"""LBMA Gold Price AM/PM ($/ons) günlük fiyatlarını toplar → data/lbma.json.

Neden: TCMB altını analitik bilançoda ve rezervde aynı günün LBMA Gold Price AM (Londra 10:30) fiyatıyla
değerler (18.12.2026 testi). LBMA fiyatı EVDS'te yok; prices.lbma.org.uk Cloudflare ile otomatik erişimi
engelliyor. Kaynak sırası: (1) prices.lbma.org.uk/json/gold_am.json & gold_pm.json, (2) goldsilver.com London Fix
tablosu (yıllık sayfa). Geçmiş birikimli tutulur: seed/lbma_altin.json + yayındaki data/lbma.json + yeni veri.
Hiçbir kaynağa ulaşılamazsa seed + önceki yayınla devam eder (yayın durmaz) ve uyarı yazar; sayfalar son LBMA
gününden sonrası için BİST değişimiyle zincirlenmiş geçici fiyat kullanır.
"""
import datetime as dt, html, json, os, re, sys, urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")
SEED = os.path.join(ROOT, "seed", "lbma_altin.json")
OUT = os.path.join(ROOT, "data", "lbma.json")
PUBLISHED = "https://muratkizil555.github.io/evds-site/data/lbma.json"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"}


def get(url, timeout=40):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def merge(dst, src, tag):
    n = 0
    for k in ("am", "pm"):
        for d, v in (src.get(k) or {}).items():
            try:
                v = float(v)
            except (TypeError, ValueError):
                continue
            if v > 0 and dst[k].get(d) != v:
                dst[k][d] = v
                n += 1
    print(f"LBMA: {tag}: {n} değer eklendi/güncellendi")


def from_lbma_json():
    out = {"am": {}, "pm": {}}
    for k in ("am", "pm"):
        j = json.loads(get(f"https://prices.lbma.org.uk/json/gold_{k}.json"))
        for x in j:
            if x.get("d", "") >= "2020-01-01" and x.get("v"):
                out[k][x["d"]] = x["v"][0]
    return out


def from_goldsilver(year):
    t = get(f"https://goldsilver.com/price-charts/historical-london-fix/?year={year}" if year else
            "https://goldsilver.com/price-charts/historical-london-fix/")
    txt = html.unescape(re.sub(r"<[^>]+>", "|", t))
    out = {"am": {}, "pm": {}}
    for d, a, p in re.findall(r"(\d{1,2} [A-Z][a-z]{2} \d{4})\|+\s*([\d,\.]+|-)?\s*\|+\s*([\d,\.]+|-)?", txt):
        try:
            k = dt.datetime.strptime(d, "%d %b %Y").date().isoformat()
        except ValueError:
            continue
        if a and a != "-":
            out["am"][k] = float(a.replace(",", ""))
        if p and p != "-":
            out["pm"][k] = float(p.replace(",", ""))
    if not out["am"]:
        raise ValueError("tablo bulunamadı")
    return out


def main():
    data = {"am": {}, "pm": {}}
    try:
        merge(data, json.load(open(SEED)), "seed")
    except Exception as e:
        print("LBMA UYARI: seed okunamadı:", e)
    try:
        merge(data, json.loads(get(PUBLISHED)), "yayındaki data/lbma.json")
    except Exception as e:
        print("LBMA: yayındaki dosya yok/okunamadı:", e)
    ok = False
    for tag, fn in (("prices.lbma.org.uk", from_lbma_json),
                    ("goldsilver.com", lambda: from_goldsilver(None))):
        try:
            merge(data, fn(), tag)
            ok = True
            break
        except Exception as e:
            print(f"LBMA UYARI: {tag} okunamadı: {e}")
    if not ok:
        print("LBMA UYARI: güncel fiyat alınamadı; seed + önceki yayınla devam (son günler BİST ile geçici).")
    last = max(data["am"]) if data["am"] else None
    data["updated"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["last_am"] = last
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(data, open(OUT, "w"), separators=(",", ":"))
    print(f"LBMA: {len(data['am'])} AM günü, son {last}")
    # Site sayfaları ../assets/lbma.js'i eşzamanlı yükler: veriyi _site kopyasına gömmek için deploy adımı
    # scripts/embed_lbma.py'yi çağırır.


if __name__ == "__main__":
    sys.exit(main())
