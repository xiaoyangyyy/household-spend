import json
import re
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
url = "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/personalandhouseholdfinances/expenditure/datasets/familyspendingworkbook1detailedexpenditureandtrends/fye2025/workbook1detailedexpenditureandtrends.xlsx"
book = openpyxl.load_workbook(ROOT / "_probe" / "uk_fs.xlsx", data_only=True)


def number(value):
    if isinstance(value, bool) or value is None:
        return None, None
    if isinstance(value, (int, float)):
        return value, None
    text = str(value).strip().replace(",", "")
    if text in {"", "..", "...", "-", ":", "na", "nes", "nec"}:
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


def year_note(label):
    text = str(label).strip()
    match = re.fullmatch(r"(\d{4}(?:-\d{2})?)(\d)?", text)
    if not match:
        return text, None
    return match.group(1), match.group(2)


def joined(parts):
    label = parts[0]
    for part in parts[1:]:
        if label.endswith("-"):
            label = label[:-1] + part
        else:
            label = label + " " + part
    return label


rows = []
sheet = book["4.1"]
years = []
for col in range(5, sheet.max_column + 1):
    label = sheet.cell(7, col).value
    if label is None or str(label).strip() == "":
        continue
    year, note = year_note(label)
    years.append((col, year, note))
for excel_row in range(21, 53):
    code = sheet.cell(excel_row, 1).value
    name = sheet.cell(excel_row, 2).value
    if code is None or name is None:
        continue
    code = str(code).strip()
    name = str(name).strip()
    if not code[:1].isdigit():
        continue
    for col, year, note in years:
        value, mark = number(sheet.cell(excel_row, col).value)
        if value is None:
            continue
        item = {
            "id": f"UK-LCF-41-{code}-{col}",
            "geo": "UK",
            "year": year,
            "category_code": code,
            "category": name,
            "statistic": "Average weekly household expenditure",
            "value": value,
            "unit": "£",
            "price_basis": "2024-25 prices",
            "source": "ons-lcf",
            "table": "4.1",
            "source_url": url,
            "authority": "Office for National Statistics",
            "text_language": "en",
        }
        if note:
            item["note"] = note
        if mark:
            item["mark"] = mark
        rows.append(item)
for col, year, note in years:
    value, mark = number(sheet.cell(56, col).value)
    if value is None:
        continue
    item = {
        "id": f"UK-LCF-41-person-{col}",
        "geo": "UK",
        "year": year,
        "category": "Total expenditure",
        "statistic": "Average weekly expenditure per person",
        "value": value,
        "unit": "£",
        "price_basis": "2024-25 prices",
        "source": "ons-lcf",
        "table": "4.1",
        "source_url": url,
        "authority": "Office for National Statistics",
        "text_language": "en",
    }
    if note:
        item["note"] = note
    if mark:
        item["mark"] = mark
    rows.append(item)

food = next(row for row in rows if row["id"] == "UK-LCF-41-1-30")
print("4.1", len(rows), "ids", len({row["id"] for row in rows}), "2024-25 food", food["value"], flush=True)
path = ROOT / "uk_coicop.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")

outlet_rows = []
for sheet_name in ("A2", "A3"):
    sheet = book[sheet_name]
    current = None
    columns = []
    for col in range(1, sheet.max_column + 1):
        head = sheet.cell(6, col).value
        if isinstance(head, str) and head.strip():
            current = head.strip()
        parts = []
        for excel_row in range(8, 13):
            cell = sheet.cell(excel_row, col).value
            if cell is not None and str(cell).strip():
                parts.append(str(cell).strip())
        if not parts or current is None:
            continue
        metric = joined(parts)
        if "sample" in metric.lower():
            continue
        unit = "£ million" if "million" in metric else "£"
        statistic = "Total weekly expenditure" if unit == "£ million" else "Average weekly expenditure"
        columns.append((col, current, statistic, unit))
    for excel_row in range(15, sheet.max_row + 1):
        code = None
        name = None
        indent = None
        for col in range(1, 4):
            cell = sheet.cell(excel_row, col).value
            if cell is None or str(cell).strip() == "":
                continue
            if code is None:
                code = str(cell).strip()
                indent = col - 1
            else:
                name = str(cell).strip()
                break
        if not code or not name or not code[:1].isdigit():
            continue
        for col, outlet, statistic, unit in columns:
            value, mark = number(sheet.cell(excel_row, col).value)
            if value is None:
                continue
            item = {
                "id": f"UK-LCF-{sheet_name}-{code}-{col}",
                "geo": "UK",
                "year": "financial year ending 2025",
                "category_code": code,
                "category": name,
                "indent": indent,
                "outlet": outlet,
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
            outlet_rows.append(item)

foods = [row for row in outlet_rows if row["table"] == "A2" and row["category_code"] == "1" and row["unit"] == "£"]
print("outlets", len(outlet_rows), "ids", len({row["id"] for row in outlet_rows}), flush=True)
print("A2 food", [(row["outlet"], row["value"]) for row in foods], flush=True)
path = ROOT / "uk_outlet.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in outlet_rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote uk_coicop.jsonl uk_outlet.jsonl", flush=True)
