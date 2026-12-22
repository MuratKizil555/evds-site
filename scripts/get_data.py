"""Site yayını için data/ klasörünü hazırlar; EVDS'e bağlanmaz (deploy.yml).

1) "Veriyi güncelle" akışının main dalında sakladığı en yeni "veri" artifact'i indirilir.
2) Sayfaların okuduğu bir dosya orada yoksa yayındaki siteden kopyalanır.
Eksik kalan dosya uyarı olarak yazılır (yeni sayfanın verisi ilk veri akışında gelir). Ana dosyalar hiç
alınamazsa yayın durur; böylece çalışan sitenin üstüne boş site yazılmaz.
"""
import glob
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "data")
SITE = "https://muratkizil555.github.io/evds-site/data/"
MUST = ("rezerv.json", "kaynak.json", "likidite.json", "kur.json", "swapaltin.json")
ELSE = {"giris.json", "kap_fonlar.json", "fkb_tasarruf.json"}  # sonraki adımlar üretir


def gh(*a):
    return subprocess.run(["gh", *a], check=True, capture_output=True, text=True).stdout


def from_artifact():
    repo = os.environ["GITHUB_REPOSITORY"]
    arts = json.loads(gh("api", f"repos/{repo}/actions/artifacts?name=veri&per_page=30"))["artifacts"]
    arts = [a for a in arts if not a["expired"] and a["workflow_run"]["head_branch"] == "main"]
    if not arts:
        print("VERİ: saklanmış veri yok, yayındaki siteden alınacak")
        return
    a = max(arts, key=lambda x: x["created_at"])
    gh("run", "download", str(a["workflow_run"]["id"]), "-R", repo, "-n", "veri", "-D", DATA)
    print(f"VERİ: {a['created_at']} tarihli veri indirildi, {len(os.listdir(DATA))} dosya")


def main():
    os.makedirs(DATA, exist_ok=True)
    try:
        from_artifact()
    except Exception as e:  # noqa: BLE001
        print(f"UYARI veri artifact'i alınamadı: {e} {getattr(e, 'stderr', '') or ''}")
    need = set(MUST) | {"lbma.json", "urdl.json", "kredi.json", "bddkkredi.json"}  # son ikisini Kredi sayfası değişkenle okur
    for p in glob.glob(os.path.join(ROOT, "*", "index.html")):
        if os.path.basename(os.path.dirname(p)) not in ("artifact", "_site"):
            need |= set(re.findall(r"\.\./data/([\w-]+\.json)", open(p, encoding="utf-8").read()))
    for f in sorted(need - ELSE):
        t = os.path.join(DATA, f)
        if os.path.exists(t):
            continue
        try:
            b = urllib.request.urlopen(SITE + f, timeout=60).read()
            json.loads(b)
            open(t, "wb").write(b)
            print(f"VERİ: {f} yayındaki siteden alındı")
        except Exception as e:  # noqa: BLE001
            print(f"::warning::{f} henüz yok ({e}); sıradaki veri akışında gelecek")
    miss = [f for f in MUST if not os.path.exists(os.path.join(DATA, f))]
    if miss:
        sys.exit("Ana veri dosyaları alınamadı, yayın durduruldu: " + ", ".join(miss))


if __name__ == "__main__":
    main()
