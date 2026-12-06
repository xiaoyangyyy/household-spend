import json
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
book = xlrd.open_workbook(ROOT / "_probe" / "au_states.xls")
SHEETS = ("Table 13.3A", "Table 13.9A", "Table 13.5", "Table 13.4")
url = "https://www.abs.gov.au/statistics/economy/finance/household-expenditure-survey-australia-summary-results/2015-16/65300do013_201516.xls"


def as_code(cell):
    if cell.ctype == xlrd.XL_CELL_NUMBER and cell.value == int(cell.value):
        return str(int(cell.value))
    return str(cell.value).strip()


rows = []
for sheet_name in SHEETS:
    sh = book.sheet_by_name(sheet_name)
    header = None
    for r in range(sh.nrows):
        labels = [str(sh.cell_value(r, c)).strip() for c in range(sh.ncols)]
        if any(label in labels for label in ("Sydney", "NSW", "Rest of NSW")):
            header = (r, labels)
            break
    if header is None:
        raise SystemExit(sheet_name)
    _, labels = header
    geos = [(c, label) for c, label in enumerate(labels) if label]
    first = geos[0][0]
    table = sheet_name.replace("Table ", "")
    section = ""
    for r in range(header[0] + 1, sh.nrows):
        line = " ".join(str(sh.cell_value(r, c)) for c in range(sh.ncols))
        if "RELATIVE STANDARD ERROR" in line:
            break
        if "AVERAGE WEEKLY EXPENDITURE" in line:
            section = "AUD"
            continue
        left = [sh.cell(r, c) for c in range(first)]
        texts = [(c, cell.value.strip()) for c, cell in enumerate(left) if cell.ctype == xlrd.XL_CELL_TEXT and str(cell.value).strip()]
        if not texts:
            continue
        name = texts[-1][1]
        if name.startswith(("*", "(", "©", "Cells", "AVERAGE")):
            continue
        codes = [as_code(cell) for cell in left[: texts[-1][0]] if as_code(cell)]
        code = codes[-1] if codes else ""
        for c, geo in geos:
            cell = sh.cell(r, c)
            if cell.ctype != xlrd.XL_CELL_NUMBER:
                continue
            rows.append({
                "id": f"AU-HES-{table}-{code or 'r' + str(r)}-{c}",
                "geo": geo,
                "year": "2015–16",
                "category_code": code,
                "category": name,
                "value": cell.value,
                "unit": "AUD",
                "source": "abs-hes",
                "table": table,
                "source_url": url,
                "authority": "Australian Bureau of Statistics",
                "text_language": "en",
            })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["table"] == "13.3A" and r["geo"] == "Sydney" and r["category"].startswith("Food and non-alcoholic"))
aust = next(r for r in rows if r["table"] == "13.9A" and r["geo"] == "Aust." and r["category"].startswith("Food and non-alcoholic"))
print("sydney food", food["value"], "aust food", aust["value"], flush=True)
path = ROOT / "au_states.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
