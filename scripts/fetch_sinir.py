"""Türkiye'nin Bulgaristan ve Yunanistan hatlarındaki günlük fiziksel elektrik akışları.

Kaynak: Energy-Charts (Fraunhofer ISE) /cbpf API'si — ENTSO-E Şeffaflık Platformu'nun
sınır ötesi fiziksel akış verisi, saatlik GW. Anahtar gerekmez.
İşaret: country=bg sorgusunda "Turkey" serisi pozitif = Bulgaristan'a giriş
(Türkiye'den ihracat), negatif = Bulgaristan'dan çıkış (Türkiye'ye ithalat). Yunanistan aynı.
Doğrulama (18.12.2026): Yunanistan + Bulgaristan'dan gelen ithalat EVDS TP.ELEKTUKETIM.ITH
ile örtüşüyor (07.12.2026: 4.907 ↔ 4.906,96 MWh).

Çıktı data/sinir.json: {"updated":..., "daily":{"YYYY-MM-DD":[bgx,bgm,grx,grm]}} MWh,
gün Türkiye saatiyle (UTC+3); eksik saatli gün (bugün) yazılmaz.
Önceki veri: seed/sinir.json + yayındaki data/sinir.json; son 60 gün yeniden çekilir; geçmiş eksikse 2016'dan yıllık parçalarla doldurulur.
"""
import json, os, sys, time, urllib.request, datetime as dt

API = "https://api.energy-charts.info/cbpf?country={c}&start={s}&end={e}"
PUB = "https://muratkizil555.github.io/evds-site/data/sinir.json"
UA = {"User-Agent": "evds-site (github actions)"}


def get(url, tries=4):
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as ex:  # 429 vb.
            print(f"  deneme {t+1}: {ex}")
            time.sleep(15 * (t + 1))
    return None


def load(path_or_url):
    try:
        if path_or_url.startswith("http"):
            return get(path_or_url, 2) or {}
        with open(path_or_url) as f:
            return json.load(f)
    except Exception:
        return {}


def main():
    daily = {}
    for src in ("seed/sinir.json", PUB):
        daily.update(load(src).get("daily", {}))
    print(f"SINIR önceki gün sayısı: {len(daily)}")

    today = dt.datetime.utcnow() + dt.timedelta(hours=3)
    wins = []
    if len(daily) < 3900:  # geçmiş eksik: 2016'dan yıllık parçalarla doldur
        wins += [(f"{y}-01-01", f"{y}-12-31") for y in range(2016, today.year + 1)]
    wins.append(((today - dt.timedelta(days=60)).date().isoformat(), today.date().isoformat()))
    hours = {}  # (ülke, unix) -> (GW, saat) — pencereler çakışırsa çift sayılmaz
    for (s, e) in wins:
        for c in ("bg", "gr"):
            j = get(API.format(c=c, s=s, e=e))
            if not j:
                print(f"SINIR {c} {s}: veri alınamadı")
                continue
            tr = next((x for x in j.get("countries", []) if x.get("name") == "Turkey"), None)
            if not tr:
                print(f"SINIR {c} {s}: Turkey serisi yok")
                continue
            u = j["unix_seconds"]
            for i, v in enumerate(tr["data"]):
                if v is None:
                    continue
                nx = u[i + 1] if i + 1 < len(u) else u[i] + (u[i] - u[i - 1])
                h = (nx - u[i]) / 3600
                if 0 < h <= 1.01:
                    hours[(c, u[i])] = (v, h)
            time.sleep(5)
    acc = {}
    for (c, t), (v, h) in hours.items():
        k = 0 if c == "bg" else 2
        d = dt.datetime.utcfromtimestamp(t + 3 * 3600).date().isoformat()
        o = acc.setdefault(d, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        if v > 0:
            o[k] += v * h * 1000
        else:
            o[k + 1] += -v * h * 1000
        o[4 + k // 2] += h
    new = 0
    for d, o in acc.items():
        if o[4] < 23.5 or o[5] < 23.5:  # eksik gün (bugün) yazılmaz
            continue
        daily[d] = [round(x, 1) for x in o[:4]]
        new += 1
    if not daily:
        print("SINIR: veri yok, dosya yazılmadı")
        return
    os.makedirs("data", exist_ok=True)
    with open("data/sinir.json", "w") as f:
        json.dump({"updated": dt.datetime.utcnow().isoformat() + "Z",
                   "daily": dict(sorted(daily.items()))}, f, separators=(",", ":"))
    # Artifact'e gömmek için veriyi log'a da yaz (Pages artifact'i buluttan indirilemiyor):
    # satırlar "SINIRB64 <parça>"; birleştirip base64 → gzip → JSON
    import base64, gzip
    raw = json.dumps({"updated": dt.datetime.utcnow().isoformat() + "Z", "daily": dict(sorted(daily.items()))}, separators=(",", ":")).encode()
    b64 = base64.b64encode(gzip.compress(raw, 9)).decode()
    for i in range(0, len(b64), 4000):
        print("SINIRB64", b64[i:i + 4000])
    last = max(daily)
    print(f"SINIR güncellenen gün: {new}, toplam {len(daily)}, son gün {last} {daily[last]}")


if __name__ == "__main__":
    sys.exit(main())
