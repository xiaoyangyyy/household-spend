import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.cbs.gov.il/en/publications/pages/2025/household-income-and-expenditure-data-from-the-2022-household-expenditure-survey-general-summary.aspx"
req = urllib.request.Request(url, headers={"User-Agent": UA})
dest = Path(r"D:\555\household-spend\_probe\il.html")
try:
    with OPENER.open(req, timeout=60) as resp:
        data = resp.read()
        print(resp.status, len(data), flush=True)
    dest.write_bytes(data)
except Exception as exc:
    print(type(exc).__name__, str(exc)[:240], flush=True)
