"""EPİAŞ Şeffaflık Platformu: gerçek zamanlı üretim ve tüketim (saatlik, MWh) → günlük toplam.
Enerji sayfasında EVDS (TEİAŞ) henüz yayımlamadığı son günler için geçici veri. Kimlik bilgisi
yalnızca repo secret'larından (EPIAS_USER / EPIAS_PASS) okunur; ulaşılamazsa sessizce çıkar."""
import os, json, datetime as dt, urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "epias.json")
PUB = "https://muratkizil555.github.io/evds-site/data/epias.json"


def rows_of(x):
    """eptr2 yanıtı: pandas varsa DataFrame, yoksa sözlük (items listesi)."""
    if x is None:
        return []
    if hasattr(x, "to_dict"):
        return x.to_dict("records")
    if isinstance(x, list):
        return x
    if isinstance(x, dict):
        for k in ("items", "body"):
            v = x.get(k)
            if isinstance(v, list):
                return v
            if isinstance(v, dict):
                r = rows_of(v)
                if r:
                    return r
    return []


def main():
    user, pw = os.environ.get("EPIAS_USER"), os.environ.get("EPIAS_PASS")
    if not user or not pw:
        print("EPİAŞ: kimlik bilgisi yok (EPIAS_USER/EPIAS_PASS), atlandı"); return
    os.environ["EPTR_USERNAME"], os.environ["EPTR_PASSWORD"] = user, pw
    from eptr2 import EPTR2
    e = EPTR2(use_dotenv=False, recycle_tgt=False)
    old = {}
    try:
        with urllib.request.urlopen(PUB, timeout=20) as r:
            old = json.load(r).get("daily", {})
    except Exception as ex:
        print("EPİAŞ: yayındaki dosya okunamadı:", ex)
    today = dt.date.today()
    start = today - dt.timedelta(days=40)
    daily = dict(old)
    for key, call in (("gen", "rt-gen"), ("cons", "rt-cons")):
        d0 = start
        while d0 <= today:
            d1 = min(d0 + dt.timedelta(days=13), today)
            try:
                df = e.call(call, start_date=d0.isoformat(), end_date=d1.isoformat())
            except Exception as ex:
                print(f"EPİAŞ {call} {d0}–{d1} hata:", ex); d0 = d1 + dt.timedelta(days=1); continue
            rows = rows_of(df)
            if not rows:
                print(f"EPİAŞ {call} {d0}–{d1}: satır yok; yanıt anahtarları:", list(df.keys())[:10] if isinstance(df, dict) else type(df))
                d0 = d1 + dt.timedelta(days=1); continue
            if d0 == start:
                print(f"EPİAŞ {call} alanlar:", list(rows[0].keys()))
            agg, cnt = {}, {}
            for r in rows:
                g = str(r.get("date", ""))[:10]
                if not g:
                    continue
                cnt[g] = cnt.get(g, 0) + 1
                a = agg.setdefault(g, {})
                for c, v in r.items():
                    if c in ("date", "time", "hour") or isinstance(v, bool) or not isinstance(v, (int, float)):
                        continue
                    a[c] = a.get(c, 0.0) + float(v)
            for g, a in agg.items():
                rec = daily.setdefault(g, {})
                rec[key] = {c: round(v, 2) for c, v in a.items()}
                rec[key + "_saat"] = cnt[g]
            d0 = d1 + dt.timedelta(days=1)
    keep = sorted(daily)[-120:]
    daily = {k: daily[k] for k in keep}
    last = keep[-1] if keep else None
    with open(OUT, "w", encoding="utf-8") as fo:
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).isoformat(), "daily": daily}, fo, separators=(",", ":"))
    print(f"EPİAŞ: {len(daily)} gün, son {last}:", json.dumps(daily.get(last, {}), ensure_ascii=False)[:600])


if __name__ == "__main__":
    main()
