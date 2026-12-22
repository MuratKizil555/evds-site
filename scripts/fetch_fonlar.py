"""KAP'ın resmi fon listesinden (kap.org.tr › Fonlar) fon kodu, adı ve şemsiye fonunu okur → seed/kap_fonlar.json.

Fon › Vergi hesaplayıcısı bu listeden fon seçtirir. TEFAS otomatik veri paylaşımına izin vermediği için kullanılmaz.
Haftada bir (Pazartesi) ya da dosya yoksa çekilir; ulaşılamazsa eski dosya korunur.
Vergi grubu (GİB 2026 Geçici 67 rehberi s. 26-27; fonun adı ve şemsiyesinden):
  Y  hisse senedi yoğun fon            YS hisse senedi yoğun SERBEST fon (TEFAS'ta işlem görüp görmediği önemli)
  D  değişken, karma, eurobond, dış borçlanma, yabancı, serbest, unvanında "döviz" geçen fonlar (indirimli oran dışı)
  G  gayrimenkul ve girişim sermayesi yatırım fonları        N  diğer fonlar
"""
import datetime as dt, json, os, re, sys, time, urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "seed", "kap_fonlar.json")
TYPES = {"YF": "Yatırım fonu", "BYF": "Borsa yatırım fonu", "GMF": "Gayrimenkul yatırım fonu", "GSF": "Girişim sermayesi yatırım fonu"}
UA = {"User-Agent": "Mozilla/5.0 (evds-site; haftalik fon listesi)", "Accept-Language": "tr"}
PAT = re.compile(r'"umbFundName":(null|"[^"]*").{0,400}?"fundCode":(null|"[^"]*"),"fundName":("[^"]*"),"fundType":"([A-Z]+)","fundClass":(?:null|"[^"]*"),"fundState":(?:null|"([A-Z]*)")', re.S)


def group(name, umb, typ):
    t = (name + " | " + (umb or "")).upper()
    if typ in ("GMF", "GSF"):
        return "G"
    if "YOĞUN" in name.upper():
        return "YS" if "SERBEST" in t else "Y"
    if re.search(r"DEĞİŞKEN|KARMA|EUROBOND|DIŞ BORÇLANMA|YABANCI|SERBEST|DÖVİZ", t):
        return "D"
    return "N"


def fx(name):
    n = name.upper()
    if not re.search(r"\(?DÖVİZ", n):
        return ""
    return "EUR" if re.search(r"AVRO|EURO\b", n) else "USD"


def ppf(name, umb):
    return 1 if "PARA PİYASASI" in (name + " | " + (umb or "")).upper() else 0


def main():
    if os.path.exists(OUT) and dt.date.today().weekday() != 0 and "--force" not in sys.argv and len(json.load(open(OUT, encoding="utf-8"))["f"][0]) >= 6:
        print("KAP fon listesi: bugün yenilenmiyor (Pazartesi)"); return
    rows = {}
    for typ in TYPES:
        req = urllib.request.Request(f"https://kap.org.tr/tr/YatirimFonlari/{typ}", headers=UA)
        with urllib.request.urlopen(req, timeout=90) as r:
            s = r.read().decode("utf-8", "replace").replace('\\"', '"')
        n = 0
        for umb, code, name, ft, st in PAT.findall(s):
            umb = "" if umb == "null" else umb[1:-1]
            code = "" if code == "null" else code[1:-1].strip()
            name = re.sub(r"\s+", " ", name[1:-1].replace("\\u0026", "&")).strip()
            if not code or ft != typ:
                continue
            rows[code] = [code, name, group(name, umb, typ), typ, fx(name), ppf(name, umb)]; n += 1
        print(f"KAP {typ}: {n} kayıt")
        if n == 0:
            print(f"KAP {typ}: ayrıştırılamadı, örnek: {s[:200]!r}")
        time.sleep(3)
    old = 0
    if os.path.exists(OUT):
        old = len(json.load(open(OUT, encoding="utf-8"))["f"])
    if len(rows) < max(500, old * .8):
        print(f"KAP fon listesi: {len(rows)} fon (eski {old}) — yetersiz, dosya korunur"); return
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"d": dt.date.today().isoformat(), "f": sorted(rows.values())}, f, ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    print(f"KAP fon listesi: {len(rows)} fon, gruplar {dict(Counter(r[2] for r in rows.values()))}")


main()
