import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


def walk(url, depth=0):
    try:
        obj = get(url)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:100], url[-60:], flush=True)
        return
    if isinstance(obj, dict) and "variables" in obj:
        return
    for item in obj:
        text = item.get("text") or ""
        low = text.lower()
        ident = item.get("id") or ""
        hit = any(token in low for token in ("expend", "consum", "household", "budget", "izdev", "patēr", "pater"))
        if hit or depth == 0:
            print("  " * depth + ident, text[:120], flush=True)
        if depth < 2 and not ident.lower().endswith(".px") and (hit or depth == 0):
            walk(url.rstrip("/") + "/" + ident, depth + 1)


walk("https://data.stat.gov.lv/api/v1/en/OSP_PUB/VEK")
