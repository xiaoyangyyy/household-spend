import ssl
import urllib.request
from pathlib import Path

import openpyxl
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")

page = "https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/expenditure/datasets/familyspendingworkbook1detailedexpenditureandtrends"
req = urllib.request.Request(page, headers={"User-Agent": UA})
with OPENER.open(req, timeout=60) as resp:
    html = resp.read()
    print("page", resp.status, len(html), flush=True)
(OUT / "uk.html").write_bytes(html)

url = "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/personalandhouseholdfinances/expenditure/datasets/familyspendingworkbook1detailedexpenditureandtrends/fye2025/workbook1detailedexpenditureandtrends.xlsx"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print("xlsx", resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
(OUT / "uk_fs.xlsx").write_bytes(data)
book = openpyxl.load_workbook(OUT / "uk_fs.xlsx", read_only=True, data_only=True)
print("sheets", book.sheetnames)
for name in book.sheetnames[:6]:
    sheet = book[name]
    print("---", name, sheet.max_row, sheet.max_column)
    shown = 0
    for i, row in enumerate(sheet.iter_rows(max_row=12, values_only=True)):
        if any(c is not None and str(c).strip() for c in row):
            print(i, [c for c in row[:8]])
            shown += 1
