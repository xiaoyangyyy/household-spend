import json
import re
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.cbs.gov.il/he/publications/doclib/2023/1924_household_income_expenditure_2021/t01_01.pdf"
VAL = re.compile(r"^(~|\d{1,3}(?:,\d{3})*(?:\.\d+)?)$")
VAL_HE = re.compile(r"^(~|\d{1,3}(?:,\d{3})*(?:\.\d+)?)(.*)$")
QUINTILES = ["5", "4", "3", "2", "1", "Total"]
reader = PdfReader(ROOT / "_probe" / "il_t01.pdf")
rows = []
started = False
seq = 0
for page in reader.pages:
    for line in (page.extract_text() or "").splitlines():
        parts = line.split()
        while parts and VAL_HE.match(parts[-1]) is None:
            parts.pop()
            if not parts:
                break
        values = []
        while parts and len(values) < 6:
            match = VAL_HE.match(parts[-1])
            if match is None or not VAL.match(match.group(1)):
                break
            values.append(match.group(1))
            parts.pop()
        values.reverse()
        name = " ".join(parts).strip(" -")
        if len(values) != 6 or not name[:1].isalpha():
            continue
        if name.startswith("Consumption expenditures"):
            started = True
        if not started:
            continue
        seq += 1
        for quintile, raw in zip(QUINTILES, values):
            if raw == "~":
                continue
            rows.append({
                "id": f"IL-HES-2021-{seq}-{quintile}",
                "geo": "Israel",
                "year": "2021",
                "quintile": quintile,
                "category": name,
                "statistic": "Monthly consumption expenditure per household",
                "value": float(raw.replace(",", "")),
                "unit": "NIS",
                "source": "cbs-hes",
                "table": "1.1",
                "source_url": URL,
                "authority": "Central Bureau of Statistics",
                "text_language": "en",
            })

print("categories", seq, "rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
total = next(r for r in rows if r["category"].startswith("Consumption expenditures") and r["quintile"] == "Total")
rice = next(r for r in rows if r["category"] == "Rice" and r["quintile"] == "Total")
print("total", total["value"], "rice", rice["value"], flush=True)
print("last", rows[-1]["category"], rows[-1]["quintile"], rows[-1]["value"], flush=True)
path = ROOT / "il_hes.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
