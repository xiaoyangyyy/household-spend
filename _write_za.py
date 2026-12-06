import json
import re
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.statssa.gov.za/publications/P0100/P01002022.pdf"
text = PdfReader(ROOT / "_probe" / "za_ies.pdf").pages[14].extract_text()
rows = []
for line in text.splitlines():
    tokens = line.split()
    if len(tokens) < 5 or not re.fullmatch(r"\d+,\d+", tokens[-1]):
        continue
    cut = len(tokens) - 1
    while cut > 0 and tokens[cut - 1].isdigit():
        cut -= 1
    nums = tokens[cut:-1]
    if len(nums) < 3 or not tokens[0][0].isalpha():
        continue
    name = " ".join(tokens[:cut])
    average = int("".join(nums[-2:]))
    total = int("".join(nums[:-2]))
    percent = float(tokens[-1].replace(",", "."))
    for key, statistic, value, unit in (
        ("M", "Total", total, "Rand million"),
        ("A", "Average", average, "Rand"),
        ("P", "Percentage contribution", percent, "%"),
    ):
        rows.append({
            "id": f"ZA-IES-2023-{key}-{len(rows) // 3 + 1}",
            "geo": "South Africa",
            "year": "2022/2023",
            "category": name,
            "statistic": statistic,
            "value": value,
            "unit": unit,
            "source": "statssa-ies",
            "table": "P0100 Table 2.1",
            "source_url": URL,
            "authority": "Statistics South Africa",
            "text_language": "en",
        })

print("rows", len(rows), flush=True)
for row in rows:
    if row["category"].startswith("Food") or row["category"].startswith("Total"):
        print(row["category"], row["statistic"], row["value"], row["unit"], flush=True)
food = next(r for r in rows if r["category"].startswith("Food") and r["statistic"] == "Average")
if food["value"] != 23445:
    raise SystemExit("food check failed")
path = ROOT / "za_ies.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
