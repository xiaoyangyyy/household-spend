# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://stats.gov.gd/subjects/living-conditions-and-poverty/"
FILE = "https://stats.gov.gd/wp-content/uploads/2023/01/LIVING-CONDITIONS-IN-GRENADA-July-2021-1.pdf"
GEOS = ("POOR", "NONPOOR", "NATIONAL")
reader = PdfReader(str(ROOT / "_probe" / "gd_lc_2021.pdf"))
rows = []
for page in reader.pages:
    text = page.extract_text() or ""
    if "Table 2.3.1" not in text:
        continue
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        match = re.match(r"(Food expenditure|Nonfood expenditure)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)$", line)
        if not match:
            continue
        category = match.group(1)
        for geo, token in zip(GEOS, match.groups()[1:]):
            rows.append({
                "id": "",
                "geo": geo,
                "year": "2018",
                "category": category,
                "value": float(token),
                "unit": "%",
                "statistic": "Table 2.3.1 Consumption shares by poverty status, 2018",
                "source": "cso-lc",
                "table": "T2.3.1",
                "source_url": FILE,
                "page": PAGE,
                "authority": "Central Statistical Office",
                "text_language": "en",
            })

by_key = {(row["category"], row["geo"]): row["value"] for row in rows}
assert by_key[("Food expenditure", "POOR")] == 23.3
assert by_key[("Food expenditure", "NONPOOR")] == 21.5
assert by_key[("Food expenditure", "NATIONAL")] == 21.9
assert by_key[("Nonfood expenditure", "POOR")] == 76.7
assert by_key[("Nonfood expenditure", "NONPOOR")] == 78.5
assert by_key[("Nonfood expenditure", "NATIONAL")] == 78.1
assert len(rows) == 6
assert all(row["value"] != 4253 for row in rows)
assert all(row["value"] != 34166 for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"GD-LC-T2.3.1-{number}"

path = ROOT / "gd_lc.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
