import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.statssa.gov.za/publications/P0100/P01002022.pdf"
dest = Path(r"D:\555\household-spend\_probe\za_ies.pdf")
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=120) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
from pypdf import PdfReader
reader = PdfReader(dest)
print("pages", len(reader.pages), flush=True)
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 2.1" in text or "Table 2.2" in text or "Table 4.1" in text:
        print("---", i + 1, " ".join(text.split()[:24]))
