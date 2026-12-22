"""KAP'taki "Fon Gider Bilgileri" bildirimlerinden dönem ortalama fon büyüklüğü (yıl başından kümülatif; TL).
Kapalı (TEFAS dışı/özel) fonların aylık portföy raporu KAP'ta açık değil; bu ortalama resmi sağlama için kullanılır.
Elle çalışır: Actions › KAP fon raporları. Kaynak: fon sayfasındaki yıl bazında haberler dosyası (zip)."""
import html, io, re, sys, time, zipfile, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (evds-site; aylik fon raporu)", "Accept-Language": "tr"}
TR = str.maketrans("çğıöşüÇĞİÖŞÜâÂîÎ", "cgiosuCGIOSUaAiI")


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120) as r:
        return r.read(), r.headers


def slug(code, name):
    return re.sub(r"[^a-z0-9]+", "-", (code + " " + name).translate(TR).lower()).strip("-")


def main():
    import json, os
    F = {f[0]: f[1] for f in json.load(open(os.path.join(os.path.dirname(__file__), "..", "seed", "kap_fonlar.json"), encoding="utf-8"))["f"]}
    for c in sys.argv[1:]:
        u = f"https://kap.org.tr/tr/fon-bilgileri/ozet/{slug(c, F[c])}"
        try:
            s = get(u)[0].decode("utf-8", "replace")
            m = re.search(r"batch-news/file-by-year/([0-9A-Fa-f]{32})", s) 
            print(c, u, len(s), m and m[1])
            if not m:
                continue
            time.sleep(2)
            b, h = get(f"https://kap.org.tr/tr/api/batch-news/file-by-year/{m[1]}/2026")
            print("  ", len(b), h.get("Content-Type"), h.get("Content-Disposition"), b[:4])
            if b[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(b))
                for i in z.infolist():
                    t = z.read(i).decode("utf-8", "replace")
                    print("     ", i.filename, i.file_size, t[:120].replace("\n", " "))
                    x = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", " ", t, flags=re.S))))
                    for q in re.split(r"(?=Gönderim Tarihi:)", x)[1:]:
                        d = q[16:26]; y = re.search(r"Yıl:\s?(\d*)\s*Periyot:\s?(\d*)", q)
                        o = re.search(r"ORTALAMA FON TOPLAM DEĞERİ\s*([\d.,]+)", q)
                        r = re.search(r"Gecelik Ters Repo Komisyonu\s*([\d.,]+)", q)
                        if o or "ters repo" in q.lower() and "Tadil" in q:
                            print("     ", d, y and y.groups(), "ORT", o and o[1], "O/N repo kom.", r and r[1])
        except Exception as e:
            print("  HATA", c, repr(e))
        time.sleep(2)


main()
