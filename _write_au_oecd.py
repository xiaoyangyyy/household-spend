import csv
import json
import ssl
import urllib.request
from pathlib import Path

import xlrd
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend")
PROBE = ROOT / "_probe"


def get(url, dest, timeout=180):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with OPENER.open(req, timeout=timeout) as resp:
        data = resp.read()
        print(url[:90], resp.status, len(data), flush=True)
    dest.write_bytes(data)
    return data


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(path.name, len(rows), flush=True)


oecd_url = (
    "https://sdmx.oecd.org/public/rest/data/"
    "OECD.SDD.NAD,DSD_NAMAIN10@DF_TABLE5_T501,1.0/"
    "A..S14.S1.P31DC._Z._Z..XDC.V.N.T0117"
    "?startPeriod=2000&endPeriod=2023"
    "&dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
)
try:
    get(oecd_url, PROBE / "oecd_xdc.csv")
except Exception as exc:
    print("oecd filter", type(exc).__name__, str(exc)[:240], flush=True)

detail_url = "https://www.abs.gov.au/statistics/economy/finance/household-expenditure-survey-australia-detailed-expenditure-items/2015-16"
try:
    data = get(detail_url, PROBE / "au_detail.html", timeout=60)
    text = data.decode("utf-8", errors="replace")
    print("detail title hit", "6530" in text, "xls" in text.lower(), flush=True)
except Exception as exc:
    print("au detail", type(exc).__name__, str(exc)[:200], flush=True)

book = xlrd.open_workbook(PROBE / "au_hes.xls")
sheet = book.sheet_by_name("Table 1.1")
years = [sheet.cell_value(4, c) for c in range(1, 8)]
print("years", years)
source_url = (
    "https://www.abs.gov.au/statistics/economy/finance/household-expenditure-survey-australia-summary-results/2015-16/65300do001_201516.xls"
)
rows = []
blocks = [
    (7, 28, "Average weekly expenditure", "Australian dollars"),
    (32, 47, "Proportion of total goods and services expenditure", "%"),
]
for start, end, statistic, unit in blocks:
    for r in range(start, end + 1):
        label = str(sheet.cell_value(r, 0)).strip()
        if not label:
            continue
        for c, year in enumerate(years, start=1):
            cell = sheet.cell(r, c)
            if cell.ctype != xlrd.XL_CELL_NUMBER:
                continue
            rows.append({
                "id": f"AU-HES-{statistic[:3]}-r{r}-c{c}",
                "geo": "Australia",
                "year": year,
                "category": label,
                "statistic": statistic,
                "value": cell.value,
                "unit": unit,
                "frequency": "Survey cycle",
                "source": "abs-hes",
                "table": "65300DO001_201516 Table 1.1",
                "source_url": source_url,
                "authority": "Australian Bureau of Statistics",
                "released": "2017-09-29",
                "text_language": "en",
            })
check = next(r for r in rows if r["category"] == "Food and non-alcoholic beverages" and r["year"] == "2015–16(b)" and r["unit"] == "Australian dollars")
print("au check", check["value"], check["unit"], flush=True)
write_jsonl(ROOT / "au_hes.jsonl", rows)
