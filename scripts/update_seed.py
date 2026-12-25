"""data/sinir.json ve data/epias.json → seed/ (artifact derlemesi bu dosyaları gömer).
Yalnızca günlük veri yazılır ("updated" alanı yok) → veri değişmediyse dosya da değişmez, boş commit olmaz.
Yeni dosya eskisinden kısa geçmiş içeriyorsa (kaynağa ulaşılamadı) eski günler korunur."""
import json, os

for name, keep in (("sinir", None), ("epias", 120)):
    src, dst = f"data/{name}.json", f"seed/{name}.json"
    if not os.path.exists(src):
        print(f"SEED {name}: {src} yok, atlandı"); continue
    try:
        with open(dst) as f:
            daily = json.load(f).get("daily", {})
    except Exception:
        daily = {}
    n0 = len(daily)
    with open(src) as f:
        daily.update(json.load(f).get("daily", {}))
    keys = sorted(daily)
    if keep:
        keys = keys[-keep:]
    with open(dst, "w", encoding="utf-8") as f:
        json.dump({"daily": {k: daily[k] for k in keys}}, f, separators=(",", ":"), ensure_ascii=False)
    print(f"SEED {name}: {n0} → {len(keys)} gün, son {keys[-1] if keys else '-'}")


# URDL (haftalık uluslararası rezervler tablosu) ve LBMA AM/PM: aynı anahtarlarla birleştir, eski kayıtlar korunur
for src, dst, keys in (("data/urdl.json", "seed/urdl_haftalik.json", ("w", "m")), ("data/lbma.json", "seed/lbma_altin.json", ("am", "pm"))):
    if not os.path.exists(src):
        print(f"SEED {dst}: {src} yok, atlandı"); continue
    try:
        with open(dst) as f:
            old = json.load(f)
    except Exception:
        old = {}
    with open(src) as f:
        new = json.load(f)
    info = []
    for k in keys:
        m = dict(old.get(k, {})); n0 = len(m); m.update(new.get(k, {}))
        old[k] = dict(sorted(m.items())); info.append(f"{k} {n0} → {len(m)}, son {max(m) if m else '-'}")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(old, f, separators=(",", ":"), ensure_ascii=False)
    print(f"SEED {dst}:", "; ".join(info))


# BDDK haftalık borç verisi (Hanehalkı › Borçluluk): tarih anahtarıyla birleştir, eski haftalar korunur
src, dst = "data/bddkborc.json", "seed/bddk_borc.json"
if os.path.exists(src):
    K = ["kn", "ts", "ih", "kk", "tkn", "tts", "tih", "tkk"]
    rows = {}
    for path in (dst, src):
        try:
            with open(path) as f:
                j = json.load(f)
            rows.update(dict(zip(j["d"], zip(*[j[k] for k in K]))))
        except Exception:
            pass
    keys = sorted(rows)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump({"d": keys, **{k: [rows[x][i] for x in keys] for i, k in enumerate(K)}}, f, separators=(",", ":"))
    print(f"SEED {dst}: {len(keys)} hafta, son {keys[-1] if keys else '-'}")
else:
    print(f"SEED {dst}: {src} yok, atlandı")


# BDDK swap verisi (Döviz swapları › Carry haftalık takip): haftalık pozisyon ve aylık tablo 14 → artifact'e gömülen seed
src = "data/bddkswap.json"
if os.path.exists(src):
    with open(src) as f:
        j = json.load(f)
    for part, key, dst in (("w", "d", "seed/bddkswap_haftalik.json"), ("m", "m", "seed/bddkswap_aylik.json")):
        with open(dst) as f:
            old = json.load(f)
        new = j[part]
        if len(new[key]) >= len(old[key]) and new[key][-1] >= old[key][-1] and set(old) <= set(new):
            with open(dst, "w", encoding="utf-8") as f:
                json.dump(new, f, separators=(",", ":"))
            print(f"SEED {dst}: {len(new[key])} dönem, son {new[key][-1]}")
        else:
            print(f"SEED {dst}: yeni veri eskisinden kısa, atlandı")
else:
    print(f"SEED bddkswap: {src} yok, atlandı")


# Kredi › Taşıt / Konut: banka grupları (fetch_bddk.py update_kredi, seed ile birleşik yazar)
src, dst = "data/bddkkredi.json", "seed/bddk_kredi.json"
if os.path.exists(src):
    new = json.load(open(src, encoding="utf-8"))
    old = json.load(open(dst, encoding="utf-8")) if os.path.exists(dst) else {"d": []}
    if len(new["d"]) >= len(old["d"]):
        json.dump(new, open(dst, "w", encoding="utf-8"), separators=(",", ":"))
        print(f"SEED {dst}: {len(new['d'])} hafta, son {new['d'][-1]}")
else:
    print(f"SEED {dst}: {src} yok, atlandı")


# Giriş: aylık verilerin geldiği gün (build_giris.py kaydı) ve HMB nakit gerçekleşmeleri yayındaki siteden alınır
import urllib.request as _u
_S = "https://muratkizil555.github.io/evds-site/data/"
try:
    gel = json.loads(_u.urlopen(_S + "giris.json", timeout=60).read()).get("gel")
    if gel and set(gel) == {"en", "ca", "ks", "hz"}:
        with open("seed/giris_gel.json", "w", encoding="utf-8") as f:
            f.write(json.dumps(gel, separators=(",", ":")) + "\n")
        print("SEED seed/giris_gel.json:", gel)
    b = _u.urlopen(_S + "hmb_nakit.json", timeout=60).read()
    new, old = json.loads(b), json.load(open("seed/hmb_nakit.json", encoding="utf-8"))
    if new["d"][-1] > old["d"][-1] and set(old["v"]) <= set(new["v"]):
        open("seed/hmb_nakit.json", "wb").write(b)
        print("SEED seed/hmb_nakit.json: son", new["d"][-1])
    # Hazine altın tahvili listesi: yalnızca daha yeni dosya ve eski ihraçların hepsi aynen duruyorsa
    b = _u.urlopen(_S + "altin_tahvil.json", timeout=60).read()
    new, old = json.loads(b), json.load(open("seed/altin_tahvil.json", encoding="utf-8"))
    if new["guncel"] > old["guncel"] and all(x in new["ihrac"] for x in old["ihrac"]):
        open("seed/altin_tahvil.json", "wb").write(b)
        print("SEED seed/altin_tahvil.json:", new["guncel"])
except Exception as e:
    print(f"SEED giriş/HMB: yayındaki siteden okunamadı ({e}), atlandı")
