# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004"
NUM = re.compile(r"\d+\.\d+")
means = []
shares = []
PAGES = {
    1: ("T18.01", ("Union", "Kachin State", "Kayah State", "Kayin State"), "18.01 MONTHLY HOUSEHOLD EXPENDITURE BY STATE AND REGION, 2012"),
    2: ("T18.01", ("Chin State", "Sagaing Division", "Tanintharyi Division", "Bago Division"), "18.01 MONTHLY HOUSEHOLD EXPENDITURE BY STATE AND REGION, 2012"),
    3: ("T18.01", ("Magway Division", "Mandalay Division", "Mon State", "Rakhine State"), "18.01 MONTHLY HOUSEHOLD EXPENDITURE BY STATE AND REGION, 2012"),
    4: ("T18.01", ("Yangon Division", "Shan State", "Ayeyarwady Division", "Nay Pyi Taw"), "18.01 MONTHLY HOUSEHOLD EXPENDITURE BY STATE AND REGION, 2012"),
    5: ("T18.02", ("Union, Urban", "Union, Rural", "Kachin State, Urban", "Kachin State, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    6: ("T18.02", ("Kayah State, Urban", "Kayah State, Rural", "Kayin State, Urban", "Kayin State, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    7: ("T18.02", ("Chin State, Urban", "Chin State, Rural", "Sagaing Division, Urban", "Sagaing Division, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    8: ("T18.02", ("Tanintharyi Division, Urban", "Tanintharyi Division, Rural", "Bago Division, Urban", "Bago Division, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    9: ("T18.02", ("Magway Division, Urban", "Magway Division, Rural", "Mandalay Division, Urban", "Mandalay Division, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    10: ("T18.02", ("Mon State, Urban", "Mon State, Rural", "Rakhine State, Urban", "Rakhine State, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    11: ("T18.02", ("Yangon Division, Urban", "Yangon Division, Rural", "Shan State, Urban", "Shan State, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
    12: ("T18.02", ("Ayeyarwady Division, Urban", "Ayeyarwady Division, Rural", "Nay Pyi Taw, Urban", "Nay Pyi Taw, Rural"), "18.02 MONTHLY EXPENDITURE OF URBAN AND RURAL HOUSEHOLDS BY STATE AND REGION, 2012"),
}


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": "",
        "geo": geo,
        "year": "2012",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "cso-hies",
        "table": table,
        "source_url": PAGE,
        "page": PAGE,
        "authority": "Central Statistical Organization",
        "text_language": "en",
    })


reader = PdfReader(str(ROOT / "_probe" / "mm_hies2012.pdf"))
for index, (table, geos, title) in PAGES.items():
    for raw in (reader.pages[index].extract_text() or "").splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        found = list(NUM.finditer(line))
        if len(found) != 8:
            continue
        label = re.sub(r"\s+", " ", line[: found[0].start()]).strip(" .")
        if not label or "SIZE OF HOUSEHOLD" in label.upper():
            continue
        values = [float(item.group()) for item in found]
        for offset, geo in enumerate(geos):
            amount, share = values[offset * 2], values[offset * 2 + 1]
            add(means, table, geo, label, amount, "kyat", title)
            add(shares, table, geo, label, share, "%", title)

by_mean = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["category"]): row["value"] for row in shares}
assert by_mean[("T18.01", "Union", "II. HOUSEHOLD EXPENDITURE TOTAL")] == 167434.2
assert by_mean[("T18.01", "Kachin State", "Rice")] == 40944.38
assert by_share[("T18.01", "Union", "1.FOOD AND BEVERAGES TOTAL")] == 63.51
assert by_mean[("T18.01", "Nay Pyi Taw", "II. HOUSEHOLD EXPENDITURE TOTAL")] == 148476.67
assert by_mean[("T18.02", "Union, Urban", "II. HOUSEHOLD EXPENDITURE TOTAL")] == 202155.32
assert by_mean[("T18.02", "Union, Rural", "II. HOUSEHOLD EXPENDITURE TOTAL")] == 152010.72
assert by_mean[("T18.02", "Yangon Division, Urban", "II. HOUSEHOLD EXPENDITURE TOTAL")] == 202521.84
assert all("SIZE" not in row["category"].upper() for row in means + shares)
assert all(row["value"] != 32669 for row in means + shares)

for bucket in (means, shares):
    for number, row in enumerate(bucket, start=1):
        row["id"] = f"MM-HIES2012-{row['table']}-{number}"

for name, rows in (("mm_hies2012.jsonl", means), ("mm_hies2012_share.jsonl", shares)):
    path = ROOT / name
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(name, len(rows), flush=True)
