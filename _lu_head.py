import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://lustat.statec.lu/rest/data/LU1,DSD_EBM@DF_C1305?format=csvfilewithlabels"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.sdmx.data+csv"})
with OPENER.open(req, timeout=40) as resp:
    raw = resp.read(6000)
text = raw.decode("utf-8", "replace")
lines = text.split("\n")
print(lines[0][:200], flush=True)
for line in lines[1:4]:
    print(line[:500], flush=True)
