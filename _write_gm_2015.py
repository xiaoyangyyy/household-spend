# -*- coding: utf-8 -*-
import json
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.gbosdata.org/downloads/137-ihs-2015-2016"
PDF = "https://www.gbosdata.org/downloads-file/520-socioeconomic-characteristics-report-2015-2016"
reader = PdfReader(ROOT / "_probe" / "gm_ihs2015_se.pdf")
TEXT = "\n".join((reader.pages[index].extract_text() or "") for index in (53, 55))
TEXT = TEXT.replace("\u202f", " ").replace("\u00a0", " ")
STAT = "3.8. Expenditures on Education. Table 3.8.1: Mean annual Household Education Costs by Key Components (GMD)"
rows = [
    ("The Gambia", "education", 6569.70, "GMD6,569.70"),
    ("Urban", "education", 8514.30, "GMD8,514.30"),
    ("Rural", "education", 3208.40, "GMD3,208.40"),
    ("Urban", "tuition", 2248.20, "2, 248.20"),
    ("Urban", "lunch/pocket money", 3056.10, "GMD3,056.10"),
    ("Rural", "uniforms", 423.10, "GMD423.10"),
    ("Rural", "lunch/pocket money", 1706.10, "GMD1,706.10"),
    ("Kanifing", "education", 10204.50, "GMD10,204.50"),
    ("Brikama", "education", 8260.50, "GMD8,260.50"),
    ("Banjul", "education", 6612.40, "GMD6,612.40"),
    ("Kuntaur", "lunch/pocket money", 798.40, "GMD798.40"),
    ("Kanifing", "lunch/pocket money", 3485.30, "D3,485.30"),
    ("Banjul", "extra classes", 531.30, "GMD531.30"),
    ("Kanifing", "extra classes", 945.10, "GMD945.10"),
    ("Brikama", "extra classes", 291.70, "GMD291.70"),
    ("Non-poor", "education", 7665.10, "GMD7,665.10"),
    ("Poor", "education", 4493.00, "D4,493.00"),
    ("Poor", "lunch/pocket money", 2320.60, "D2,320.60"),
    ("Non-poor", "lunch/pocket money", 2688.30, "GMD2,688.30"),
]
for geo, category, value, token in rows:
    if token not in TEXT:
        raise SystemExit((geo, category, token))
if "1,5640.00" in TEXT or "2,5461.30" in TEXT:
    pass
means = []
for geo, category, value, token in rows:
    means.append({
        "id": f"GM-IHS15-{len(means) + 1}",
        "geo": geo,
        "year": "2015/16",
        "category": category,
        "value": value,
        "unit": "GMD",
        "statistic": STAT,
        "source": "gbos-ihs",
        "table": "T381",
        "source_url": PDF,
        "page": PAGE,
        "authority": "Gambia Bureau of Statistics",
        "text_language": "en",
    })
assert all(row["value"] not in {15640, 25461.3, 1.564} for row in means)
path = ROOT / "gm_ihs2015.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in means:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), flush=True)
