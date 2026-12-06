import json
import re
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
url = "https://www.ine.pt/ngt_server/attachfileu.jsp?look_parentBoui=298555845&att_display=n&att_download=y"
book = xlrd.open_workbook(ROOT / "_probe" / "pt_hbs.xls")
PERCENT = {"T.4", "T.5", "T.6"}
YEAR_IN_COLUMN = {"T.1", "T.4"}


def clean(value):
    if value is None or value == "":
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return re.sub(r"\s+", " ", str(value)).strip()


def number(value):
    if value == "" or value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip()
    if text in {"", "..", "...", "-", "–", "x"}:
        return None
    try:
        return float(text.replace(" ", "").replace(",", "."))
    except ValueError:
        return None


rows = []
for sheet_name in ("T.1", "T.3", "T.4", "T.5", "T.6", "T.7"):
    sheet = book.sheet_by_name(sheet_name)
    header_row = next(r for r in range(sheet.nrows) if clean(sheet.cell_value(r, 0)) == "COICOP")
    two_rows = not clean(sheet.cell_value(header_row + 1, 1)).startswith("Total annual")
    columns = []
    current = ""
    for col in range(2, sheet.ncols):
        top = clean(sheet.cell_value(header_row, col))
        sub = clean(sheet.cell_value(header_row + 1, col)) if two_rows else ""
        if top:
            current = top
        if two_rows:
            if not top and not sub:
                continue
            label = f"{current}, {sub}" if sub and current and sub != current else (sub or current)
        else:
            if not top:
                continue
            label = top
        columns.append((col, label))
    data_row = header_row + (2 if two_rows else 1)
    unit = "%" if sheet_name in PERCENT else "EUR"
    statistic = (
        "Structure of total annual mean consumption expenditure per household"
        if unit == "%"
        else "Total annual mean consumption expenditure per household"
    )
    for excel_row in range(data_row, sheet.nrows):
        code = clean(sheet.cell_value(excel_row, 0))
        name = clean(sheet.cell_value(excel_row, 1))
        if not name:
            continue
        if not code and not name.lower().startswith("total"):
            continue
        if not code:
            code = "total"
        for col, label in columns:
            value = number(sheet.cell_value(excel_row, col))
            if value is None:
                continue
            item = {
                "id": f"PT-IDEF-{sheet_name}-{code}-{col}",
                "geo": "Portugal" if sheet_name in YEAR_IN_COLUMN else label,
                "year": label if sheet_name in YEAR_IN_COLUMN else "2015/2016",
                "category_code": code,
                "category": name,
                "statistic": statistic,
                "value": value,
                "unit": unit,
                "source": "ine-idef",
                "table": sheet_name,
                "source_url": url,
                "authority": "Instituto Nacional de Estatística",
                "text_language": "en",
            }
            if sheet_name == "T.7":
                item["household"] = label
                item["geo"] = "Portugal"
            rows.append(item)

print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
for row in rows:
    if row["category_code"] == "01" and row["geo"] == "Portugal" and row["year"] in {"2015/2016", "2000"} and row.get("household", "Total") in {"Total", "Portugal"}:
        print(row["table"], row["year"], row["unit"], row["value"], flush=True)
path = ROOT / "pt_idef.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
