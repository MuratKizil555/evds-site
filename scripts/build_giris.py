"""Giriş sayfasının verisini (data/giris.json) panonun diğer veri dosyalarından derler; EVDS'e bağlanmaz.

Kullanım: python scripts/build_giris.py <veri klasörü>
Yalnızca Giriş'te kullanılan serilerin son dönemi alınır; formüller giris/index.html içindedir.
Bir dosya ya da seri yoksa uyarı yazılır, o satır sayfada "—" kalır; yayın durmaz.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data")
# giriş anahtarı: (dosya, serinin dosyadaki adı, kaç günlük geçmiş)
D, W, M = 400, 400, 1160
SRC = {
    "A02": ("kaynak", "A02", D), "A10": ("kaynak", "A10", D), "usd": ("kur", "usd", D), "swA": ("kaynak", "swA", D),
    "swS": ("kaynak", "swS", D), "rk": ("kaynak", "rk", M), "px": ("swapaltin", "px", D), "N": ("likidite", "N", D), "R": ("likidite", "R", D),
    "N06": ("kaynak", "N06", W), "wa": ("swapaltin", "wa", W), "wz": ("swapaltin", "wz", W), "wb": ("swapaltin", "wb", W), "wt": ("swapaltin", "wt", W),
    "tot": ("rezerv", "tot", W), "m7": ("menkul", "TP.MKNETHAR.M7", W), "m8": ("menkul", "TP.MKNETHAR.M8", W),
    # toplam = gerçek + tüzel kişiler (4.2 = 4.3 + 4.8, 5.1 = 5.2 + 5.7; denklik fetch_evds.py'de her çekimde kontrol edilir)
    "yp": ("yurticimevduat", ("TP.HPBITABLO4.3", "TP.HPBITABLO4.8"), W), "yd": ("yurticimevduat", ("TP.HPBITABLO5.2", "TP.HPBITABLO5.7"), W),
    "mf": ("faizmevduat", "TP.TRY.MT02", W), "kf": ("faizmevduat", "TP.KTF10", W), "kt": ("kart", "TP.KKHARTUT.KT1", W),
    "cpi": ("konutfiyat", "tufe", M), "ca": ("odemeler", "c", M), "ks": ("konut", "k1a", M),
}


LIVE = "https://muratkizil555.github.io/evds-site/data/giris.json"
SEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "seed", "giris_gel.json")
MONTHLY = {"en": "cpi", "ca": "ca", "ks": "ks", "hz": "nd"}  # Giriş satırı -> seri


def arrivals(out):
    """Aylık verinin geldiği gün: son ay önceki yayındakinden yeniyse bugün (TR), değilse eski kayıt aynen kalır."""
    prev = json.load(open(SEED, encoding="utf-8"))
    try:
        live = json.loads(urllib.request.urlopen(LIVE, timeout=60).read()).get("gel") or {}
        for k, v in live.items():
            if v[0] >= prev.get(k, [""])[0]:
                prev[k] = v
    except Exception as e:  # noqa: BLE001
        print(f"UYARI giriş: yayındaki geliş kaydı okunamadı ({e}); seed kullanıldı")
    today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).date().isoformat()
    gel = {}
    for k, s in MONTHLY.items():
        last = out[s][-1][0] if out.get(s) else None
        p = prev.get(k)
        gel[k] = [last, today] if last and (not p or last > p[0]) else (p or [last or "", None])
    return gel


def main():
    files, out, upd = {}, {}, []

    def get(name):
        if name not in files:
            try:
                files[name] = json.load(open(os.path.join(DATA, name + ".json"), encoding="utf-8"))
            except Exception as e:  # noqa: BLE001
                print(f"UYARI giriş: {name}.json okunamadı ({e})")
                files[name] = {}
        return files[name]

    today = dt.date.today()
    for k, (f, s, days) in SRC.items():
        ser = get(f).get("series", {})
        if isinstance(s, tuple):  # iki serinin aynı tarihteki toplamı
            a, b = dict(ser.get(s[0], [])), dict(ser.get(s[1], []))
            rows = [[d, round(a[d] + b[d], 4)] for d in sorted(a) if d in b]
        else:
            rows = ser.get(s)
        if not rows:
            print(f"UYARI giriş: {f}.json içinde {s} yok")
            continue
        lim = (today - dt.timedelta(days=days)).isoformat()
        out[k] = [r for r in rows if r[0] >= lim]
        if get(f).get("updated"):
            upd.append(get(f)["updated"])
    h = get("hmb_nakit")
    if h.get("d"):
        out["nd"] = [[d + "-01", v] for d, v in zip(h["d"], h["v"]["nd"]) if v is not None][-36:]
    u = get("urdl")
    j = {"updated": max(upd) if upd else "", "gel": arrivals(out), "series": out, "urdl": {"w": {d: {"k": v["k"]} for d, v in u.get("w", {}).items() if v.get("k") is not None}}}
    json.dump(j, open(os.path.join(DATA, "giris.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print("giriş, aylık verilerin geldiği gün:", j["gel"])
    print("giriş: " + ", ".join(f"{k} {v[-1][0]}" for k, v in out.items() if v))


if __name__ == "__main__":
    main()
