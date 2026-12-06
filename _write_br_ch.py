import json
import re
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
PROBE = ROOT / "_probe"


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(path.name, len(rows), flush=True)


raw = json.loads((PROBE / "br_sidra.json").read_text(encoding="utf-8"))
br = []
for rec in raw:
    text = str(rec.get("V", ""))
    if not re.fullmatch(r"-?\d+(?:\.\d+)?", text):
        continue
    value = float(text) if "." in text else int(text)
    br.append({
        "id": f"BR-POF-{rec['D3C']}-{rec['D5C']}-{rec['D2C']}",
        "geo": rec["D1N"],
        "year": rec["D3C"],
        "category": rec["D5N"],
        "category_code": rec["D5C"],
        "income_class": rec["D4N"],
        "statistic": rec["D2N"],
        "value": value,
        "unit": rec["MN"],
        "source": "ibge-pof",
        "table": "6715",
        "source_url": "https://sidra.ibge.gov.br/tabela/6715",
        "authority": "IBGE",
        "text_language": "pt",
    })
br.sort(key=lambda r: (r["category_code"], r["statistic"]))
write_jsonl(ROOT / "br_pof.jsonl", br)
print("BR food", next(r["value"] for r in br if r["category"].startswith("2.1.1 ") and r["unit"] == "Reais"), flush=True)

wb = openpyxl.load_workbook(PROBE / "ch_detail.xlsx", read_only=True, data_only=True)
ch = []
for sheet in wb.sheetnames:
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    year_cols = []
    for col, value in enumerate(rows[8]):
        if isinstance(value, str) and re.search(r"20\d\d", value):
            year_cols.append((re.search(r"20\d\d", value).group(0), col - 1))
    for excel_row, row in enumerate(rows, start=1):
        name = None
        indent = None
        for col in range(0, 6):
            if col < len(row) and isinstance(row[col], str) and row[col].strip():
                name = row[col].strip()
                indent = col
                break
        if not name:
            continue
        for year, col in year_cols:
            if col < 0 or col >= len(row) or not isinstance(row[col], (int, float)):
                continue
            mark = row[col + 1] if col + 1 < len(row) else None
            share = row[col + 2] if col + 2 < len(row) else None
            item = {
                "id": f"CH-HABE-{year}-r{excel_row}",
                "geo": "Schweiz",
                "year": year,
                "category": name,
                "indent": indent,
                "value": row[col],
                "unit": "Franken pro Monat pro Haushalt",
                "source": "bfs-habe",
                "table": "T20.02.01.02.01",
                "source_url": "https://statistik.admin.ch/de/asset/36826656",
                "authority": "Bundesamt für Statistik",
                "text_language": "de",
            }
            if isinstance(mark, str) and mark.strip():
                item["mark"] = mark.strip()
            if isinstance(share, (int, float)):
                item["share_of_gross_income"] = share
            ch.append(item)
wb.close()
ch.sort(key=lambda r: (r["year"], r["id"]))
write_jsonl(ROOT / "ch_habe.jsonl", ch)
food = next(r for r in ch if r["category"].startswith("51:") and r["year"] == "2024")
print("CH food", food["value"], food["category"], flush=True)
