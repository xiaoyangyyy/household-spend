import json
import re
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
url = "https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Einkommen-Konsum-Lebensbedingungen/Konsumausgaben-Lebenshaltungskosten/Publikationen/Downloads-Konsumausgaben/statistischer-bericht-laufende-wirtschaftsrechnungen-2150100247005.xlsx?__blob=publicationFile&v=8"
book = openpyxl.load_workbook(ROOT / "_probe" / "de_lwr.xlsx", data_only=True)
SHEETS = [f"63111-{n:02d}" for n in range(1, 11)]


def number(value):
    if isinstance(value, bool) or value is None:
        return None, None
    if isinstance(value, (int, float)):
        return value, None
    text = str(value).strip()
    if text in {"", "/", "-", ".", "X", "x", "..", "..."}:
        return None, None
    mark = None
    if text.startswith("(") and text.endswith(")"):
        mark = "()"
        text = text[1:-1].strip()
    text = text.replace(" ", "").replace(",", ".")
    try:
        return float(text), mark
    except ValueError:
        return None, None


rows = []
for sheet_name in SHEETS:
    sheet = book[sheet_name]
    title = str(sheet.cell(2, 1).value or "").replace("\n", " ").strip()
    unit = "%" if "Prozent" in title else "EUR"
    headers = []
    for col in range(2, sheet.max_column + 1):
        label = sheet.cell(3, col).value
        if label is None or str(label).strip() == "":
            continue
        headers.append((col, re.sub(r"\s+", " ", str(label)).strip()))
    for excel_row in range(4, sheet.max_row + 1):
        raw = sheet.cell(excel_row, 1).value
        if raw is None:
            continue
        text = str(raw).replace("\n", " ")
        if text.strip().startswith("Ende der Tabelle"):
            break
        category = re.sub(r"\s+", " ", text).strip()
        if not category:
            continue
        indent = len(text) - len(text.lstrip(" "))
        for col, label in headers:
            value, mark = number(sheet.cell(excel_row, col).value)
            if value is None:
                continue
            item = {
                "id": f"DE-LWR-{sheet_name}-{excel_row}-{col}",
                "geo": "Deutschland",
                "year": "2024",
                "category": category,
                "indent": indent,
                "breakdown": label,
                "statistic": "Durchschnitt je Haushalt und Monat",
                "value": value,
                "unit": unit,
                "source": "destatis-lwr",
                "table": sheet_name,
                "source_url": url,
                "authority": "Statistisches Bundesamt",
                "text_language": "de",
            }
            if mark:
                item["mark"] = mark
            rows.append(item)
    print(sheet_name, title[:110], flush=True)

print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
for row in rows:
    if row["table"] == "63111-01" and row["breakdown"] == "Haushalte insgesamt" and row["category"].startswith("Nahrungsmittel, Getränke"):
        print("food group", row["value"], row["unit"], flush=True)
    if row["table"] == "63111-01" and row["breakdown"] == "Haushalte insgesamt" and row["category"].startswith("Private Konsumausgaben"):
        print("total", row["value"], flush=True)
    if row["table"] == "63111-06" and row["breakdown"] == "Haushalte insgesamt" and row["category"].startswith("Nahrungsmittel, Getränke"):
        print("share", row["value"], flush=True)
path = ROOT / "de_lwr.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
