import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.mospi.gov.in/sites/default/files/publication_reports/Final_Report_HCES_2023-24L.pdf"
dest = Path(r"D:\555\household-spend\_probe\in_hces.pdf")
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=120) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
import pdfplumber
pdf = pdfplumber.open(dest)
print("pages", len(pdf.pages), flush=True)
hits = []
for i, page in enumerate(pdf.pages):
    text = page.extract_text() or ""
    if "Table 3.5" in text or "cereals & cereal substitutes" in text:
        hits.append(i)
print("hits", hits[:20], "n", len(hits), flush=True)
