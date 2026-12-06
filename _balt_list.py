import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def show(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        obj = json.loads(resp.read().decode("utf-8"))
    print("==", url.split("/")[-1], len(obj), flush=True)
    for item in obj:
        text = (item.get("text") or "")
        low = text.lower()
        if any(token in low for token in ("expend", "consum", "budget", "household", "kulut", "tarbim", "majapid", "izdev")):
            print(" ", item.get("id"), text[:120])


for url in (
    "https://andmed.stat.ee/api/v1/en/stat/sotsiaalelu",
    "https://andmed.stat.ee/api/v1/en/stat/majandus",
    "https://data.stat.gov.lv/api/v1/en/OSP_PUB/FIN",
    "https://data.stat.gov.lv/api/v1/en/OSP_PUB/VES",
):
    try:
        show(url)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:140], url, flush=True)
