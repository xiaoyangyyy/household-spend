import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://psa.gov.ph/statistics/income-expenditure/fies"
req = urllib.request.Request(url, headers={"User-Agent": UA})
dest = Path(r"D:\555\household-spend\_probe\ph.html")
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
text = data.decode("utf-8", errors="replace")
links = sorted(set(re.findall(r'href="([^"]+)"', text)))
for link in links:
    low = link.lower()
    if any(token in low for token in (".xls", ".xlsx", ".csv", "table", "fies")):
        print(link[:220])
