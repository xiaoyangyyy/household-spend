import json
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
url = "https://podaci.dzs.hr/media/5gkhwt3k/rezultati-ankete-o-potrosnji-kucanstava-u-2022.xlsx"
book = openpyxl.load_workbook(ROOT / "_probe" / "hr_hbs.xlsx", data_only=True)


def number(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip().replace(" ", "")
    if text in {"", "..", "...", "-", "–", "z", "na"}:
        return None
    text = text.replace(".", "").replace(",", ".") if text.count(",") == 1 and text.count(".") > 1 else text.replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def years(sheet, row):
    found = []
    for col in range(1, sheet.max_column + 1):
        label = sheet.cell(row, col).value
        if isinstance(label, str) and label.endswith(".") and label[:-1].isdigit():
            found.append((col, label[:-1]))
    return found


rows = []
sheet = book["1.1."]
for col, year in years(sheet, 8):
    for excel_row, unit in [(range(9, 22), "EUR"), (range(23, 36), "HRK")]:
        for excel_row in excel_row:
            code = sheet.cell(excel_row, 1).value
            name = sheet.cell(excel_row, 2).value
            if code is None or name is None:
                continue
            value = number(sheet.cell(excel_row, col).value)
            if value is None:
                continue
            rows.append({
                "id": f"HR-APK-11-{str(code).strip()}-{unit}-{year}",
                "geo": "Hrvatska",
                "year": year,
                "category_code": str(code).strip(),
                "category": str(name).strip(),
                "category_en": str(sheet.cell(excel_row, 3).value or "").strip(),
                "statistic": "Average per household",
                "value": value,
                "unit": unit,
                "source": "dzs-apk",
                "table": "1.1",
                "source_url": url,
                "authority": "Državni zavod za statistiku",
                "text_language": "hr",
            })

sheet = book["1.2."]
for col, year in years(sheet, 8):
    for excel_row in range(13, 26):
        code = sheet.cell(excel_row, 1).value
        name = sheet.cell(excel_row, 2).value
        if code is None or name is None:
            continue
        value = number(sheet.cell(excel_row, col).value)
        if value is None:
            continue
        rows.append({
            "id": f"HR-APK-12-{str(code).strip()}-{year}",
            "geo": "Hrvatska",
            "year": year,
            "category_code": str(code).strip(),
            "category": str(name).strip(),
            "category_en": str(sheet.cell(excel_row, 3).value or "").strip(),
            "statistic": "Structure of expenditures",
            "value": value,
            "unit": "%",
            "source": "dzs-apk",
            "table": "1.2",
            "source_url": url,
            "authority": "Državni zavod za statistiku",
            "text_language": "hr",
        })

sheet = book["1.4."]
units = [(4, "HRK", "Average per household"), (5, "EUR", "Average per household"), (6, "%", "Structure of expenditures")]
for excel_row in range(8, sheet.max_row + 1):
    code = sheet.cell(excel_row, 1).value
    name = sheet.cell(excel_row, 2).value
    if code is None or name is None or not str(code).strip()[:1].isdigit():
        continue
    for col, unit, statistic in units:
        value = number(sheet.cell(excel_row, col).value)
        if value is None:
            continue
        rows.append({
            "id": f"HR-APK-14-{str(code).strip()}-{unit}-2022",
            "geo": "Hrvatska",
            "year": "2022",
            "category_code": str(code).strip(),
            "category": str(name).strip(),
            "category_en": str(sheet.cell(excel_row, 3).value or "").strip(),
            "statistic": statistic,
            "value": value,
            "unit": unit,
            "source": "dzs-apk",
            "table": "1.4",
            "source_url": url,
            "authority": "Državni zavod za statistiku",
            "text_language": "hr",
        })

print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
for row in rows:
    if row["category_code"] == "01" and row["year"] in {"2019", "2022"} and row["unit"] in {"EUR", "%"}:
        print(row["table"], row["year"], row["unit"], row["value"], row["category"], flush=True)
path = ROOT / "hr_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
