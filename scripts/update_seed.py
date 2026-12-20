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
