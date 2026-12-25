"""TCMB EVDS'ten Rezerv sayfasının verilerini çekip data/rezerv.json dosyasına yazar.

API anahtarı EVDS_API_KEY ortam değişkeninden okunur ve istek başlığında
`key` olarak gönderilir; asla koda ya da çıktıya yazılmaz.
"""
import datetime as dt
import json
import re
import os
import sys
import time
import urllib.request

BASES = [
    "https://evds3.tcmb.gov.tr/igmevdsms-dis/",
    "https://evds2.tcmb.gov.tr/service/evds/",
]
KEY = os.environ.get("EVDS_API_KEY", "").strip()
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "rezerv.json")
OUT_LIK = os.path.join(os.path.dirname(__file__), "..", "data", "likidite.json")
# Likidite: TCMB net fonlaması ve AOFM (iş günü, milyon TL ve %)
LIKIDITE = {"A": "TP.APIFON1.TOP", "B": "TP.APIFON2.TOP", "N": "TP.APIFON3", "R": "TP.APIFON4"}
LIK_START = dt.date(2011, 1, 1)
OUT_CEK = os.path.join(os.path.dirname(__file__), "..", "data", "cek.json")
# Çek: takas odasında işlem gören çekler (aylık; adet ve bin TL)
CEK = {"ta": "TP.BTO1", "tt": "TP.BTO2", "ka": "TP.BTO3", "kt": "TP.BTO4"}
CEK_START = dt.date(2008, 1, 1)
OUT_ALTIN = os.path.join(os.path.dirname(__file__), "..", "data", "altin.json")
# Altın ithalatı (BİST, aylık kg). Ons fiyatı ve USD/TL kuru günlük verinin aylık ortalaması.
ALTIN_KG = "TP.GOLDIMPRT.V1"
ALTIN_START = dt.date(1995, 7, 1)
# altin/index.html içindeki UC listesiyle aynı olmalı
ALTIN_ULKE = "ISVI BIRL IRAK GAFR ABDE ALMA AVST KANA INGI RUSY HONG GANA BOLI ITAL LIBY PERU VENE MORI HOLL BELC MISI BREZ KOLO GNE LIBE KIRG KAZA MADA FILR MALE YUNA PANA MEKS JAPO SING ISRA LUBN URDU RUAN TANZ NIJE BULG FRAN SUUD AZER GURC POLO CINH TAYL GKOR KUVE KATA SENE SUDA MALI KUZE".split()
OUT_KUR = os.path.join(os.path.dirname(__file__), "..", "data", "kur.json")
# Rezerv kaynakları: analitik bilanço kalemleri ve TCMB taraflı swap stokları (iş günü)
OUT_KAYNAK = os.path.join(os.path.dirname(__file__), "..", "data", "kaynak.json")
KAYNAK_START = dt.date(2015, 1, 1)
KAYNAK_EXTRA = {"A11": "TP.AB.A11", "A13": "TP.AB.A13", "A14": "TP.AB.A14"}
SWAP = {"swA": "TP.SWAPTEKTAR.TOTALSTOKALIMYONLU", "swS": "TP.SWAPTEKTAR.TOTALSTOKSATIMYONLU"}
SWAP_START = dt.date(2021, 1, 1)
OUT_MEVDUAT = os.path.join(os.path.dirname(__file__), "..", "data", "mevduat.json")
MEVDUAT_START = dt.date(2024, 6, 1)
MEVDUAT = ["TP.HPBITABLO3.%d" % i for i in (1, 3, 6, 9, 12, 15, 18, 21, 24)] + ["TP.HPBITABLO4.%d" % i for i in (1, 3, 8, 13, 16, 21)]
OUT_FAIZMEV = os.path.join(os.path.dirname(__file__), "..", "data", "faizmevduat.json")
KREDI_FAIZ = ["TP.KTF10", "TP.KTF11", "TP.KTF12", "TP.KTF17"]  # ihtiyaç, taşıt, konut, ticari (TL, akım, %, haftalık)
KREDI_FAIZ += ["TP.TRY.MT0%d" % i for i in range(1, 7)]  # TL mevduat akım faizi: 1 ay, 3 ay, 6 ay, 1 yıl, 1 yıl+, toplam
# Azami faizler (aylık, fiilen uygulanan): TL mevduat tüm bankalar .S (bie_mt210as), kamu bankaları .K (bie_mt210ak), işletme kredisi (bie_kt210aisl)
AZAMI_FAIZ = ["TP.TRY.MT0%d.%s" % (i, x) for x in "SK" for i in range(1, 6) if (i, x) != (1, "S")] + ["TP.IKF.7"]  # MT01.S sayfadan kaldırıldı (kullanıcı isteği 24.12.2026)
REESKONT = ["TP.REESAVANS.RIO", "TP.REESAVANS.AFO"]  # reeskont iskonto oranı, avans faiz oranı (bie_reesavans, günlük, 1990'dan)
OUT_KART = os.path.join(os.path.dirname(__file__), "..", "data", "kart.json")
KART_IDS = [1] + list(range(2, 26)) + [49, 50]  # 1 toplam, 2–25 ve 49 sektörler, 50 internet (bilgi için)
OUT_SWAPBIST = os.path.join(os.path.dirname(__file__), "..", "data", "swapbist.json")
OUT_UZLAS = os.path.join(os.path.dirname(__file__), "..", "data", "uzlasmali.json")
OUT_ENERJI = os.path.join(os.path.dirname(__file__), "..", "data", "enerji.json")
ENERJI = {"u": "TP.ELEKTUKETIM.URT", "n": "TP.ELEKTUKETIM.URTYMZ", "y": "TP.ELEKTUKETIM.URTYB", "i": "TP.ELEKTUKETIM.ITH", "x": "TP.ELEKTUKETIM.IHR", "t": "TP.ELEKTUKETIM.TKT1"}
OUT_NETF = os.path.join(os.path.dirname(__file__), "..", "data", "netfonlama.json")
# Net fonlama kırılımı (bie_apifon, iş günü, milyon TL): A = fi + fa + fb + fc, B = si + sk + sl, n = A − B
NETF = {"fi": "TP.APIFON1.IHA", "fa": "TP.APIFON1.KOT.A", "fb": "TP.APIFON1.KOT.B", "fc": "TP.APIFON1.KOT.C",
        "si": "TP.APIFON2.IHA", "sk": "TP.APIFON2.KOT", "sl": "TP.APIFON2.LIK", "n": "TP.APIFON3"}
UZLAS = {"b": "TP.TLUZVADDOV.S1", "c": "TP.TLUZVADDOV.S2"}  # BIST VİOP, TCMB nezdinde TL uzlaşmalı vadeli döviz satım işlemleri (milyon $, iş günü)
OUT_BISTREPO = os.path.join(os.path.dirname(__file__), "..", "data", "bistrepo.json")
BISTREPO = {"v": "TP.IHBAP", "r": "TP.AOFOBAP"}  # BIST gecelik repo: işlem hacmi (TL), ağırlıklı ortalama faiz (%), iş günü
OUT_ODEMELER = os.path.join(os.path.dirname(__file__), "..", "data", "odemeler.json")
ODEMELER = {"c": "TP.HARICCARIACIK.K1", "e": "TP.HARICCARIACIK.K7", "g": "TP.HARICCARIACIK.K8", "n": "TP.HARICCARIACIK.K9", "h": "TP.HARICCARIACIK.K10", "a": "TP.HARICCARIACIK.K4"}  # aylık, milyon $: cari, enerji net, altın ve enerji hariç, altın net (denklik için)
OUT_YDB = os.path.join(os.path.dirname(__file__), "..", "data", "yurtdisiborc.json")
YDB = {"ag": "TP.TODEAPARA.A122", "ab": "TP.TODEAPARA.A132", "ad": "TP.TODEAPARA.A142", "fg": "TP.TODEDFAIZ.A1122", "fb": "TP.TODEDFAIZ.A1132", "fd": "TP.TODEDFAIZ.A1142"}  # tahvil ana para / faiz ödemeleri, aylık, milyon $
OUT_ODAYR = os.path.join(os.path.dirname(__file__), "..", "data", "odemelerayr.json")
ODAYR = ["Q1", "Q4", "Q20", "Q68", "Q92", "Q99", "Q101", "Q102", "Q114", "Q214", "Q136", "Q204", "Q210"]  # bie_odeayrsunum6 ayrıntılı sunum, aylık, milyon $
OUT_DOVIZ = os.path.join(os.path.dirname(__file__), "..", "data", "doviz.json")
# Bankaların TL karşılığı döviz işlem hacimleri (bie_tldov, milyon $, iş günü): 1–4 karşı taraflar, 5 toplam
DOVIZ = {}
for _m, _t in (("s", "SPT"), ("f", "FWD"), ("w", "SWP")):
    for _i in range(1, 5):
        DOVIZ[f"{_m}{_i}"] = f"TP.TLDOV0{_i}.{_t}"
    DOVIZ[f"{_m}t"] = f"TP.TLDOV05.{_t}"
DOVIZ["et"] = "TP.TLDOV06.EFK"  # efektif işlemler, yalnızca toplam (19.12.2026)


def monthly_avg(daily):
    groups = {}
    for d, v in daily.items():
        groups.setdefault(dt.date(d.year, d.month, 1), []).append(v)
    return {m: sum(v) / len(v) for m, v in groups.items()}

# Seri kodları (skill: onaylanmış formüller)
WEEKLY = {"tot": "TP.AB.TOPLAM", "gold": "TP.AB.C1", "fx": "TP.AB.C2", "a11": "TP.BL0021"}  # haftalık (Cuma), milyon $; a11 fiziki altın (safi gram, 2013'ten düzenli) → Brüt rezervde fiyat/miktar ayrımı
DAILY_TO_WEEKLY = {"A02": "TP.AB.A02", "A10": "TP.AB.A10", "A13": "TP.AB.A13", "usd": "TP.DK.USD.A.YTL"}  # iş günü -> haftanın son değeri, Cuma etiketli
DAILY = {"px": "TP.ALTINPIYASA.KAP03"}  # BİST altın USD/ons, iş günü

START = dt.date(1987, 12, 1)
PX_START = dt.date(2018, 7, 1)


def fetch(code, start, end):
    q = f"series={code}&startDate={start:%d-%m-%Y}&endDate={end:%d-%m-%Y}&type=json"
    last_err = None
    for base in BASES:
        req = urllib.request.Request(base + q, headers={"key": KEY, "User-Agent": "evds-site"})
        for attempt in range(5):  # EVDS zaman zaman TLS el sıkışmasında takılıyor (18.12.2026): 5 deneme, artan bekleme
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    body = r.read().decode("utf-8")
                return json.loads(body).get("items", [])
            except Exception as e:  # noqa: BLE001
                last_err = e
                time.sleep((5, 15, 30, 60, 90)[attempt])
    raise RuntimeError(f"{code} alınamadı: {last_err}")


def parse_date(item):
    t = str(item.get("Tarih", ""))
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%Y-%m"):
        try:
            return dt.datetime.strptime(t, fmt).date()
        except ValueError:
            pass
    mq = re.match(r"^(\d{4})-Q([1-4])$", t)  # üç aylık seriler ("2026-Q2") → çeyreğin son günü
    if mq:
        y, q = int(mq.group(1)), int(mq.group(2))
        return (dt.date(y + (q == 4), q * 3 % 12 + 1, 1) - dt.timedelta(days=1))
    if item.get("UNIXTIME"):
        u = item["UNIXTIME"]
        u = u.get("$numberLong", u) if isinstance(u, dict) else u
        return dt.datetime.utcfromtimestamp(int(u)).date()
    return None


def series(code, start, end, chunk_years=2):
    # EVDS bir istekte en fazla ~1000 gözlem döndürüyor; günlük seriler 2 yıllık parçalarla çekilir.
    col = code.replace(".", "_")
    out = {}
    s = start
    while s <= end:
        e = min(dt.date(s.year + chunk_years, s.month, 1) - dt.timedelta(days=1), end)
        for it in fetch(code, s, e):
            d, v = parse_date(it), it.get(col)
            if d is None or v in (None, "", "null"):
                continue
            try:
                out[d] = float(v)
            except ValueError:
                pass
        s = e + dt.timedelta(days=1)
    return out


def to_friday_weekly(daily):
    """Her ISO haftasının son gözlemini o haftanın Cuma tarihiyle etiketler."""
    weeks = {}
    for d in sorted(daily):
        fri = d + dt.timedelta(days=(4 - d.weekday()))
        weeks[fri] = daily[d]
    return weeks


def pairs(m):
    return [[d.isoformat(), round(v, 4)] for d, v in sorted(m.items())]


def main():
    if not KEY:
        print("EVDS_API_KEY tanımlı değil; veri çekilmedi.", file=sys.stderr)
        sys.exit(2)
    today = dt.date.today()
    # TCMB kurları bir gün önceden ilan edilir ve Actions UTC saatinde çalışır; bitişi ileri al ki en son tarih kaçmasın
    end = today + dt.timedelta(days=7)
    data = {}
    for k, code in WEEKLY.items():
        data[k] = series(code, START, today, chunk_years=15)
    raw_daily = {}
    for k, code in DAILY_TO_WEEKLY.items():
        raw_daily[k] = series(code, START, end)
        w = to_friday_weekly(raw_daily[k])
        data[k] = {d: v for d, v in w.items() if d <= today}
    for k, code in DAILY.items():
        data[k] = series(code, PX_START, end)
    for k, v in data.items():
        if not v:
            raise RuntimeError(f"{k} boş geldi")
        print(f"{k}: {len(v)} gözlem, son {max(v)}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {k: pairs(v) for k, v in data.items()}}, f, separators=(",", ":"))
    lik = {k: series(code, LIK_START, end) for k, code in LIKIDITE.items()}
    for k, v in lik.items():
        if not v:
            raise RuntimeError(f"likidite {k} boş geldi")
        print(f"likidite {k}: {len(v)} gözlem, son {max(v)}")
    with open(OUT_LIK, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {k: pairs(v) for k, v in lik.items()}}, f, separators=(",", ":"))
    cek = {k: series(code, CEK_START, today, chunk_years=15) for k, code in CEK.items()}
    for k, v in cek.items():
        if not v:
            raise RuntimeError(f"cek {k} boş geldi")
        print(f"cek {k}: {len(v)} gözlem, son {max(v)}")
    with open(OUT_CEK, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {k: pairs(v) for k, v in cek.items()}}, f, separators=(",", ":"))
    altin = {
        "kg": series(ALTIN_KG, ALTIN_START, today, chunk_years=15),
        "px": monthly_avg(data["px"]),
        "usd": monthly_avg(raw_daily["usd"]),
        # Parasal olmayan altın (ödemeler dengesi, aylık, milyon $): ihracat, ithalat, net
        "ix": series("TP.HARICCARIACIK.K2", dt.date(1996, 1, 1), today, chunk_years=15),
        "im": series("TP.HARICCARIACIK.K3", dt.date(1996, 1, 1), today, chunk_years=15),
        "nt": series("TP.HARICCARIACIK.K4", dt.date(1996, 1, 1), today, chunk_years=15),
    }
    for d, v in altin["nt"].items():
        if d in altin["ix"] and d in altin["im"] and abs(altin["ix"][d] - altin["im"][d] - v) > 2:
            raise RuntimeError(f"altin net denkliği tutmuyor: {d}")
    for k, v in altin.items():
        if not v:
            raise RuntimeError(f"altin {k} boş geldi")
        print(f"altin {k}: {len(v)} gözlem, son {max(v)}")
    # Parasal olmayan altın ithalatı, ülke dağılımı (bie_auithulke, aylık, bin $, 2017'den)
    ulke = {k: series("TP.AUITHULKE." + k, dt.date(2017, 1, 1), today, chunk_years=20) for k in ALTIN_ULKE}
    print(f"altin ulke: {len(ulke)} seri, bos {[k for k, v in ulke.items() if not v]}")
    with open(OUT_ALTIN, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {k: pairs(v) for k, v in altin.items()},
                   "ulke": {k: pairs(v) for k, v in ulke.items()}}, f, separators=(",", ":"))
    # Kur: USD/TRY ve EUR/TRY günlük (TCMB döviz alış); sepet kur = (USD + EUR) / 2 ve yıllıklandırma sayfada hesaplanır
    eur = series("TP.DK.EUR.A.YTL", dt.date(1999, 1, 1), end)
    if not eur:
        raise RuntimeError("kur eur boş geldi")
    with open(OUT_KUR, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {"usd": pairs(raw_daily["usd"]), "eur": pairs(eur)}}, f, separators=(",", ":"))
    print(f"kur eur: {len(eur)} gözlem, son {max(eur)}")
    print(f"kur usd: {len(raw_daily['usd'])} gözlem, son {max(raw_daily['usd'])}")
    kay = {k: {d: v for d, v in raw_daily[k].items() if KAYNAK_START <= d <= today} for k in ("A02", "A10", "usd")}
    for k, code in KAYNAK_EXTRA.items():
        kay[k] = series(code, KAYNAK_START, today)
    for k, code in SWAP.items():
        kay[k] = series(code, SWAP_START, today)
    # Net uluslararası rezervler, TCMB tanımı (bie_abstc2, haftalık Cuma, bin TL)
    kay["N06"] = series("TP.AB.N06", KAYNAK_START, today, chunk_years=15)
    # Yabancı MB swapları için Uluslararası Rezervler ve Döviz Likiditesi tablosu (aylık, milyon $)
    # rk = 2.2.1 kısa pozisyonlar (negatif); swAm = yurt içi alım yönlü swap stoku, ay sonu (her ayın son iş günü)
    kay["rk"] = series("TP.DOVVARNC.K15", SWAP_START, today, chunk_years=40)
    k14 = series("TP.DOVVARNC.K14", SWAP_START, today, chunk_years=40)
    k19 = series("TP.DOVVARNC.K19", SWAP_START, today, chunk_years=40)
    for m, v in k14.items():
        if m in kay["rk"] and abs(v - (kay["rk"][m] + k19.get(m, 0.0))) > 1:
            raise RuntimeError(f"rezerv tablosu denkliği tutmadı {m}: 2.2={v} 2.2.1+2.2.2={kay['rk'][m] + k19.get(m, 0.0)}")
    swam = {}
    for d in sorted(kay["swA"]):
        swam[dt.date(d.year, d.month, 1)] = kay["swA"][d]
    kay["swAm"] = swam
    # Altın swapları ay sonu stoku: yabancı MB hesabında düşülmez (25.12.2026)
    for k, code in (("g6m", "TP.SWAPTEKTAR.SWAPASTOKUSDTUTAR"), ("g14m", "TP.SWAPTEKTAR.SWAPXALIMSTOKUSDTUTAR")):
        g = series(code, SWAP_START, today)
        kay[k] = {dt.date(d.year, d.month, 1): g[d] for d in sorted(g)}
    lm = max(kay["rk"])
    print(f"yabancı MB swapları {lm:%Y-%m}: {-kay['rk'][lm] - swam.get(lm, 0.0) + kay['g6m'].get(lm, 0.0) + kay['g14m'].get(lm, 0.0):.1f} milyon $")
    for k, v in kay.items():
        if not v:
            raise RuntimeError(f"kaynak {k} boş geldi")
        print(f"kaynak {k}: {len(v)} gözlem, son {max(v)}")
    with open(OUT_KAYNAK, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {k: pairs(v) for k, v in kay.items()}}, f, separators=(",", ":"))
    # Kamu döviz mevduatı (analitik bilanço P.1ba, TP.AB.A13, bin TL) ve USD/TL — kamu-mevduat sayfası
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "kamumevduat.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {"A13": pairs(kay["A13"]), "usd": pairs(kay["usd"]),
                              # TL düğmesi (15.12.2026): P.2Bb Kamu Mevduatı TP.AB.A25 (bin TL, iş günü; ~%99,9 Hazine)
                              "A25": pairs(series("TP.AB.A25", dt.date(2015, 1, 1), today))}}, f, separators=(",", ":"))
    # BIST swap piyasası stoku (milyon $, iş günü)
    sb = series("TP.SWAPTEKTAR.BISWAPSTOKUSDTUTAR", SWAP_START, today)
    if not sb:
        raise RuntimeError("swap-bist stok boş geldi")
    print(f"swap-bist stok: {len(sb)} gözlem, son {max(sb)}")
    with open(OUT_SWAPBIST, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {"stk": pairs(sb)}}, f, separators=(",", ":"))
    # Altın swapları (bir bacağı altın, TCMB taraflı; milyon $, iş günü) + BİST ons fiyatı (USD) → swap-altin sayfası
    # g6 TL karşılığı altın swap piyasası stoku, g14 altın karşılığı TL swap ihaleleri alım yönlü stok,
    # g16 altın karşılığı TL swap ihaleleri satım yönlü stok (TCMB altın verir), g18 döviz karşılığı altın swap stoku (net alım)
    GOLDSW = {"g6": "TP.SWAPTEKTAR.SWAPASTOKUSDTUTAR", "g14": "TP.SWAPTEKTAR.SWAPXALIMSTOKUSDTUTAR",
              "g16": "TP.SWAPTEKTAR.SWAPXSATIMSTOKUSDTUTAR", "g18": "TP.SWAPTEKTAR.SWAPDSTOKUSDTUTAR", "px": "TP.ALTINPIYASA.KAP03",
              # aynı swapların günlük yeni işlem tutarları (stokla birlikte vadesi dolanı verir)
              "f5": "TP.SWAPTEKTAR.SWAPAUSDTUTAR", "f13": "TP.SWAPTEKTAR.SWAPXALIMUSDTUTAR",
              "f15": "TP.SWAPTEKTAR.SWAPXSATIMUSDTUTAR", "f17": "TP.SWAPTEKTAR.SWAPDUSDTUTAR"}
    gs = {k: series(c, SWAP_START, today) for k, c in GOLDSW.items()}
    # Haftalık vaziyet (Cuma, safi gram): A11 uluslararası standartta altın, P3232 ZK altını, P3213 bankaların altın mevduatı,
    # P32122 teminat altını → "TCMB'nin kendi altını" (kullanıcı onayı 05.12.2026)
    for k, c in {"wa": "TP.BL0021", "wz": "TP.BL0891", "wb": "TP.BL137", "wt": "TP.BL128"}.items():
        gs[k] = series(c, SWAP_START, today, chunk_years=15)
    # Uluslararası Rezervler tablosu (aylık, ay sonu, milyon $): II.3.e diğer borç hesapları (K40) ve II.3.f diğer alacak
    # hesapları (K44) → yurt dışı altın swapları = K44 − g16 − g18 (ay sonu); kullanıcı onayı 06.12.2026
    # aylık vaziyet (ay sonu, safi gram) → Satış ve swap sekmesinin aylık görünümü
    for k, c in {"k40": "TP.DOVVARNC.K40", "k44": "TP.DOVVARNC.K44", "ma": "TP.BL0021.A", "mz": "TP.BL0891.A",
                 "mb": "TP.BL137.A", "mt": "TP.BL128.A", "k10": "TP.REZVARPD.K10", "yba": "TP.BL142.A", "nsa": "TP.BL0451.A",
                 "hza": "TP.BL0823.A", "hz0a": "TP.BL1111.A", "mdn": "TP.URALTIN.ALTINKG"}.items():  # Hazine altını ay sonu; maden firmalarının altın üretimi (kg)
        gs[k] = series(c, dt.date(2019, 1, 1), today, chunk_years=40)
    # Altının brüt rezervdeki payı (Altın stoku görünümü, 23.12.2026): haftalık altın ve döviz rezervi, milyon $
    # hz Hazine'nin altın mevduatı (P3112, 2021-12-31'den), yb yurt dışı bankalar altını (P4.2, 2023 sonundan) — bilgi satırları, safi gram
    # hz0 Hazine altınının 31.12.2021 öncesindeki satırı; mk1-3 bankalardaki altın hesapları (gerçek, tüzel, yurt dışı yerleşik; milyon $, 2024-06'dan)
    for k, c in {"c1": "TP.AB.C1", "c2": "TP.AB.C2", "hz": "TP.BL0823", "yb": "TP.BL142", "hz0": "TP.BL1111", "ns": "TP.BL0451",
                 "mk1": "TP.HPBITABLO4.7", "mk2": "TP.HPBITABLO4.12", "mk3": "TP.HPBITABLO4.20"}.items():
        gs[k] = series(c, dt.date(2020, 12, 1), today, chunk_years=15)
    for k, v in gs.items():
        if not v:
            raise RuntimeError(f"swap-altin {k} boş geldi")
        print(f"swap-altin {k}: {len(v)} gözlem, son {max(v)}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "swapaltin.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in gs.items()}}, f, separators=(",", ":"))
    # Mevduat (haftalık, Cuma): TL bin TL, YP milyon $; kırılımların toplamı toplama eşit olmalı
    mv = {}
    for code in MEVDUAT:
        mv[code] = series(code, MEVDUAT_START, today)
        if not mv[code]:
            raise RuntimeError(f"mevduat {code} boş geldi")
    for tot, parts in (("TP.HPBITABLO3.1", MEVDUAT[1:9]), ("TP.HPBITABLO4.1", MEVDUAT[10:])):
        d = max(mv[tot])
        fark = mv[tot][d] - sum(mv[p].get(d, 0) for p in parts)
        print(f"mevduat {tot}: {len(mv[tot])} hafta, son {d}, toplam − kalemler = {fark:.3f}")
        if abs(fark) > 1:
            raise RuntimeError(f"mevduat denkliği tutmuyor: {tot} {d} fark {fark}")
    with open(OUT_MEVDUAT, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in mv.items()}}, f, separators=(",", ":"))
    # Yurt dışı yerleşikler menkul kıymet portföyü (bie_mknethar, haftalık Cuma, milyon $, 11.09.2020'den):
    # stok hisse M1, DİBS M2; haftalık net değişim (fiyat ve kur etkisinden arındırılmış) hisse M7, DİBS M8
    mk = {}
    for code in ("TP.MKNETHAR.M1", "TP.MKNETHAR.M2", "TP.MKNETHAR.M7", "TP.MKNETHAR.M8"):
        mk[code] = series(code, dt.date(2020, 9, 1), today, chunk_years=15)
        if not mk[code]:
            raise RuntimeError(f"menkul {code} boş geldi")
        print(f"menkul {code}: {len(mk[code])} hafta, son {max(mk[code])} = {mk[code][max(mk[code])]}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "menkul.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in mk.items()}}, f, separators=(",", ":"))
    # Yabancı yatırımcı: ÖST ve Eurobond (yabanci sayfası, kullanıcı isteği 25.12.2026; haftalık Cuma, 11.09.2020'den)
    # net değişim M12 ÖST, M22 Eurobond = M23 Hazine (M83 Türk bankalarının yurt dışı şubeleri) + M24 reel + M25 banka + M26 diğer finansal; stok M6, M15 = M16 (M81) + M17 + M18 + M19
    # yabancı payı (yazılı değer): ÖST bie_yiosbayazdeg (milyon TL), Eurobond bie_ebondyazdeg + bie_ydosbayazdeg (milyon $)
    yk = ["TP.MKNETHAR.M" + k for k in ("12", "22", "23", "83", "24", "25", "26", "6", "15", "16", "81", "17", "18", "19")]
    yk += ["TP.EBONDYAZDEG." + k for k in ("ST", "S2", "S228")]
    yk += [f"TP.{g}." + k for g in ("YIOSBAYAZDEG", "YDOSBAYAZDEG") for k in ("S11T", "S17", "S122T", "S36", "S125T", "S55", "S126T", "S74")]
    yb = {}
    for code in yk:
        yb[code] = series(code, dt.date(2020, 9, 1), today, chunk_years=15)
        if not yb[code]:
            raise RuntimeError(f"yabanci {code} boş geldi")
    for tot, parts in (("M22", ("M23", "M24", "M25", "M26")), ("M15", ("M16", "M17", "M18", "M19"))):
        t = yb["TP.MKNETHAR." + tot]
        d = max(t)
        fark = t[d] - sum(yb["TP.MKNETHAR." + p].get(d, 0) for p in parts)
        print(f"yabanci {tot}: {len(t)} hafta, son {d} = {t[d]}, toplam − kalemler = {fark:.3f}")
        if abs(fark) > 1:
            raise RuntimeError(f"yabanci denkliği tutmuyor: {tot} {d} fark {fark}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "yabanci.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in yb.items()}}, f, separators=(",", ":"))
    # Yurt içi yerleşiklerin döviz mevduatı (milyon $, haftalık Cuma) — yurtici-mevduat sayfası
    # stok bie_hpbitablo4 (.2 = .3 gerçek + .8 tüzel, 2024-06'dan); değişim bie_hpbitablo5 (.2 gerçek, .7 tüzel arındırılmış, .12 parite; 2014-02'den)
    ym = {}
    for code in ("TP.HPBITABLO4.2", "TP.HPBITABLO4.3", "TP.HPBITABLO4.8"):
        ym[code] = series(code, dt.date(2024, 6, 1), today, chunk_years=15)
    for code in ("TP.HPBITABLO5.1", "TP.HPBITABLO5.2", "TP.HPBITABLO5.7", "TP.HPBITABLO5.12", "TP.HPBITABLO5.13", "TP.HPBITABLO5.18"):
        ym[code] = series(code, dt.date(2014, 2, 1), today, chunk_years=15)
    for k, v in ym.items():
        if not v:
            raise RuntimeError(f"yurtici-mevduat {k} boş geldi")
    for d, v in ym["TP.HPBITABLO4.2"].items():
        if d in ym["TP.HPBITABLO4.3"] and d in ym["TP.HPBITABLO4.8"] and abs(v - ym["TP.HPBITABLO4.3"][d] - ym["TP.HPBITABLO4.8"][d]) > 1:
            raise RuntimeError(f"yurt içi yerleşik YP denkliği tutmuyor {d}")
    for d, v in ym["TP.HPBITABLO5.1"].items():
        if d in ym["TP.HPBITABLO5.2"] and d in ym["TP.HPBITABLO5.7"] and abs(v - ym["TP.HPBITABLO5.2"][d] - ym["TP.HPBITABLO5.7"][d]) > 1:
            raise RuntimeError(f"arındırılmış değişim denkliği tutmuyor {d}")
    st = sorted(ym["TP.HPBITABLO4.2"])
    if len(st) >= 2 and st[-1] in ym["TP.HPBITABLO5.1"] and st[-1] in ym["TP.HPBITABLO5.12"]:
        fark = ym["TP.HPBITABLO4.2"][st[-1]] - ym["TP.HPBITABLO4.2"][st[-2]] - ym["TP.HPBITABLO5.1"][st[-1]] - ym["TP.HPBITABLO5.12"][st[-1]]
        print(f"yurtici-mevduat {st[-1]}: stok farkı − (arındırılmış + parite) = {fark:.2f}")
    for d, v in ym["TP.HPBITABLO5.12"].items():
        if d in ym["TP.HPBITABLO5.13"] and d in ym["TP.HPBITABLO5.18"] and abs(v - ym["TP.HPBITABLO5.13"][d] - ym["TP.HPBITABLO5.18"][d]) > 1:
            raise RuntimeError(f"parite etkisi denkliği tutmuyor {d}")
    keep = ("TP.HPBITABLO4.3", "TP.HPBITABLO4.8", "TP.HPBITABLO5.2", "TP.HPBITABLO5.7", "TP.HPBITABLO5.12", "TP.HPBITABLO5.13", "TP.HPBITABLO5.18")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "yurticimevduat.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(ym[k]) for k in keep}}, f, separators=(",", ":"))
    # Kredi faizleri (akım, haftalık, 2002'den; haftalık seriler 15 yıllık parçalarla)
    kf = {}
    for code in KREDI_FAIZ:
        kf[code] = series(code, dt.date(2002, 1, 1), today, chunk_years=15)
        if not kf[code]:
            raise RuntimeError(f"kredi faizi {code} boş geldi")
        print(f"kredi faizi {code}: {len(kf[code])} hafta, son {max(kf[code])} = {kf[code][max(kf[code])]}")
    for code in AZAMI_FAIZ:
        kf[code] = series(code, dt.date(2000, 1, 1), today, chunk_years=15)
        if not kf[code]:
            print(f"UYARI azami faiz {code} boş geldi")
    steps = {}  # günlük oranlar: yalnızca değiştiği günler + son gün
    for code in REESKONT:
        r = sorted(series(code, dt.date(1990, 1, 1), today).items())
        if not r:
            print(f"UYARI reeskont/avans {code} boş geldi")
            continue
        steps[code] = pairs({d: v for i, (d, v) in enumerate(r) if i in (0, len(r) - 1) or v != r[i - 1][1]})
    with open(OUT_FAIZMEV, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in kf.items()}, "steps": steps}, f, separators=(",", ":"))
    # Banka ve kredi kartı: işlem adedi (KA) ve harcama tutarı (KT, bin TL), haftalık akım, Mart 2014'ten
    kart = {}
    for i in KART_IDS:
        for pre in ("TP.KKISLADE.KA", "TP.KKHARTUT.KT"):
            c = f"{pre}{i}"
            kart[c] = series(c, dt.date(2014, 1, 1), today, chunk_years=15)
            if not kart[c]:
                raise RuntimeError(f"kart {c} boş geldi")
    for pre in ("TP.KKISLADE.KA", "TP.KKHARTUT.KT"):
        tot = kart[pre + "1"]; d = max(tot)
        s_ = sum(kart[f"{pre}{i}"].get(d, 0) for i in KART_IDS if i not in (1, 50))
        print(f"kart {pre}: {len(tot)} hafta, son {d}, toplam {tot[d]:.0f}, sektörler toplamı {s_:.0f}, fark %{(tot[d] - s_) / tot[d] * 100:.3f}")
    # TÜFE genel endeksi (TÜİK, 2025=100, aylık): kart sayfasında "Gruplara göre" reel yıllık değişim için (22.12.2026)
    kart["TP.TUKFIY2025.GENEL"] = series("TP.TUKFIY2025.GENEL", dt.date(2013, 1, 1), today, chunk_years=40)
    print(f"kart TÜFE: {len(kart['TP.TUKFIY2025.GENEL'])} ay")
    with open(OUT_KART, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in kart.items()}}, f, separators=(",", ":"))

    # Döviz işlemleri: 2002-10'dan, 2 yıllık parçalar; denklik: toplam = 4 karşı taraf toplamı
    dv = {k: series(c, dt.date(2002, 10, 1), today) for k, c in DOVIZ.items()}
    for m in ("s", "f", "w"):
        tot = dv[m + "t"]
        if not tot:
            raise RuntimeError(f"döviz {m} toplam boş geldi")
        # EVDS bazen toplamı karşı taraf kalemlerinden önce yayımlar: son günlerden denkliği tutan ilk güne bak,
        # son 5 günün hiçbirinde tutmuyorsa hata ver
        son = sorted(tot)[-5:][::-1]
        for k, d in enumerate(son):
            fark = tot[d] - sum(dv[f"{m}{i}"].get(d, 0) for i in range(1, 5))
            print(f"döviz {m}: {len(tot)} gün, {d} toplam {tot[d]}, fark {fark:.2f}")
            if abs(fark) <= 1:
                if k:
                    print(f"UYARI döviz {m}: son {k} günde kalemler eksik yayımlanmış")
                break
        else:
            raise RuntimeError(f"döviz {m} denkliği son 5 günde tutmuyor")
    with open(OUT_DOVIZ, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in dv.items()}}, f, separators=(",", ":"))

    # TL uzlaşmalı vadeli döviz satım işlemleri (BIST VİOP 2021'den, TCMB 2023-04'ten)
    uz = {k: series(c, dt.date(2021, 1, 1), today) for k, c in UZLAS.items()}
    for k, v in uz.items():
        if not v:
            raise RuntimeError(f"uzlaşmalı {k} boş geldi")
        print(f"uzlaşmalı {k}: {len(v)} gün, son {max(v)} = {v[max(v)]}")
    with open(OUT_UZLAS, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in uz.items()}}, f, separators=(",", ":"))

    # Net fonlama kırılımı (2011'den) — denklik: Σ fonlama kanalları = TP.APIFON1.TOP, Σ sterilizasyon = TP.APIFON2.TOP, n = A − B
    nf = {k: series(c, LIK_START, today) for k, c in NETF.items()}
    for k, v in nf.items():
        if not v:
            raise RuntimeError(f"net fonlama {k} boş geldi")
    d = max(nf["n"])
    A = sum(nf[k].get(d, 0) for k in ("fi", "fa", "fb", "fc"))
    B = sum(nf[k].get(d, 0) for k in ("si", "sk", "sl"))
    fA, fB, fN = A - lik["A"].get(d, A), B - lik["B"].get(d, B), (A - B) - nf["n"][d]
    print(f"net fonlama: {len(nf['n'])} gün, son {d}: A {A}, B {B}, n {nf['n'][d]} (farklar {fA:.2f} {fB:.2f} {fN:.2f})")
    if max(abs(fA), abs(fB), abs(fN)) > 1:
        raise RuntimeError(f"net fonlama denkliği tutmuyor: {d} farklar {fA} {fB} {fN}")
    with open(OUT_NETF, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in nf.items()}}, f, separators=(",", ":"))

    # Sistemin fonlama ihtiyacı (sfi/, kullanıcı onayı 13.12.2026): SFİ = net API fonlaması + (alım yönlü − satım yönlü swap stoku) × USD/TL
    # Gün başı likidite (24.12.2026): g gün başı toplam likidite, b gün başı bankalar serbest mevduatı (milyon TL, iş günü); hata yayını durdurmaz
    gb = {}
    for k, c in {"g": "TP.PPIGBTL", "b": "TP.PPIBSM"}.items():
        try:
            gb[k] = pairs(series(c, SWAP_START, today))
            print(f"gün başı likidite {k}: {len(gb[k])} gün, son {gb[k][-1] if gb[k] else '-'}")
        except Exception as e:
            print(f"UYARI gün başı likidite {k}: {e}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "sfi.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "series": {"n": pairs({d: v for d, v in nf["n"].items() if d >= SWAP_START}),
                              "swA": pairs(kay["swA"]), "swS": pairs(kay["swS"]),
                              "usd": pairs({d: v for d, v in kay["usd"].items() if d >= SWAP_START}), **gb}}, f, separators=(",", ":"))

    # Serbest mevduat (serbest-mevduat/, kullanıcı isteği 14.12.2026): analitik bilanço P.2Ab Bankalar Mevduatı = P.2Aba Zorunlu karşılıklar bloke + P.2Abb Serbest mevduat (bin TL, iş günü)
    sm = {k: series(c, dt.date(2011, 1, 1), today) for k, c in {"t": "TP.AB.A18", "z": "TP.AB.A19", "s": "TP.AB.A20"}.items()}
    d = max(set(sm["t"]) & set(sm["z"]) & set(sm["s"]))
    fS = sm["t"][d] - sm["z"][d] - sm["s"][d]
    print(f"serbest mevduat: {len(sm['t'])} gün, son {d}: A18 {sm['t'][d]} = A19 {sm['z'][d]} + A20 {sm['s'][d]} (fark {fS:.0f})")
    if abs(fS) > 1:
        raise RuntimeError(f"bankalar mevduatı denkliği tutmuyor: {d} fark {fS}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "serbestmevduat.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in sm.items()}}, f, separators=(",", ":"))

    # Para (para/, kullanıcı isteği 14.12.2026): para tabanı, rezerv para, MB parası — analitik bilanço (bin TL, iş günü, 2011'den)
    PARA = {"e": "TP.AB.A17", "b": "TP.AB.A18", "z": "TP.AB.A19", "s": "TP.AB.A20", "fh": "TP.AB.A21", "bd": "TP.AB.A22",
            "rp": "TP.AB.A16", "api": "TP.AB.A24", "km": "TP.AB.A25", "mbp": "TP.AB.A15"}
    pa = {k: series(c, dt.date(2011, 1, 1), today) for k, c in PARA.items()}
    d = max(set.intersection(*[set(v) for v in pa.values()]))
    g = {k: pa[k][d] for k in pa}
    chk = {"A16 = A17 + A18 + A21 + A22": g["rp"] - g["e"] - g["b"] - g["fh"] - g["bd"],
           "A15 = A16 + A24 + A25": g["mbp"] - g["rp"] - g["api"] - g["km"],
           "A18 = A19 + A20": g["b"] - g["z"] - g["s"]}
    print(f"para: son {d}: " + "; ".join(f"{k} fark {v:.0f}" for k, v in chk.items()))
    for k, v in chk.items():
        if abs(v) > 3:
            raise RuntimeError(f"para denkliği tutmuyor: {d} {k} fark {v}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "para.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in pa.items()}}, f, separators=(",", ":"))

    # BIST gecelik repo (27.12.2018'den)
    br = {k: series(c, dt.date(2018, 12, 1), today) for k, c in BISTREPO.items()}
    for k, v in br.items():
        if not v:
            raise RuntimeError(f"bist repo {k} boş geldi")
        print(f"bist repo {k}: {len(v)} gün, son {max(v)} = {v[max(v)]}")
    with open(OUT_BISTREPO, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in br.items()}}, f, separators=(",", ":"))

    # Ödemeler dengesi: cari işlemler, enerji net, altın ve enerji hariç (aylık, 1996'dan); denklik h = c − altın net − enerji net
    od = {k: series(c, dt.date(1996, 1, 1), today, chunk_years=40) for k, c in ODEMELER.items()}
    for k, v in od.items():
        if not v:
            raise RuntimeError(f"ödemeler {k} boş geldi")
    d = max(od["c"])
    fark = od["h"][d] - (od["c"][d] - od["a"][d] - od["e"][d])
    print(f"ödemeler: {len(od['c'])} ay, son {d}, cari {od['c'][d]}, denklik farkı {fark:.2f}")
    if abs(fark) > 1:
        raise RuntimeError(f"ödemeler denkliği tutmuyor: {d} fark {fark}")
    with open(OUT_ODEMELER, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in od.items()}}, f, separators=(",", ":"))

    # Yurt dışı borçlanma senedi (tahvil) ana para ve faiz ödemeleri (aylık, 1998-12'den; boş ay = ödeme yok)
    ydb = {k: series(c, dt.date(1998, 12, 1), today, chunk_years=40) for k, c in YDB.items()}
    for k, v in ydb.items():
        if not v:
            raise RuntimeError(f"yurt dışı borç {k} boş geldi")
        print(f"yurt dışı borç {k}: {len(v)} ay, son {max(v)} = {v[max(v)]}")
    with open(OUT_YDB, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in ydb.items()}}, f, separators=(",", ":"))

    # Ödemeler dengesi ayrıntılı sunum (1984-12'den); denklikler: Q1 = Q4+Q20+Q68+Q92, Q101 = Q102+Q114+Q214+Q136+Q204, Q101 = Q1+Q99+Q210
    oa = {k: series("TP.ODEAYRSUNUM6." + k, dt.date(1984, 12, 1), today, chunk_years=40) for k in ODAYR}
    for k, v in oa.items():
        if not v:
            raise RuntimeError(f"ayrıntılı sunum {k} boş geldi")
    d = max(oa["Q1"])
    g = lambda k: oa[k].get(d, 0)
    f1 = g("Q1") - (g("Q4") + g("Q20") + g("Q68") + g("Q92"))
    f2 = g("Q101") - (g("Q102") + g("Q114") + g("Q214") + g("Q136") + g("Q204"))
    f3 = g("Q101") - (g("Q1") + g("Q99") + g("Q210"))
    print(f"ayrıntılı sunum: son {d}, cari {g('Q1')}, finans {g('Q101')}, denklik farkları {f1:.1f} {f2:.1f} {f3:.1f}")
    if max(abs(f1), abs(f2), abs(f3)) > 2:
        raise RuntimeError(f"ayrıntılı sunum denkliği tutmuyor: {d} {f1} {f2} {f3}")
    with open(OUT_ODAYR, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in oa.items()}}, f, separators=(",", ":"))

    # Enerji: TEİAŞ Türkiye elektrik enerjisi (bie_elektuketim, günlük, MWh, 2016'dan; yenilenemez/yenilenebilir 2026-02'den).
    # Depolama şarj/deşarj kullanıcı isteğiyle hariç. Kontroller (uyarı): Üretim ≈ yenilenemez + yenilenebilir (fark = net depolama), Tüketim ≈ Üretim + İthalat − İhracat.
    en = {k: series(c, dt.date(2016, 1, 1), today) for k, c in ENERJI.items()}
    for k, v in en.items():
        if not v:
            raise RuntimeError(f"enerji {k} boş geldi")
    d = max(en["u"])
    g = lambda k: en[k].get(d, 0)
    print(f"enerji: son {d}, üretim {g('u')}, tüketim {g('t')}, kaynak farkı {g('u') - g('n') - g('y'):.1f}, denge farkı {g('t') - (g('u') + g('i') - g('x')):.1f}")
    with open(OUT_ENERJI, "w", encoding="utf-8") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in en.items()}}, f, separators=(",", ":"))

    # Konut ve iş yeri satışları (TÜİK, bie_akonutsat1-4, aylık, adet, 2013'ten); h = ham, a = mevsim ve takvim etkisinden arındırılmış.
    # Denklik (ham): toplam (1) = ilk el (3) + ikinci el (4); ipotekli (2) toplamın içinde.
    ks = {}
    for g, p in (("k", "K"), ("i", "")):
        for n in (1, 2, 3, 4):
            ks[f"{g}{n}h"] = series(f"TP.AKONUTSAT{n}.{p}TRTOPLAM", dt.date(2013, 1, 1), today, chunk_years=40)
            ks[f"{g}{n}a"] = series(f"TP.AKONUTSAT{n}.{'KMA' if p else 'MA'}", dt.date(2013, 1, 1), today, chunk_years=40)
    for k, v in ks.items():
        if not v:
            raise RuntimeError(f"konut {k} boş geldi")
    for g in ("k", "i"):
        d = max(ks[f"{g}1h"])
        f = ks[f"{g}1h"][d] - ks[f"{g}3h"].get(d, 0) - ks[f"{g}4h"].get(d, 0)
        print(f"konut/iş yeri {g}: son {d}, toplam {ks[f'{g}1h'][d]}, denklik farkı {f}")
        if abs(f) > 1:
            raise RuntimeError(f"konut satış denkliği tutmuyor: {g} {d} {f}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "konut.json"), "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in ks.items()}}, fo, separators=(",", ":"))


    # Tarımsal girdi fiyat endeksi (TÜİK, bie_tarimgfe, aylık, 2020=100; genel endeks 2015'ten, alt kalemler 2020'den).
    tg = {f"g{n}": series(f"TP.TARIMGFE.GK{n}", dt.date(2015, 1, 1), today, chunk_years=40) for n in range(378650484, 378650506)}
    if not tg["g378650484"]:
        raise RuntimeError("tarımsal girdi genel endeksi boş geldi")
    d = max(tg["g378650484"])
    print(f"tarımsal girdi: son {d}, genel {tg['g378650484'][d]}, boş seri {[k for k, v in tg.items() if not v]}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "tarim.json"), "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in tg.items()}}, fo, separators=(",", ":"))
    # Konut fiyat endeksi (bie_kfe, 2010'dan) ve yeni kiracı kira endeksi (bie_ykke, 2018'den); TCMB, aylık; Türkiye + 19 bölge (konut-fiyat sayfası, 19.12.2026)
    REG = ["TR", "TR10", "TR51", "TR31", "TR21", "TR22", "TR32", "TR33", "TR41", "TR42", "TR52", "TR61", "TR62", "TR63", "TR7", "TR8", "TR9", "TRA", "TRB", "TRC"]
    kf = {}
    for t, pre, y0 in (("kfe", "TP.KFE.", 2010), ("ykke", "TP.YKKE.", 2018)):
        for c in REG:
            kf[f"{t}_{c}"] = series(pre + c, dt.date(y0, 1, 1), today, chunk_years=40)
    # TÜFE genel endeksi (TÜİK, 2025=100, aylık) — konut-fiyat sayfasında reel yıllık değişim için (20.12.2026)
    kf["tufe"] = series("TP.TUKFIY2025.GENEL", dt.date(2009, 1, 1), today, chunk_years=40)
    if not kf["kfe_TR"] or not kf["ykke_TR"] or not kf["tufe"]:
        raise RuntimeError("konut fiyat / kira endeksi / TÜFE boş geldi")
    print(f"konut fiyat: son {max(kf['kfe_TR'])} {kf['kfe_TR'][max(kf['kfe_TR'])]}, kira son {max(kf['ykke_TR'])} {kf['ykke_TR'][max(kf['ykke_TR'])]}, boş {[k for k, v in kf.items() if not v]}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "konutfiyat.json"), "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in kf.items()}}, fo, separators=(",", ":"))
    # Carry trade stoku bileşenleri (swap-doviz sayfası, kullanıcı onayı 16.12.2026):
    # uz TP.TLUZVADDOV.S3 TCMB+VİOP TL uzlaşmalı vadeli döviz satış stoku (iş günü, milyon $); fva/fvy TP.FDVY47/50 firmaların türev
    # varlık/yükümlülükleri (aylık, milyon $); di/rp/os TP.MKNETHAR.M2/M3/M6 yurt dışı yerleşiklerin DİBS, ters repo, ÖST stoku (Cuma, milyon $)
    cr = {"uz": series("TP.TLUZVADDOV.S3", dt.date(2021, 1, 1), today)}
    # 19.12.2026 yeni tanım: te teminat (M4), n8/n9/n10/n12 TCMB net değişim (fiyat ve kur arındırılmış, milyon $), dm/db TL mevduat (bin TL), usd kur
    for k, c in (("fva", "TP.FDVY47"), ("fvy", "TP.FDVY50"), ("di", "TP.MKNETHAR.M2"), ("rp", "TP.MKNETHAR.M3"), ("os", "TP.MKNETHAR.M6"),
                 ("te", "TP.MKNETHAR.M4"), ("n8", "TP.MKNETHAR.M8"), ("n9", "TP.MKNETHAR.M9"), ("n10", "TP.MKNETHAR.M10"), ("n12", "TP.MKNETHAR.M12"),
                 ("dm", "TP.HPBITABLO3.21"), ("db", "TP.HPBITABLO3.24"),
                 ("kv", "TP.DIBSVADE.C3.S2"), ("uv", "TP.DIBSVADE.C4.S2")):
        cr[k] = series(c, dt.date(2020, 1, 1), today, chunk_years=15)
        if not cr[k]:
            raise RuntimeError(f"carry {c} boş geldi")
    cr["usd"] = {d: v for d, v in raw_daily["usd"].items() if d >= dt.date(2020, 1, 1)}
    # 19.12.2026 model: TCMB'nin döviz karşılığı altın swap stokları (TL bacağı yok) → TL karşılığı swap = toplam − bunlar
    for k, c in (("g14", "TP.SWAPTEKTAR.SWAPXALIMSTOKUSDTUTAR"), ("g16", "TP.SWAPTEKTAR.SWAPXSATIMSTOKUSDTUTAR"),
                 # 25.12.2026: döviz swapları sekmesi (altın hariç stok, günlük yeni işlemler)
                 ("g6", "TP.SWAPTEKTAR.SWAPASTOKUSDTUTAR"), ("f1", "TP.SWAPTEKTAR.SWAPKUSDTUTAR"), ("f3", "TP.SWAPTEKTAR.BISWAPUSDTUTAR"),
                 ("f7", "TP.SWAPTEKTAR.SWAPPALIMUSDTUTAR"), ("f9", "TP.SWAPTEKTAR.SWAPPSATIMUSDTUTAR"), ("f11", "TP.SWAPTEKTAR.SWAPMUSDTUTAR")):
        cr[k] = series(c, dt.date(2021, 1, 1), today)
        if not cr[k]:
            raise RuntimeError(f"carry {c} boş geldi")
    print("carry: " + ", ".join(f"{k} son {max(v)}={v[max(v)]}" for k, v in cr.items() if v))
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "carry.json"), "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in cr.items()}}, fo, separators=(",", ":"))

    # DİBS elinde tutanlar (bie_dibsyazdeg, yazılı değer, milyon TL, haftalık Cuma, 11.09.2020'den; dibs sayfası, kullanıcı isteği 18.12.2026)
    dc = ["S11", "S12", "S13", "S14", "S15", "S121", "S122", "S1234", "S129", "S1", "S2", "ST"]
    db = {f"TP.DIBSYAZDEG.{k}": series(f"TP.DIBSYAZDEG.{k}", dt.date(2020, 9, 1), today, chunk_years=15) for k in dc}
    S = lambda k: db[f"TP.DIBSYAZDEG.{k}"]
    if not S("S1"):
        raise RuntimeError("DİBS S1 boş geldi")
    for d in S("ST"):
        if all(d in S(k) for k in ("S1", "S2", "S11", "S12", "S13", "S14", "S15")):
            if abs(S("S1")[d] - S("S11")[d] - S("S12")[d] - S("S13")[d] - S("S14")[d] - S("S15")[d]) > 2:
                raise RuntimeError(f"DİBS denkliği S1 = S11+S12+S13+S14+S15 tutmuyor {d}")
            if abs(S("ST")[d] - S("S1")[d] - S("S2")[d]) > 2:
                raise RuntimeError(f"DİBS denkliği ST = S1+S2 tutmuyor {d}")
    d = max(S("S1"))
    print(f"DİBS: son {d}, yerleşik {S('S1')[d]}, yurt dışı {S('S2').get(d)}, toplam {S('ST').get(d)}")
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "dibs.json"), "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in db.items()}}, fo, separators=(",", ":"))

    # TCMB'nin DİBS portföyü (analitik bilanço A.2Aa1 Menkul Kıymetler, TP.AB.A051, bin TL, iş günü, 2011'den; tcmb-menkul sayfası, kullanıcı isteği 18.12.2026)
    tm = {"stk": series("TP.AB.A051", dt.date(2011, 1, 1), today),
          # Sektör kredisi düğmesi (23.12.2026): haftalık Toplam Kredi, öncesi için aylık bankacılık sektörü bilançosu Krediler; GSYH cari, üç aylık (hepsi bin TL)
          "skw": series("TP.HPBITABLO2.22", dt.date(2024, 6, 28), today, chunk_years=15),
          "skm": series("TP.TOP.T18", dt.date(2010, 12, 1), today, chunk_years=40),
          "gdp": series("TP.GSYIH20.BY.B1GQ", dt.date(2010, 1, 1), today, chunk_years=40),
          "krd": series("TP.AB.A06", dt.date(2011, 1, 1), today),  # Kredi düğmesi: A.2Ab Bankacılık Sektörüne Açılan Nakit Krediler (23.12.2026)
          "top": series("TP.AB.A01", dt.date(2011, 1, 1), today),  # A. AKTİF (bilanço toplamı) — oran grafiği
          # İçerik düğmesi: haftalık (Cuma), milyon TL; piyasa değeri = kalan vade ≤1 yıl + >1 yıl
          "kv": series("TP.DIBSVADE.C3.S121", dt.date(2020, 9, 1), today),
          "uv": series("TP.DIBSVADE.C4.S121", dt.date(2020, 9, 1), today),
          "nom": series("TP.DIBSYAZDEG.S121", dt.date(2020, 9, 1), today),
          "pd": series("TP.DIBSPIYDEG.S121", dt.date(2020, 9, 1), today)}
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "tcmbmenkul.json"), "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in tm.items()}}, fo, separators=(",", ":"))

    # Hanehalkı › Varlık (hanehalki/, 21.12.2026): EVDS Finansal Hesaplar, S.14 Hanehalkı, konsolide olmayan stok (bie_finhestnks14, üç aylık, bin TL, 2010-Q4'ten)
    # Denklikler: ZP23 = ZP5 + ZP9 + ZP12 + ZP16 + ZP17 + ZP20 + ZP21 + ZP22; ZP1 = ZP23 − ZP45. Hata sayfanın geri kalanını durdurmaz (yeni seri biçimi; uyarı yazılır).
    try:
        HH = {"p": "ZP5", "b": "ZP9", "k": "ZP12", "h": "ZP16", "f": "ZP17", "s": "ZP20", "t": "ZP21", "da": "ZP22", "tv": "ZP23", "ty": "ZP45", "nf": "ZP1", "bk": "ZP34", "bs": "ZP35", "bu": "ZP36"}
        hh = {k: series("TP.FINHESTNKS14." + c, dt.date(2010, 10, 1), today, chunk_years=40) for k, c in HH.items()}
        # tarih çeyreğin son gününe oturtulur (EVDS çeyrek başını da döndürebilir)
        qe = lambda d: (dt.date(d.year + (d.month > 9), ((d.month - 1) // 3 * 3 + 3) % 12 + 1, 1) - dt.timedelta(days=1))
        hh = {k: {qe(d): v for d, v in m.items()} for k, m in hh.items()}
        d = max(set.intersection(*[set(v) for v in hh.values()]))
        g = {k: hh[k][d] for k in hh}
        # Borçluluk › Genel: krediler (ZP34) = kısa (ZP35) + uzun (ZP36) denkliği; borç ÷ milli gelir BIS hazır serisi (Türkiye ve gelişmekte olan ülkeler)
        f3 = g["bk"] - g["bs"] - g["bu"]
        if abs(f3) > 5:
            raise RuntimeError(f"hanehalkı kredi denkliği tutmuyor: {d} {f3}")
        bi = {}
        try:
            bi = {k: {qe(x): v for x, v in series(c, dt.date(2010, 10, 1), today, chunk_years=40).items()} for k, c in (("gs", "TP.BISTOPKREDI.QTR2"), ("ge", "TP.BISTOPKREDI.Q4T2"))}
            print(f"hanehalkı borç/GSYH (BIS): {len(bi['gs'])} çeyrek, son {max(bi['gs'])} %{bi['gs'][max(bi['gs'])]}")
        except Exception as e:  # noqa: BLE001
            bi = {}
            print(f"UYARI hanehalkı BIS verisi okunamadı: {e}")
        # Net alım / Değer etkisi: Finansal Hesaplar akım tablosu (bie_finhestnks62014, aynı ZP kodları, bin TL)
        ak = {}
        try:
            ak = {"a_" + k: {qe(x): v for x, v in series("TP.FINHESTNKS62014." + HH[k], dt.date(2010, 10, 1), today, chunk_years=40).items()} for k in ("p", "b", "k", "h", "f", "s", "t", "da", "tv")}
            da = max(ak["a_tv"])
            fa = ak["a_tv"][da] - sum(ak["a_" + k][da] for k in ("p", "b", "k", "h", "f", "s", "t", "da"))
            print(f"hanehalkı akım: {len(ak['a_tv'])} çeyrek, son {da}, denklik farkı {fa:.0f}")
            if abs(fa) > 5:
                raise RuntimeError(f"akım denkliği tutmuyor: {fa}")
        except Exception as e:  # noqa: BLE001
            ak = {}
            print(f"UYARI hanehalkı akım verisi okunamadı: {e}")
        # Yurtdışı Pozisyon: UYP portföy varlıkları, hanehalkı (bie_pyasens, üç aylık, milyon $): K8 hisse senedi, K15 bono ve tahvil
        yd = {}
        try:
            yd = {k: {qe(x): v for x, v in series("TP.PYASENS." + c, dt.date(2001, 10, 1), today, chunk_years=40).items()} for k, c in (("yh", "K8"), ("yb", "K15"))}
            print(f"hanehalkı yurt dışı: {len(yd['yh'])} çeyrek, son {max(yd['yh'])}")
        except Exception as e:  # noqa: BLE001
            yd = {}
            print(f"UYARI hanehalkı yurt dışı verisi okunamadı: {e}")
        f1 = g["tv"] - sum(g[k] for k in ("p", "b", "k", "h", "f", "s", "t", "da"))
        f2 = g["nf"] - (g["tv"] - g["ty"])
        print(f"hanehalkı: {len(hh['tv'])} çeyrek, son {d}: toplam varlık {g['tv']:.0f}, denklik farkları {f1:.0f} / {f2:.0f}")
        if abs(f1) > 5 or abs(f2) > 5:
            raise RuntimeError(f"hanehalkı denkliği tutmuyor: {d} {f1} {f2}")
        with open(os.path.join(os.path.dirname(__file__), "..", "data", "hanehalki.json"), "w", encoding="utf-8") as fo:
            json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in {**hh, **yd, **ak, **bi}.items()}}, fo, separators=(",", ":"))
    except Exception as e:  # noqa: BLE001
        print(f"UYARI hanehalkı verisi yazılamadı: {e}")

    # Kredi › Taşıt / Konut (kredi/, 22.12.2026): finansman şirketlerinin taşıt ve konut kredileri (haftalık, bin TL); banka grupları BDDK'dan (fetch_bddk.py update_kredi)
    try:
        kr = {k: series(c, dt.date(2024, 6, 1), today, chunk_years=15) for k, c in {"fst": "TP.HPBITABLO7.6", "fsk": "TP.HPBITABLO7.2"}.items()}
        print(f"kredi: finansman şirketleri {len(kr['fst'])} hafta, son {max(kr['fst'])}")
        with open(os.path.join(os.path.dirname(__file__), "..", "data", "kredi.json"), "w", encoding="utf-8") as fo:
            json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in kr.items()}}, fo, separators=(",", ":"))
    except Exception as e:  # noqa: BLE001
        print(f"UYARI kredi verisi yazılamadı: {e}")

    # Kartlı ödeme endeksi (odeme-endeksi/, 24.12.2026): BKM Kartmetre, aylık, Nisan 2015 = 100; D1/D2 genel nominal/reel, D3/D4 hanehalkı nominal/reel
    try:
        oe = {c: series(c, dt.date(2015, 4, 1), today, chunk_years=15) for c in ("TP.KARTMETRE.D1", "TP.KARTMETRE.D2", "TP.KARTMETRE.D3", "TP.KARTMETRE.D4")}
        print(f"ödeme endeksi: {len(oe['TP.KARTMETRE.D1'])} ay, son {max(oe['TP.KARTMETRE.D1'])}")
        with open(os.path.join(os.path.dirname(__file__), "..", "data", "odemeendeksi.json"), "w", encoding="utf-8") as fo:
            json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in oe.items()}}, fo, separators=(",", ":"))
    except Exception as e:  # noqa: BLE001
        print(f"UYARI ödeme endeksi verisi yazılamadı: {e}")

    # Döviz depoları (depo/, 24.12.2026): swaptan depoya dönen işlemler (iş günü), TL depoları karşılığı döviz depo ihaleleri (01.2017–03.2019), döviz depo piyasası (günlükten aylık toplam, 1990–10.2018)
    try:
        dp = {k: series(c, dt.date(2021, 1, 1), today) for k, c in {"s": "TP.SWAPTEKTAR.SWAPKPDEPOSTOKUSDTUTAR", "f": "TP.SWAPTEKTAR.SWAPKPDEPOUSDTUTAR"}.items()}
        dp.update({"i%d" % i: series("TP.FXSWAP0%d" % i, dt.date(2017, 1, 1), dt.date(2019, 3, 31)) for i in range(1, 6)})
        for k, c in {"p": "TP.DF.DP.HACM", "n": "TP.DF.DP.ADED"}.items():
            m = {}
            for d, v in series(c, dt.date(1990, 11, 1), dt.date(2018, 10, 31)).items():
                m[d.replace(day=1)] = m.get(d.replace(day=1), 0) + v
            dp[k] = m
        print("döviz depoları: " + ", ".join(f"{k} {len(v)} (son {max(v) if v else 'yok'})" for k, v in dp.items()))
        with open(os.path.join(os.path.dirname(__file__), "..", "data", "depo.json"), "w", encoding="utf-8") as fo:
            json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z", "series": {k: pairs(v) for k, v in dp.items()}}, fo, separators=(",", ":"))
    except Exception as e:  # noqa: BLE001
        print(f"UYARI döviz depoları verisi yazılamadı: {e}")

if __name__ == "__main__":
    main()
