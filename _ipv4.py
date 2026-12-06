import socket
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
orig = socket.getaddrinfo


def ipv4(host, port, family=0, type=0, proto=0, flags=0):
    rows = orig(host, port, socket.AF_INET, type, proto, flags)
    return rows


socket.getaddrinfo = ipv4
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://lustat.statec.lu/rest/dataflow/LU1/DSD_EBM@DF_C1305",
    "https://www.statistics.gr/en/statistics/-/publication/SFA05/-",
    "https://www.nsi.bg/en",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            print("OK", resp.status, url[:65], resp.read(40), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:90], url[:55], flush=True)
