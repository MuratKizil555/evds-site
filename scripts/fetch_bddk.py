"""BDDK bültenlerinden bankaların swap ve bilanço dışı verilerini çeker → data/bddkswap.json.

Kaynaklar (anahtar gerekmez):
- Aylık bülten, tablo 14 "Bilanço Dışı İşlemler" (milyon $), JSON uç noktası
  POST https://www.bddk.org.tr/BultenAylik/tr/Home/BasitRaporGetir
  Kalemler: 29 vadeli döviz alım, 30 vadeli döviz satım, 32 swap para alım, 33 swap para satım
  (her biri TP = TL bacağı, YP = döviz bacağı). Taraflar: 10001 sektör, 10006 kamu, 10005 yerli özel, 10007 yabancı.
- Haftalık bülten, gelişmiş gösterim (milyon $): 5887 bilanço dışı YP pozisyonu, 5888 bilanço dışı varlıklar,
  5889 bilanço dışı yükümlülükler, 5757 türev finansal araçlar; 5884 bilanço içi YP pozisyonu, 5890 YP net genel
  pozisyonu (5884 + 5887). Bilanço dışı pozisyon ayrıca üç banka grubu için çekilir (toplamları sektöre eşit).

Geçmiş veri seed/ klasöründe (tarayıcıdan bir kez çekildi). Bu betik yalnızca son dönemleri yeniler;
BDDK'ya ulaşılamazsa seed verisiyle devam eder (yayın durmaz) ve uyarı yazar.
"""
import datetime as dt
import html as htmllib
import http.cookiejar
import json
import os
import re
import ssl
import urllib.parse
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")
SEED_M = os.path.join(ROOT, "seed", "bddkswap_aylik.json")
SEED_W = os.path.join(ROOT, "seed", "bddkswap_haftalik.json")
OUT = os.path.join(ROOT, "data", "bddkswap.json")
TARAF = {"Sektör": "s", "Kamu": "k", "Yerli Özel": "y", "Yabancı": "f"}
TARAF_KOD = ["10001", "10006", "10005", "10007"]
KALEM_M = ["29", "30", "32", "33"]
UA = {"User-Agent": "Mozilla/5.0 (evds-site)"}

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def fix_tls(host="www.bddk.org.tr"):
    """BDDK sunucusu ara sertifikayı göndermiyor (eksik zincir) → doğrulama 'unable to get local issuer
    certificate' ile düşüyor. Doğrulamayı kapatmak yerine eksik ara sertifikayı, sunucu sertifikasındaki
    AIA (CA Issuers) adresinden indirip güvenilen sertifikalara ekliyoruz; doğrulama açık kalır."""
    global opener
    from cryptography import x509
    from cryptography.hazmat.primitives.serialization import Encoding
    from cryptography.x509.oid import AuthorityInformationAccessOID, ExtensionOID
    leaf = x509.load_pem_x509_certificate(ssl.get_server_certificate((host, 443)).encode())
    aia = leaf.extensions.get_extension_for_oid(ExtensionOID.AUTHORITY_INFORMATION_ACCESS).value
    url = next(d.access_location.value for d in aia if d.access_method == AuthorityInformationAccessOID.CA_ISSUERS)
    with urllib.request.urlopen(url, timeout=30) as r:
        raw = r.read()
    try:
        inter = x509.load_der_x509_certificate(raw)
    except ValueError:
        inter = x509.load_pem_x509_certificate(raw)
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except ImportError:
        pass
    ctx.load_verify_locations(cadata=inter.public_bytes(Encoding.PEM).decode())
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), urllib.request.HTTPSHandler(context=ctx))
    print(f"BDDK TLS: eksik ara sertifika eklendi ({inter.subject.rfc4514_string()})")


def post(url, fields, headers=None):
    body = urllib.parse.urlencode(fields, doseq=True).encode()
    req = urllib.request.Request(url, data=body, headers={**UA, "Content-Type": "application/x-www-form-urlencoded", **(headers or {})})
    with opener.open(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def get(url):
    with opener.open(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def month_list(start, end):
    y, m = start
    while (y, m) <= end:
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def fetch_month(y, m):
    txt = post("https://www.bddk.org.tr/BultenAylik/tr/Home/BasitRaporGetir",
               {"tabloNo": "14", "yil": str(y), "ay": str(m), "paraBirimi": "USD", "taraf": TARAF_KOD},
               {"X-Requested-With": "XMLHttpRequest"})
    j = json.loads(txt)
    if not j.get("success"):
        return None
    data = j["Json"]["data"]
    data = json.loads(data) if isinstance(data, str) else data
    o = {}
    for r in data["rows"]:
        c = r["cell"]
        n = str(c[1])
        if n in KALEM_M and c[0] in TARAF:
            o[TARAF[c[0]] + n] = [float(c[4]), float(c[5])]
    return o if len(o) == 16 else None


def update_monthly(d):
    today = dt.date.today()
    last = d["m"][-1]
    ly, lm = int(last[:4]), int(last[5:])
    # son 3 ayı (revizyon) ve sonrasını yeniden çek
    sy, sm = ly, lm - 2
    while sm < 1:
        sy, sm = sy - 1, sm + 12
    got = 0
    for y, m in month_list((sy, sm), (today.year, today.month)):
        o = fetch_month(y, m)
        if not o:
            continue
        key = f"{y}-{m:02d}"
        if key in d["m"]:
            i = d["m"].index(key)
        else:
            d["m"].append(key)
            i = len(d["m"]) - 1
            for k in [k for k in d if k != "m"]:
                d[k].append(None)
        for k, (tp, yp) in o.items():
            d[k + "t"][i] = tp
            d[k + "y"][i] = yp
        got += 1
    print(f"BDDK aylık: {got} ay yenilendi, son {d['m'][-1]}")


def num(s):
    s = s.strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def update_weekly(d):
    page = get("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis")
    m = re.search(r'action="/BultenHaftalik/tr/Gelismis/GelismisRaporGetir"[^>]*>\s*<input name="__RequestVerificationToken" type="hidden" value="([^"]+)"', page)
    if not m:
        raise RuntimeError("haftalık bülten anahtarı bulunamadı")
    token = m.group(1)
    today = dt.date.today()
    start = dt.date(today.year - 1, 1, 1)
    fields = {"__RequestVerificationToken": token, "BaslangicTarihi": f"{start.day}.{start.month:02d}.{start.year} 00:00:00",
              "BitisTarihi": f"{today.day}.{today.month:02d}.{today.year} 00:00:00", "dil": "tr",
              "Kalemler": ["5887", "5888", "5889", "5757"], "Taraflar": "10001", "SeciliParalar": "USD",
              "kalemSutun": ["TP", "YP", "Toplam"]}
    html = post("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis/GelismisRaporGetir", fields)
    rows = {}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
        if len(cells) >= 13 and re.fullmatch(r"\d{1,2}\.\d{2}\.\d{4}", cells[0]):
            dd, mm, yy = cells[0].split(".")
            v = [num(x) for x in cells[1:13]]
            if v[5] is None or v[5] == 0:
                continue
            rows[f"{yy}-{int(mm):02d}-{int(dd):02d}"] = v
    for key, v in sorted(rows.items()):
        vals = {"p": v[2], "a": v[5], "l": v[8], "tt": v[9], "ty": v[10]}
        if key in d["d"]:
            i = d["d"].index(key)
        else:
            d["d"].append(key)
            i = len(d["d"]) - 1
            for k in d:
                if k != "d":
                    d[k].append(None)
        for k, x in vals.items():
            d[k][i] = round(x, 1)
    order = sorted(range(len(d["d"])), key=lambda i: d["d"][i])
    for k in d:
        d[k] = [d[k][i] for i in order]
    print(f"BDDK haftalık: {len(rows)} hafta yenilendi, son {d['d'][-1]}")


EK_GRUP = {"gk": "10006", "gy": "10005", "gf": "10007"}  # kamu, yerli özel, yabancı sermayeli


def update_weekly_ek(d):
    """Bilanço içi pozisyon (ic), net genel pozisyon (ng) ve bilanço dışı pozisyonun banka grupları (gk, gy, gf), milyon $.
    Kayıtlı veride bu alanlar yoksa 2014'ten, varsa geçen yılın başından çekilir. Denkliği tutmayan hafta yazılmaz."""
    keys = ["ic", "ng", *EK_GRUP]
    today = dt.date.today()
    y0 = today.year - 1 if set(keys) <= set(d) else 2014

    def cek(taraf, kalem):
        page = get("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis")
        m = re.search(r'action="/BultenHaftalik/tr/Gelismis/GelismisRaporGetir"[^>]*>\s*<input name="__RequestVerificationToken" type="hidden" value="([^"]+)"', page)
        if not m:
            raise RuntimeError("haftalık bülten anahtarı bulunamadı")
        html = post("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis/GelismisRaporGetir",
                    {"__RequestVerificationToken": m.group(1), "BaslangicTarihi": f"1.01.{y0} 00:00:00",
                     "BitisTarihi": f"{today.day}.{today.month:02d}.{today.year} 00:00:00", "dil": "tr",
                     "Kalemler": kalem, "Taraflar": taraf, "SeciliParalar": "USD", "kalemSutun": ["Toplam"]})
        o = {}
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
            c = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
            if len(c) == len(kalem) + 1 and re.fullmatch(r"\d{1,2}\.\d{2}\.\d{4}", c[0]):
                v = [num(x) for x in c[1:]]
                if None not in v:
                    dd, mm, yy = c[0].split(".")
                    o[f"{yy}-{int(mm):02d}-{int(dd):02d}"] = v
        return o

    s = cek("10001", ["5884", "5887", "5890"])
    g = {k: cek(t, ["5887"]) for k, t in EK_GRUP.items()}
    for k in keys:
        d.setdefault(k, [None] * len(d["d"]))
    ok = bad = 0
    for i, day in enumerate(d["d"]):
        if day not in s:
            continue
        ic, p, ng = s[day]
        v = [g[k][day][0] if day in g[k] else None for k in EK_GRUP]
        if None in v or d["p"][i] is None or abs(ic + p - ng) > 2 or abs(sum(v) - p) > 2 or abs(p - d["p"][i]) > 2:
            bad += 1
            continue
        for k, x in zip(keys, [ic, ng, *v]):
            d[k][i] = round(x, 1)
        ok += 1
    print(f"BDDK net pozisyon ve gruplar: {ok} hafta yazıldı, {bad} haftada denklik/eksik")


BORC_K = ["kn", "ts", "ih", "kk", "tkn", "tts", "tih", "tkk"]
BORC_KALEM = ["5690", "5691", "5692", "5694", "5867", "5868", "5869", "5711"]  # konut, taşıt, ihtiyaç, bireysel kredi kartı; aynı sırayla takipteki alacaklar
SEED_B = os.path.join(ROOT, "seed", "bddk_borc.json")
OUT_B = os.path.join(ROOT, "data", "bddkborc.json")


def update_borc():
    """Hanehalkı › Borçluluk › Haftalık: tüketici kredileri, bireysel kredi kartları ve takipteki alacakları
    (haftalık bülten, gelişmiş gösterim, sektör, milyon TL → milyar TL). Seed ile birleştirip data/bddkborc.json yazar."""
    d = json.load(open(SEED_B, encoding="utf-8"))
    rows = dict(zip(d["d"], zip(*[d[k] for k in BORC_K])))
    try:
        page = get("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis")
        m = re.search(r'action="/BultenHaftalik/tr/Gelismis/GelismisRaporGetir"[^>]*>\s*<input name="__RequestVerificationToken" type="hidden" value="([^"]+)"', page)
        if not m:
            raise RuntimeError("haftalık bülten anahtarı bulunamadı")
        today = dt.date.today()
        fields = {"__RequestVerificationToken": m.group(1), "BaslangicTarihi": "1.01.2021 00:00:00",
                  "BitisTarihi": f"{today.day}.{today.month:02d}.{today.year} 00:00:00", "dil": "tr",
                  "Kalemler": BORC_KALEM, "Taraflar": "10001", "SeciliParalar": "TL", "kalemSutun": ["Toplam"]}
        html = post("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis/GelismisRaporGetir", fields)
        got = 0
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
            if len(cells) == 9 and re.fullmatch(r"\d{1,2}\.\d{2}\.\d{4}", cells[0]):
                v = [num(x) for x in cells[1:]]
                if None in v or v[3] == 0:
                    continue
                dd, mm, yy = cells[0].split(".")
                rows[f"{yy}-{int(mm):02d}-{int(dd):02d}"] = tuple(round(x / 1000, 1 if i < 4 else 2) for i, x in enumerate(v))
                got += 1
        print(f"BDDK borç: {got} satır okundu, {len(rows)} hafta, son {max(rows)}")
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: BDDK borç verisi güncellenemedi, kayıtlı veriyle devam: {e}")
    keys = sorted(rows)
    out = {"d": keys, **{k: [rows[x][i] for x in keys] for i, k in enumerate(BORC_K)}}
    os.makedirs(os.path.dirname(OUT_B), exist_ok=True)
    json.dump(out, open(OUT_B, "w", encoding="utf-8"), separators=(",", ":"))


# Kredi › Taşıt / Konut (22.12.2026): taşıt (5691) ve konut (5690) kredilerini veren banka grupları, haftalık bülten, milyon TL
KR_TARAF = {"s": "10001", "k": "10008", "y": "10010", "f": "10009", "i": "10004", "l": "10003"}  # sektör, mevduat-kamu, mevduat-yerli özel, mevduat-yabancı, katılım, kalkınma ve yatırım (haftalık bülten kodları)
KR_K = [g + c for c in "tk" for g in KR_TARAF]
SEED_KR = os.path.join(ROOT, "seed", "bddk_kredi.json")
OUT_KR = os.path.join(ROOT, "data", "bddkkredi.json")


def update_kredi():
    """Her banka grubu ayrı istekle çekilir; sektör = beş grubun toplamı denkliği tutmayan hafta yazılmaz."""
    rows = {}
    if os.path.exists(SEED_KR):
        d = json.load(open(SEED_KR, encoding="utf-8"))
        rows = {x: {k: d[k][i] for k in KR_K} for i, x in enumerate(d["d"])}
    try:
        today = dt.date.today()
        start = dt.date(2024, 6, 1) if len(rows) < 100 else today - dt.timedelta(days=120)
        new = {}
        for g, taraf in KR_TARAF.items():
            page = get("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis")
            m = re.search(r'action="/BultenHaftalik/tr/Gelismis/GelismisRaporGetir"[^>]*>\s*<input name="__RequestVerificationToken" type="hidden" value="([^"]+)"', page)
            if not m:
                raise RuntimeError("haftalık bülten anahtarı bulunamadı")
            fields = {"__RequestVerificationToken": m.group(1), "BaslangicTarihi": f"{start.day}.{start.month:02d}.{start.year} 00:00:00",
                      "BitisTarihi": f"{today.day}.{today.month:02d}.{today.year} 00:00:00", "dil": "tr",
                      "Kalemler": ["5691", "5690"], "Taraflar": taraf, "SeciliParalar": "TL", "kalemSutun": ["Toplam"]}
            html = post("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis/GelismisRaporGetir", fields)
            duz = re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", html)))
            if not re.search(r"Krediler (/ )?b\) Taşıt (Birim: Milyon TL )?Krediler (/ )?a\) Konut", duz):
                raise RuntimeError(f"sütun sırası beklendiği gibi değil ({g})")
            for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
                cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
                if len(cells) == 3 and re.fullmatch(r"\d{1,2}\.\d{2}\.\d{4}", cells[0]):
                    v = [num(x) for x in cells[1:]]
                    if None in v:
                        continue
                    dd, mm, yy = cells[0].split(".")
                    r = new.setdefault(f"{yy}-{int(mm):02d}-{int(dd):02d}", {})
                    r[g + "t"], r[g + "k"] = v
        bad = 0
        for x, r in new.items():
            if len(r) != len(KR_K) or any(abs(r["s" + c] - sum(r[g + c] for g in "kyfil")) > 6 for c in "tk"):
                bad += 1
                continue
            rows[x] = {k: round(v, 1) for k, v in r.items()}
        print(f"BDDK kredi: {len(new)} hafta okundu, {bad} haftada denklik/eksik, toplam {len(rows)} hafta, son {max(rows)}: {rows[max(rows)]}")
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: BDDK kredi verisi güncellenemedi, kayıtlı veriyle devam: {e}")
    if rows:
        keys = sorted(rows)
        os.makedirs(os.path.dirname(OUT_KR), exist_ok=True)
        json.dump({"d": keys, **{k: [rows[x][k] for x in keys] for k in KR_K}}, open(OUT_KR, "w", encoding="utf-8"), separators=(",", ":"))


def main():
    mo = json.load(open(SEED_M, encoding="utf-8"))
    wk = json.load(open(SEED_W, encoding="utf-8"))
    try:
        get("https://www.bddk.org.tr/BultenHaftalik/tr/Gelismis")
    except Exception as e:  # noqa: BLE001
        if "CERTIFICATE_VERIFY_FAILED" in str(e):
            try:
                fix_tls()
            except Exception as e2:  # noqa: BLE001
                print(f"UYARI: BDDK TLS ara sertifikası eklenemedi: {e2}")
    for name, fn, d in (("aylık", update_monthly, mo), ("haftalık", update_weekly, wk), ("haftalık net pozisyon", update_weekly_ek, wk)):
        try:
            fn(d)
        except Exception as e:  # noqa: BLE001
            print(f"UYARI: BDDK {name} bülteni güncellenemedi, kayıtlı veriyle devam: {e}")
    try:
        update_borc()
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: BDDK borç dosyası yazılamadı: {e}")
    try:
        update_kredi()
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: BDDK kredi dosyası yazılamadı: {e}")
    # denklik: bilanço dışı YP pozisyonu = varlıklar − yükümlülükler
    for i, day in enumerate(wk["d"]):
        p, a, l = wk["p"][i], wk["a"][i], wk["l"][i]
        if None not in (p, a, l) and abs(p - (a - l)) > 2:
            raise RuntimeError(f"BDDK haftalık denklik tutmadı {day}: {p} ≠ {a} − {l}")
    # bilgi: sektör = kamu + yerli özel + yabancı (eski birkaç ayda TMSF bankaları yüzünden tutmuyor)
    i = len(mo["m"]) - 1
    for k in ("32t", "32y", "33t", "33y"):
        s, t = mo["s" + k][i], sum(mo[g + k][i] or 0 for g in "kyf")
        if s is not None and abs(s - t) > 5:
            print(f"UYARI: BDDK aylık {mo['m'][i]} {k}: sektör {s} ≠ gruplar toplamı {t}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "m": mo, "w": wk}, f, separators=(",", ":"))
    print(f"bddkswap.json yazıldı: aylık {mo['m'][-1]}, haftalık {wk['d'][-1]}")


if __name__ == "__main__":
    main()
