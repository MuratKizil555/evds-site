"""Tasarruf finansman şirketlerinin toplam alacağı (milyar TL, üç aylık) — Finansal Kurumlar Birliği'nin çeyrek duyuruları.
Konut/taşıt ayrımı yayımlanmaz. Yeni duyuru ana sayfadan bulunur; okunan değer seed/fkb_tasarruf.json'a eklenir. Anahtar gerekmez (robots.txt: Allow /)."""
import html as H
import json
import os
import re
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")
SEED = os.path.join(ROOT, "seed", "fkb_tasarruf.json")
Q = {"ilk": "03", "ikinci": "06", "ucuncu": "09", "yil-sonu": "12", "dorduncu": "12"}


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (evds-site)"}), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h)))


def alacak(t):
    """'alacak büyüklüğü [ise] [yüzde N artışla] X milyar TL' kalıplarından, öncesinde en son adı geçen sektörü tasarruf finansman olan."""
    for m in re.finditer(r"alacak büyüklüğü (?:ise )?(?:yüzde [\d,]+ artışla )?([\d.,]+) milyar", t):
        once = t[max(0, m.start() - 900):m.start()].lower().replace("i̇", "i")
        ad = [x.group(0) for x in re.finditer(r"finansal kiralama sekt|faktoring sekt|(?<!tasarruf )finansman sekt|varlık yönetim|tasarruf finansman", once)]
        if ad and ad[-1] == "tasarruf finansman":
            return float(m.group(1).replace(".", "").replace(",", "."))
    return None


def main():
    d = json.load(open(SEED, encoding="utf-8"))
    try:
        home = get("https://www.fkb.org.tr/")
        for u in sorted(set(re.findall(r'href="([^"]*duyurular/[^"]*(?:konsolide-veri)[^"]*)"', home))):
            y, c = re.search(r"(20\d\d)-yil", u), re.search(r"yil(?:i)?-(ilk|ikinci|ucuncu|dorduncu)-ceyrek|(yil-sonu)", u)
            if not (y and c):
                continue
            k = f"{y.group(1)}-{Q[c.group(1) or c.group(2)]}"
            v = alacak(text(get(u if u.startswith("http") else "https://www.fkb.org.tr" + u)))
            print(f"FKB {k}: {v} (kayıtlı {d.get(k)})")
            son = [d[x] for x in sorted(d) if x < k][-1:]
            if v and k not in d and (not son or .5 < v / son[0] < 2.2):
                d[k] = v
    except Exception as e:  # noqa: BLE001
        print(f"UYARI: FKB okunamadı, kayıtlı veriyle devam: {e}")
    json.dump(dict(sorted(d.items())), open(SEED, "w", encoding="utf-8"), indent=0)


if __name__ == "__main__":
    main()
