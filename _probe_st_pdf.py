# -*- coding: utf-8 -*-
import ssl
import urllib.parse
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl
from pypdf import PdfReader

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend\_probe")
path = "/phocadownload/userupload/Documentos/Inquéritos/Inquérito aos Orçamentos Familiares -IOF/Inquerito aos orcamentos familiares 2017.pdf"
url = "https://www.ine.st" + urllib.parse.quote(path, safe="/")
dest = ROOT / "st_iof2017.pdf"

request = urllib.request.Request("https://www.ine.st/robots.txt", headers={"User-Agent": "Mozilla/5.0"})
try:
    with OPENER.open(request, timeout=20) as response:
        print(response.read(2500).decode("utf-8", "replace"), flush=True)
except Exception as exc:
    print("robots", type(exc).__name__, flush=True)

print(url, flush=True)
if not dest.exists() or dest.stat().st_size < 10000:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=120) as response:
        data = response.read()
        print("status", response.status, "type", response.headers.get("Content-Type"), "final", response.geturl(), flush=True)
        dest.write_bytes(data)
print("bytes", dest.stat().st_size, flush=True)
head = dest.read_bytes()[:8]
print("head", head, flush=True)
if not head.startswith(b"%PDF"):
    raise SystemExit
reader = PdfReader(str(dest))
print("pages", len(reader.pages), flush=True)
keys = ("despesa", "consumo", "aliment", "orcamento", "orçamento")
for index, page in enumerate(reader.pages[:25]):
    text = page.extract_text() or ""
    low = text.lower()
    hits = [key for key in keys if key in low]
    if hits or index < 6:
        print("---", index + 1, hits, "chars", len(text), flush=True)
        print(text[:500].replace("\n", " | "), flush=True)
