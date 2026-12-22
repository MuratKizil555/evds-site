"""Giriş sayfasının verisini (data/giris.json) panonun diğer veri dosyalarından derler; EVDS'e bağlanmaz.

Kullanım: python scripts/build_giris.py <veri klasörü>
Yalnızca Giriş'te kullanılan serilerin son dönemi alınır; formüller giris/index.html içindedir.
Bir dosya ya da seri yoksa uyarı yazılır, o satır sayfada "—" kalır; yayın durmaz.
"""
import datetime as dt
import json
import os
import sys

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data")
# giriş anahtarı: (dosya, serinin dosyadaki adı, kaç günlük geçmiş)
D, W, M = 230, 400, 1160
SRC = {
    "A02": ("kaynak", "A02", D), "A10": ("kaynak", "A10", D), "usd": ("kur", "usd", D), "swA": ("kaynak", "swA", D),
    "swS": ("kaynak", "swS", D), "rk": ("kaynak", "rk", M), "px": ("swapaltin", "px", D), "N": ("likidite", "N", D), "R": ("likidite", "R", D),
    "wa": ("swapaltin", "wa", W), "wz": ("swapaltin", "wz", W), "wb": ("swapaltin", "wb", W), "wt": ("swapaltin", "wt", W),
    "tot": ("rezerv", "tot", W), "m7": ("menkul", "TP.MKNETHAR.M7", W), "m8": ("menkul", "TP.MKNETHAR.M8", W),
    # toplam = gerçek + tüzel kişiler (4.2 = 4.3 + 4.8, 5.1 = 5.2 + 5.7; denklik fetch_evds.py'de her çekimde kontrol edilir)
    "yp": ("yurticimevduat", ("TP.HPBITABLO4.3", "TP.HPBITABLO4.8"), W), "yd": ("yurticimevduat", ("TP.HPBITABLO5.2", "TP.HPBITABLO5.7"), W),
    "mf": ("faizmevduat", "TP.TRY.MT02", W), "kf": ("faizmevduat", "TP.KTF10", W), "kt": ("kart", "TP.KKHARTUT.KT1", W),
    "cpi": ("konutfiyat", "tufe", M), "ca": ("odemeler", "c", M), "ks": ("konut", "k1a", M),
}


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
    j = {"updated": max(upd) if upd else "", "series": out, "urdl": {"w": {d: {"k": v["k"]} for d, v in u.get("w", {}).items() if v.get("k") is not None}}}
    json.dump(j, open(os.path.join(DATA, "giris.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print("giriş: " + ", ".join(f"{k} {v[-1][0]}" for k, v in out.items() if v))


if __name__ == "__main__":
    main()
