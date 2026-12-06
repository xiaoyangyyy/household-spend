import json
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
url = "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/personalandhouseholdfinances/expenditure/datasets/familyspendingworkbook1detailedexpenditureandtrends/fye2025/workbook1detailedexpenditureandtrends.xlsx"
book = openpyxl.load_workbook(ROOT / "_probe" / "uk_fs.xlsx", data_only=True)
TABLES = {
    "A6": "£",
    "3.1": "£",
    "3.2": "%",
}


def number(value):
    if isinstance(value, bool) or value is None:
        return None, None
    if isinstance(value, (int, float)):
        return value, None
    text = str(value).strip().replace(",", "")
    if text in {"", "..", "...", "-", ":"}:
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
        return None, None


rows = []
for sheet_name, unit in TABLES.items():
    sheet = book[sheet_name]
    grid = [list(row) for row in sheet.iter_rows(values_only=True)]
    header_at = next(i for i, row in enumerate(grid) if any(cell == "Lowest" for cell in row))
    start = next(i for i, cell in enumerate(grid[header_at]) if cell == "Lowest")
    labels = []
    for c in range(start, sheet.max_column):
        parts = []
        for r in range(header_at, header_at + 3):
            cell = grid[r][c] if c < len(grid[r]) else None
            if cell is not None and str(cell).strip():
                parts.append(str(cell).strip())
        if parts:
            label = parts[0]
            for part in parts[1:]:
                if label.endswith("-"):
                    label = label[:-1] + part
                else:
                    label = label + " " + part
            labels.append((c, label))
    statistic = "Average weekly household expenditure" if unit == "£" else "Share of total expenditure"
    for excel_row, row in enumerate(grid, start=1):
        code = None
        name = None
        indent = None
        for c in range(start):
            cell = row[c] if c < len(row) else None
            if cell is None or str(cell).strip() == "":
                continue
            if code is None:
                code = str(cell).strip()
                indent = c
            else:
                name = str(cell).strip()
                break
        if not code or not name or not code[0].isdigit():
            continue
        for c, label in labels:
            value, mark = number(row[c] if c < len(row) else None)
            if value is None:
                continue
            item = {
                "id": f"UK-LCF-{sheet_name}-{code}-{c}",
                "geo": "UK",
                "year": "financial year ending 2025",
                "category_code": code,
                "category": name,
                "indent": indent,
                "breakdown": label,
                "statistic": statistic,
                "value": value,
                "unit": unit,
                "source": "ons-lcf",
                "table": sheet_name,
                "source_url": url,
                "authority": "Office for National Statistics",
                "text_language": "en",
            }
            if mark:
                item["mark"] = mark
            rows.append(item)

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
print("groups", sorted({r["breakdown"] for r in rows if r["table"] == "A6"}), flush=True)
for table in TABLES:
    food = next(r for r in rows if r["table"] == table and r["category_code"] == "1" and r["breakdown"].startswith("All"))
    print(table, food["breakdown"], food["value"], food["unit"], flush=True)
path = ROOT / "uk_decile.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
