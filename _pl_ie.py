import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def fetch(url, data=None, headers=None):
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with OPENER.open(req, timeout=30) as resp:
        raw = resp.read(500)
        print("OK", resp.status, url[:90], flush=True)
        print(" ", raw[:160].decode("utf-8", "replace").replace("\n", " "), flush=True)


tests = [
    ("https://bdl.stat.gov.pl/api/v1/subjects?format=json&lang=en&page-size=5", None, None),
    ("https://bestat.statbel.fgov.be/bestat/api/views/?lang=en", None, None),
    ("https://ws.cso.ie/public/api.jsonrpc", json.dumps({"jsonrpc": "2.0", "method": "PxStat.System.Navigation.API.GetNavigation", "params": {"language": "en"}, "id": 1}).encode(), {"Content-Type": "application/json"}),
]
for url, data, headers in tests:
    try:
        fetch(url, data, headers)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:140], url[:80], flush=True)
