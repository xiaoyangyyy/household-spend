import csv
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
TABLES = {
    "jov0025": "14.8.1.14",
    "jov0040": "14.8.1.29",
    "jov0050": "14.8.2.4",
}


def number(text):
    raw = text.replace("\u00a0", " ").strip()
    if raw == "" or raw in {"…", "...", ".", "-", ".."}:
        return None
    token = raw.replace(" ", "")
    if token.isdigit():
        return int(token)
    return None


rows = []
for name, code in TABLES.items():
    path = ROOT / "_probe" / f"hu_{name}.csv"
    text = path.read_bytes().decode("cp1252")
    table = list(csv.reader(text.splitlines(), delimiter=";"))
    headers = [col.replace("\n", " ").strip() for col in table[1][2:]]
    year = None
    for line in table[2:]:
        if not any(cell.strip() for cell in line):
            continue
        head = line[0].strip()
        if head.isdigit() and len(head) == 4 and not any(cell.strip() for cell in line[1:]):
            year = head
            continue
        if year is None:
            continue
        category_code = head or "total"
        category = line[1].strip()
        for index, cell in enumerate(line[2:]):
            if index >= len(headers):
                continue
            value = number(cell)
            if value is None:
                continue
            rows.append({
                "id": f"HU-{code}-{year}-{category_code}-{index}",
                "geo": "Hungary",
                "year": year,
                "breakdown": headers[index],
                "category_code": category_code,
                "category": category,
                "value": value,
                "unit": "HUF",
                "source": "ksh-hbs",
                "table": code,
                "source_url": f"https://www.ksh.hu/stadat_files/jov/en/{name}.csv",
                "authority": "Központi Statisztikai Hivatal",
                "text_language": "en",
            })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["table"] == "14.8.1.14" and r["year"] == "2020" and r["category_code"] == "01" and r["breakdown"] == "Total")
total = next(r for r in rows if r["table"] == "14.8.1.14" and r["year"] == "2020" and r["category_code"] == "total" and r["breakdown"] == "Total")
print("2020 total", total["value"], "food", food["value"], food["category"], flush=True)
years = sorted({r["year"] for r in rows})
print("years", years, flush=True)
out = ROOT / "hu_hbs.jsonl"
with out.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", out.name, flush=True)
