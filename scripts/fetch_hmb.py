"""HMB Hazine nakit gerçekleşmeleri → data/hmb_nakit.json

Kaynak: https://www.hmb.gov.tr/kamu-finansmani-istatistikleri (JS sayfası). Güncel dosya bağlantısı
/portal/v2/pages?slug=kamu-finansmani-istatistikleri JSON'unda; dosya adı her güncellemede değişir
(Hazine-Nakit-Gerceklesmeleri-2005-<yıl>-<hash>.xls). Her yıl ayrı sayfa; ilk 7 kalem okunur.
HMB'ye ulaşılamazsa seed/hmb_nakit.json kullanılır (tarayıcıdan çekilmiş kopya) ve uyarı yazılır.

Ayrıca Hazine altın tahvili ve altına dayalı kira sertifikası listesi → data/altin_tahvil.json (Swap › Altın › Alım-satım;
aynı portal JSON'undaki Altin-Tahvili-<hash>.xlsx ve Altina-Dayali-Kira-Sertifikasi-<hash>.xlsx). Seed'deki ihraçların
hepsi yeni dosyada aynen bulunmazsa dosya kabul edilmez, seed kullanılır.
"""
import datetime
import io
import json
import os
import re
import shutil
import sys
import time
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "data", "hmb_nakit.json")
SEED = os.path.join(ROOT, "seed", "hmb_nakit.json")
PORTAL = "https://www.hmb.gov.tr/portal/v2/pages?slug=kamu-finansmani-istatistikleri"
UA = {"User-Agent": "Mozilla/5.0 (evds-pano)"}
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
KEYS = ["gel", "gid", "fdg", "fo", "fdd", "oz", "nd", "fin", "bn", "dn", "dk", "do", "in", "ik", "io"]


def al(url):
    """(içerik, Last-Modified); geçici ağ/DNS hatasında 4 kez yeniden dener (25.12.2026'da alan adı çözümlenemedi)"""
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read(), r.headers["Last-Modified"]
        except OSError as e:
            if i == 4:
                raise
            print("HMB yeniden deneniyor:", e)
            time.sleep(10 * 2 ** i)


def get(url):
    return al(url)[0]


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


def _gun(c):
    """Hücre tarihse (gerçek tarih ya da gg.aa.yyyy / gg/aa/yyyy metni) date, değilse None"""
    if isinstance(c, datetime.datetime):
        return c.date()
    if isinstance(c, datetime.date):
        return c
    m = re.fullmatch(r"(\d{1,2})[./](\d{1,2})[./](\d{4})", str(c or "").strip())
    return datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None


def _say(c):
    if isinstance(c, (int, float)) and not isinstance(c, bool):
        return float(c)
    s = str(c or "").strip()
    return float(s.replace(",", "")) if re.fullmatch(r"\d{1,3}(,\d{3})*(\.\d+)?|\d+(\.\d+)?", s) else None


def tahvil_oku(xlsx):
    """Bir Excel dosyasındaki ihraçlar: [(valör, itfa, gram, bireysel mi)]"""
    import openpyxl
    out = []
    for sh in openpyxl.load_workbook(io.BytesIO(xlsx), data_only=True).worksheets:
        for row in sh.iter_rows(values_only=True):
            if not any(re.fullmatch(r"TR[TD]\d{6}T\d\d", str(c or "").strip()) for c in row):
                continue
            g = [d for d in map(_gun, row) if d]
            n = [v for v in map(_say, row) if v is not None]
            valor, itfa, gram, adet = g[-2], g[-1], n[-2], n[-1]
            # adet = gram (kurumsal) ya da gram × 1000 (bireysel); 2019 dosyasında bazı kurumsal satırlar da × 1000 yazılmış
            if not valor < itfa or min(abs(adet / gram - 1), abs(adet / gram - 1000)) > .001:
                raise RuntimeError(f"altın tahvili satırı okunamadı: {row}")
            out.append((valor, itfa, gram, abs(gram / 995 - round(gram / 995)) > 1e-4))  # kurumsal ihraç 995 gramın katıdır
    return out


def tahvil(page):
    out, seed = os.path.join(ROOT, "data", "altin_tahvil.json"), os.path.join(ROOT, "seed", "altin_tahvil.json")
    try:
        txt, top, gun = json.dumps(page, ensure_ascii=False), {}, []
        for ad in ("Altin-Tahvili", "Altina-Dayali-Kira-Sertifikasi"):
            links = sorted(set(re.findall(r"https://ms\.hmb\.gov\.tr/uploads/\d{4}/\d{2}/" + ad + r"-[^\"'\s<>\\]*\.xlsx", txt)))
            if not links:
                raise RuntimeError(ad + " bağlantısı bulunamadı")
            xlsx, lm = al(links[-1])
            gun.append(datetime.datetime.strptime(lm, "%a, %d %b %Y %H:%M:%S GMT").date())
            for a, b, g, k in tahvil_oku(xlsx):
                if b >= datetime.date(2020, 12, 30):
                    x = top.setdefault((a.isoformat(), b.isoformat()), [0, k])
                    x[0] += g
                    x[1] = x[1] and k
        yeni = [[a, b, round(g / 1e6, 6)] + ([1] if k else []) for (a, b), (g, k) in sorted(top.items())]
        eski = json.load(open(seed, encoding="utf-8"))
        for e in eski["ihrac"]:
            if not any(y[:2] == e[:2] and y[3:] == e[3:] and abs(y[2] - e[2]) < 2e-6 for y in yeni):
                raise RuntimeError(f"kayıtlı ihraç yeni dosyada yok ya da değişmiş: {e}")
        eski.update(guncel=min(gun).isoformat(), ihrac=[next((e for e in eski["ihrac"] if e[:2] == y[:2]), y) for y in yeni])
        json.dump(eski, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print("HMB altın tahvili:", len(yeni), "ihraç, son valör", max(y[0] for y in yeni), "dosya", eski["guncel"])
    except Exception as e:  # noqa: BLE001
        print("UYARI HMB altın tahvili okunamadı, seed kullanılıyor:", e, file=sys.stderr)
        shutil.copy(seed, out)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    page = {}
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
    tahvil(page)


if __name__ == "__main__":
    main()
