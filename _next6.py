import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://datacube.statistics.sk/",
    "https://www.ine.pt/",
    "https://www.data.gv.at/katalog/api/3/action/package_search?q=konsumerhebung&rows=5",
    "https://www.statistik.at/",
    "https://insse.ro/cms/en",
    "https://web.dzs.hr/",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(140)
        print("OK", resp.status, url[:70], raw[:80].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:90], url[:60], flush=True)
