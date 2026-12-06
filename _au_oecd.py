import ssl
import urllib.request
from pathlib import Path

import xlrd
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")

print("== au", flush=True)
url = "https://www.abs.gov.au/statistics/economy/finance/household-expenditure-survey-australia-summary-results/2015-16/65300do001_201516.xls"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
(OUT / "au_hes.xls").write_bytes(data)
book = xlrd.open_workbook(OUT / "au_hes.xls")
print("sheets", book.sheet_names())
sheet = book.sheet_by_index(0)
print("size", sheet.nrows, sheet.ncols)
for r in range(min(18, sheet.nrows)):
    vals = [sheet.cell_value(r, c) for c in range(min(8, sheet.ncols))]
    if any(vals):
        print(r, vals)

print("== oecd", flush=True)
url = (
    "https://sdmx.oecd.org/public/rest/data/"
    "OECD.SDD.NAD,DSD_NAMAIN10@DF_TABLE5_T501,1.0/all"
    "?startPeriod=2022&endPeriod=2022&dimensionAtObservation=AllDimensions&format=csvfile"
)
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/csv,*/*"})
try:
    with OPENER.open(req, timeout=90) as resp:
        chunk = resp.read(800)
        print(resp.status, resp.headers.get("Content-Type"), chunk[:200], flush=True)
except Exception as exc:
    print(type(exc).__name__, str(exc)[:200], flush=True)
