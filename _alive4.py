import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_str_t211?format=JSON&lang=en&geo=LU&coicop=CP01&time=2020"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
try:
    with OPENER.open(req, timeout=25) as resp:
        print("OK", resp.status, resp.read(80), flush=True)
except Exception as exc:
    print("FAIL", type(exc).__name__, str(exc)[:140], flush=True)
