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


obj = get("https://bdl.stat.gov.pl/api/v1/variables/search?format=json&page-size=2&lang=en&name=household")
print(json.dumps(obj["results"][0], ensure_ascii=False)[:1500])
print("---")
var = get("https://bdl.stat.gov.pl/api/v1/variables/4415?format=json&lang=en")
print(json.dumps(var, ensure_ascii=False)[:1500])
