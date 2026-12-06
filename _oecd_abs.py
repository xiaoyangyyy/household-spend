import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")

print("== oecd", flush=True)
url = "https://sdmx.oecd.org/public/rest/dataflow/OECD.SDD.NAD?references=none&detail=allstubs"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(len(data), flush=True)
(OUT / "oecd_flows.xml").write_bytes(data)
text = data.decode("utf-8", errors="replace")
for match in re.finditer(r'id="([^"]+)"[^>]*>\s*<common:Name[^>]*>([^<]*(?:household|Household|COICOP|consumption)[^<]*)</common:Name>', text):
    print(match.group(1), "|", match.group(2)[:140], flush=True)

print("== abs", flush=True)
url = "https://www.abs.gov.au/statistics/economy/finance/household-expenditure-survey-australia-summary-results/latest-release"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    html = resp.read()
    print(resp.status, len(html), resp.geturl()[:100], flush=True)
(OUT / "au.html").write_bytes(html)
page = html.decode("utf-8", errors="replace")
for href in re.findall(r'href="([^"]+)"', page):
    if any(x in href.lower() for x in (".xlsx", ".xls", ".csv", "download")):
        print(href[:180])
