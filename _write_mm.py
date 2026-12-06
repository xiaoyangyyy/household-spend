# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.csostat.gov.mm/Home/HouseholdSH"
GEOS = ("Union", "Urban", "Rural")
ROWS = {
    "Average Family Expenditure (kyat)": "Average Family Expenditure",
    "Monthly Per Capita Expenditure (Kyat)": "Monthly Per Capita Expenditure",
}
rows = []

request = urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=40) as response:
    html = response.read(800000).decode("utf-8", "replace")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
index = 0
while index < len(lines):
    label = ROWS.get(lines[index])
    if not label:
        index += 1
        continue
    values = []
    cursor = index + 1
    while cursor < len(lines) and len(values) < 3:
        if re.fullmatch(r"\d+(?:\.\d+)?", lines[cursor]):
            values.append(float(lines[cursor]) if "." in lines[cursor] else int(lines[cursor]))
        cursor += 1
    if len(values) == 3:
        for geo, value in zip(GEOS, values):
            rows.append({
                "id": "",
                "geo": geo,
                "year": "2012",
                "category": label,
                "value": value,
                "unit": "kyat",
                "statistic": "Household Income and Expenditure Survey",
                "source": "cso-hies",
                "table": "HIES2012",
                "source_url": PAGE,
                "page": PAGE,
                "authority": "Central Statistical Organization",
                "text_language": "en",
            })
    index = cursor

by_value = {(row["geo"], row["category"]): row["value"] for row in rows}
assert by_value[("Union", "Average Family Expenditure")] == 167434.2
assert by_value[("Urban", "Average Family Expenditure")] == 202155.32
assert by_value[("Rural", "Average Family Expenditure")] == 152010.72
assert by_value[("Union", "Monthly Per Capita Expenditure")] == 35473.35
assert by_value[("Urban", "Monthly Per Capita Expenditure")] == 43288.08
assert by_value[("Rural", "Monthly Per Capita Expenditure")] == 31935.03
values = {row["value"] for row in rows}
assert 4.72 not in values
assert 32669 not in values
assert len(rows) == 6

for number, row in enumerate(rows, start=1):
    row["id"] = f"MM-HIES-{number}"

path = ROOT / "mm_hies.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
