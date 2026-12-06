import csv
import ssl
import urllib.request
from collections import Counter
from pathlib import Path

import xlrd
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")

book = xlrd.open_workbook(OUT / "au_hes.xls")
sheet = book.sheet_by_name("Table 1.1")
print("AU", sheet.nrows, sheet.ncols)
for r in range(min(25, sheet.nrows)):
    vals = [sheet.cell_value(r, c) for c in range(min(10, sheet.ncols))]
    print(r, vals)

print("== oecd download", flush=True)
url = (
    "https://sdmx.oecd.org/public/rest/data/"
    "OECD.SDD.NAD,DSD_NAMAIN10@DF_TABLE5_T501,1.0/all"
    "?startPeriod=2022&endPeriod=2022&dimensionAtObservation=AllDimensions&format=csvfile"
)
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/csv,*/*"})
dest = OUT / "oecd_2022.csv"
with OPENER.open(req, timeout=120) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
text = data.decode("utf-8-sig", errors="replace").splitlines()
print("lines", len(text))
print(text[0][:400])
print(text[1][:400] if len(text) > 1 else "")
reader = csv.DictReader(text)
areas = Counter()
exps = Counter()
units = Counter()
n = 0
for row in reader:
    n += 1
    areas[row.get("REF_AREA", "")] += 1
    exps[row.get("EXPENDITURE", "")] += 1
    units[row.get("UNIT_MEASURE", "")] += 1
print("rows", n, "areas", len(areas), "exp", len(exps), "units", units.most_common(8))
print("exp sample", list(exps)[:12])
