"""TÜİK SDMX web servisi (veriportali.tuik.gov.tr › SDMX Web Servis Dokümantasyonu).
API anahtarı yalnızca repo secret TUIK_API_KEY'den okunur; anahtar ve erişim belirteci hiçbir yere yazdırılmaz.
Şimdilik: bağlantıyı sınar ve veri akışı (dataflow) kataloğunu seed/tuik_katalog.json'a yazar
(kimlik, sürüm, Türkçe/İngilizce ad, bağlı DSD) — hangi verilerin gösterileceği bu listeden seçilecek."""
import json, os, sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET

TOKEN_URL = "https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token"
BASE = "https://nsiws.tuik.gov.tr/rest"
NS = {"s": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure",
      "c": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common"}
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def token():
    key = os.environ.get("TUIK_API_KEY", "").strip()
    if not key:
        print("TÜİK: TUIK_API_KEY yok, atlandı"); return None
    body = urllib.parse.urlencode({"grant_type": "password", "client_id": "nsi-ws-consumer", "api_key": key}).encode()
    req = urllib.request.Request(TOKEN_URL, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            j = json.load(r)
    except urllib.error.HTTPError as e:
        print(f"TÜİK: belirteç alınamadı, HTTP {e.code}"); return None
    except Exception as e:
        print("TÜİK: belirteç servisine ulaşılamadı:", type(e).__name__); return None
    t = j.get("access_token")
    print("TÜİK: belirteç alındı" if t else "TÜİK: yanıtta belirteç yok", "· geçerlilik", j.get("expires_in"), "sn")
    return t


def get(path, tok, accept=None):
    h = {"Authorization": "Bearer " + tok}
    if accept:
        h["Accept"] = accept
    req = urllib.request.Request(BASE + path, headers=h)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def main():
    tok = token()
    if not tok:
        return
    try:
        raw = get("/dataflow/TR/all/latest?detail=full", tok)
    except urllib.error.HTTPError as e:
        print(f"TÜİK: katalog alınamadı, HTTP {e.code}"); return
    root = ET.fromstring(raw)
    flows = []
    for df in root.iter("{%s}Dataflow" % NS["s"]):
        names = {n.get(XML_LANG): (n.text or "").strip() for n in df.findall("c:Name", NS)}
        ref = df.find("s:Structure/Ref", NS)
        flows.append({"id": df.get("id"), "v": df.get("version"), "tr": names.get("tr", ""), "en": names.get("en", ""),
                      "dsd": ref.get("id") if ref is not None else None, "dsdv": ref.get("version") if ref is not None else None})
    flows.sort(key=lambda f: f["id"])
    os.makedirs("seed", exist_ok=True)
    with open("seed/tuik_katalog.json", "w", encoding="utf-8") as f:
        json.dump({"flows": flows}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"TÜİK: {len(flows)} veri akışı; örnek:", "; ".join(f"{x['id']} = {x['tr']}" for x in flows[:5]))


if __name__ == "__main__":
    sys.exit(main())
