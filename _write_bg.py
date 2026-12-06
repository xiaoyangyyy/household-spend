import json
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
url = "https://www.nsi.bg/sites/default/files/files/data/timeseries/HH_2.1.3_EUR_en.xlsx"
sh = openpyxl.load_workbook(ROOT / "_probe" / "bg_hh.xlsx", data_only=True)["Sheet1"]
years = [sh.cell(3, c).value for c in range(2, sh.max_column + 1)]
note = str(sh.cell(67, 1).value or "")
print(note, flush=True)
sections = {
    "Average per household - EUR": ("H", "EUR", "Average per household"),
    "Average per capita - EUR": ("C", "EUR", "Average per capita"),
    "Structure - %": ("P", "%", "Structure"),
}
section = None
rows = []
for r in range(1, sh.max_row + 1):
    label = sh.cell(r, 2).value
    if isinstance(label, str) and label.strip() in sections:
        section = sections[label.strip()]
        continue
    name = sh.cell(r, 1).value
    if section is None or not isinstance(name, str) or not name.strip():
        continue
    if name.startswith("¹") or name.startswith("3."):
        continue
    indent = len(name) - len(name.lstrip(" "))
    category = name.strip()
    code, unit, statistic = section
    for c, year in enumerate(years, start=2):
        value = sh.cell(r, c).value
        if value is None or value == "":
            continue
        if isinstance(value, str):
            continue
        rows.append({
            "id": f"BG-HBS-{code}-{r}-{year}",
            "geo": "Bulgaria",
            "year": str(year),
            "category": category,
            "indent": indent // 2,
            "statistic": statistic,
            "value": value,
            "unit": unit,
            "source": "nsi-hbs",
            "table": "HH_2.1.3",
            "source_url": url,
            "authority": "National Statistical Institute",
            "text_language": "en",
        })

print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
for code in ("H", "C", "P"):
    food = next(row for row in rows if row["id"].startswith(f"BG-HBS-{code}-9-") or row["id"].startswith(f"BG-HBS-{code}-30-") or row["id"].startswith(f"BG-HBS-{code}-51-"))
print("2025 household food", next(row["value"] for row in rows if row["year"] == "2025" and row["statistic"] == "Average per household" and row["category"].startswith("Foods")))
print("2025 per capita food", next(row["value"] for row in rows if row["year"] == "2025" and row["statistic"] == "Average per capita" and row["category"].startswith("Foods")))
print("2025 share", next(row["value"] for row in rows if row["year"] == "2025" and row["unit"] == "%" and row["category"].startswith("Foods")))
path = ROOT / "bg_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
