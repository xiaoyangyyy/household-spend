import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.ksh.hu/stadat_files/jov/en/jov0001.csv"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    data = resp.read()
print("bytes", len(data), data[:80], flush=True)
text = data.decode("utf-8-sig", "replace")
print("\n".join(text.splitlines()[:25]))
