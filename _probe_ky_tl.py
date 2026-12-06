# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
PDF = "https://www.eso.ky/storage/page_docums/uploadFilePdf/927/The%20Cayman%20Islands%27%20Household%20Budget%20Survey%202023%20Report%20Final.pdf"
PAGES = (
    "https://www.eso.ky/robots.txt",
    "https://inetl-ip.gov.tl/robots.txt",
    "https://inetl-ip.gov.tl/2023/02/21/household-income-and-expenditure-survey-2011/",
)
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=60) as response:
        return response.status, response.geturl(), response.read()


for url in PAGES:
    try:
        status, final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    text = body.decode("utf-8", "replace")
    print("PAGE", status, len(body), final, flush=True)
    if url.endswith("robots.txt"):
        print(text[:500], flush=True)
        continue
    for href, label in HREF.findall(text):
        low = href.lower()
        if ".pdf" in low or "hies" in low or "xls" in low:
            clean = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", label)).strip()
            print(" ", clean[:80], href[:180], flush=True)

dest = OUT / "ky_hbs2023.pdf"
if not (dest.exists() and dest.stat().st_size > 20000):
    status, final, body = fetch(PDF)
    dest.write_bytes(body)
    print("SAVED", status, len(body), final[:140], flush=True)
else:
    print("HAVE", dest.stat().st_size, flush=True)
