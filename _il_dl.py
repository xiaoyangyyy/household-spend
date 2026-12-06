import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.cbs.gov.il/he/publications/doclib/2023/1924_household_income_expenditure_2021/t01_01.pdf"
dest = Path(r"D:\555\household-spend\_probe\il_t01.pdf")
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
