"""assets/lbma.js içindeki /*LBMA-JSON*/null yer tutucusunu veriyle doldurur.
Kullanım: python scripts/embed_lbma.py <hedef lbma.js>  (veri: data/lbma.json, yoksa seed/lbma_altin.json)"""
import json, os, sys
ROOT = os.path.join(os.path.dirname(__file__), "..")
def payload():
    for p in (os.path.join(ROOT, "data", "lbma.json"), os.path.join(ROOT, "seed", "lbma_altin.json")):
        if os.path.exists(p):
            j = json.load(open(p))
            return json.dumps({"am": j.get("am", {}), "last_am": j.get("last_am") or (max(j["am"]) if j.get("am") else None)}, separators=(",", ":"))
    return "null"
if __name__ == "__main__":
    t = sys.argv[1]
    s = open(t, encoding="utf-8").read()
    if "/*LBMA-JSON*/null" in s:
        open(t, "w", encoding="utf-8").write(s.replace("/*LBMA-JSON*/null", payload()))
        print("LBMA gömüldü:", t)
