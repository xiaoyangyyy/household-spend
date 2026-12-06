# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004"
NUM = re.compile(r"\d{1,3}(?:,\d{3})+")
COLUMNS = (
    ("All schools", "Total costs"),
    ("Government-run schools", "Total costs"),
    ("Government-run schools", "Basic costs"),
)
rows = []

reader = PdfReader(str(ROOT / "_probe" / "mm_mlcs2017_se1.pdf"))
for page in reader.pages:
    text = page.extract_text() or ""
    if "Table 3-3" not in text or "Primary" not in text:
        continue
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        match = re.match(r"(Primary|Middle|High)\s+(.+)$", line)
        if not match:
            continue
        found = NUM.findall(match.group(2))
        if len(found) != 3:
            continue
        level = match.group(1)
        for (geo, kind), token in zip(COLUMNS, found):
            rows.append({
                "id": "",
                "geo": geo,
                "year": "2017",
                "category": f"{level}, {kind}",
                "value": int(token.replace(",", "")),
                "unit": "kyat",
                "statistic": "Table 3-3 Average annual educational expenditures per student by school level",
                "source": "cso-mlcs",
                "table": "T3-3",
                "source_url": PAGE,
                "page": PAGE,
                "authority": "Central Statistical Organization",
                "text_language": "en",
            })

by_value = {(row["geo"], row["category"]): row["value"] for row in rows}
assert by_value[("All schools", "Primary, Total costs")] == 103000
assert by_value[("Government-run schools", "Primary, Total costs")] == 95500
assert by_value[("Government-run schools", "Primary, Basic costs")] == 78000
assert by_value[("All schools", "Middle, Total costs")] == 173500
assert by_value[("All schools", "High, Total costs")] == 602400
assert by_value[("Government-run schools", "High, Basic costs")] == 346400
assert len(rows) == 9
assert all(row["value"] != 205300 for row in rows)
assert all(row["value"] != 1590 for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"MM-MLCS-T3-3-{number}"

path = ROOT / "mm_mlcs2017.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
