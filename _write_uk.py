import json
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
src = ROOT / "_probe" / "uk_fs.xlsx"
url = "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/personalandhouseholdfinances/expenditure/datasets/familyspendingworkbook1detailedexpenditureandtrends/fye2025/workbook1detailedexpenditureandtrends.xlsx"
book = openpyxl.load_workbook(src, read_only=True, data_only=True)
sheet = book["A1"]


def number(value):
    if isinstance(value, bool) or value is None:
        return None, None
    if isinstance(value, (int, float)):
        return value, None
    text = str(value).strip().replace(",", "")
    if text in {"", "..", "...", "-"}:
        return None, None
    marks = []
    if text.startswith("[") and text.endswith("]"):
        marks.append("[]")
        text = text[1:-1].strip()
    if text.endswith("~"):
        marks.append("~")
        text = text[:-1].strip()
    try:
        return float(text), "".join(marks) or None
    except ValueError:
        return None, "odd:" + str(value)


rows = []
odd = set()
for excel_row, row in enumerate(sheet.iter_rows(values_only=True), start=1):
    cells = list(row)
    code = None
    name = None
    indent = None
    for c in range(0, 6):
        cell = cells[c] if c < len(cells) else None
        if cell is None or str(cell).strip() == "":
            continue
        if code is None:
            code = str(cell).strip()
            indent = c
        else:
            name = str(cell).strip()
            break
    if not code or not name:
        continue
    if not code[0].isdigit():
        continue
    weekly, weekly_mark = number(cells[6] if len(cells) > 6 else None)
    total, total_mark = number(cells[7] if len(cells) > 7 else None)
    for mark in (weekly_mark, total_mark):
        if mark and mark.startswith("odd:"):
            odd.add(mark)
    stats = [
        ("W", "Average weekly expenditure", "£", weekly, weekly_mark),
        ("T", "Total weekly expenditure", "£ million", total, total_mark),
    ]
    for key, statistic, unit, value, mark in stats:
        if value is None:
            continue
        item = {
            "id": f"UK-LCF-A1-{code}-{key}",
            "geo": "UK",
            "year": "financial year ending 2025",
            "category_code": code,
            "category": name,
            "indent": indent,
            "statistic": statistic,
            "value": value,
            "unit": unit,
            "source": "ons-lcf",
            "table": "A1",
            "source_url": url,
            "authority": "Office for National Statistics",
            "text_language": "en",
        }
        if mark:
            item["mark"] = mark
        rows.append(item)

print("odd", odd, flush=True)
print("rows", len(rows), flush=True)
food = next(r for r in rows if r["category_code"] == "1" and r["statistic"].startswith("Average"))
rice = next(r for r in rows if r["category_code"] == "1.1.1.1" and r["statistic"].startswith("Average"))
print("food", food["category"], food["value"], food["unit"], flush=True)
print("rice", rice["category"], rice["value"], rice.get("mark", ""), flush=True)
fare = next(r for r in rows if r["category_code"] == "7.3.3.1" and r["statistic"].startswith("Average"))
print("fare", fare["value"], fare.get("mark"), flush=True)
print("ids", len({r["id"] for r in rows}), flush=True)
path = ROOT / "uk_lcf.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
