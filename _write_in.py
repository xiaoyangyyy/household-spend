import json
import re
from pypdf import PdfReader
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.mospi.gov.in/sites/default/files/publication_reports/Final_Report_HCES_2023-24L.pdf"
STATES = [
    "Andaman and Nicobar Islands",
    "Dadra and Nagar Haveli and Daman and Diu",
    "Dadra & Nagar Haveli and Daman & Diu",
    "Jammu and Kashmir",
    "Jammu & Kashmir",
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Himachal Pradesh",
    "Madhya Pradesh",
    "Uttar Pradesh",
    "Tamil Nadu",
    "West Bengal",
    "Chhattisgarh",
    "Maharashtra",
    "Uttarakhand",
    "Lakshadweep",
    "Puducherry",
    "Chandigarh",
    "Meghalaya",
    "Karnataka",
    "Jharkhand",
    "Telangana",
    "Rajasthan",
    "Nagaland",
    "All-India",
    "All India",
    "A & N Island",
    "Haryana",
    "Gujarat",
    "Manipur",
    "Mizoram",
    "Tripura",
    "Kerala",
    "Punjab",
    "Sikkim",
    "Odisha",
    "Assam",
    "Bihar",
    "Delhi",
    "Ladakh",
    "Goa",
]
STATES.sort(key=len, reverse=True)
NUM = re.compile(r"^(?:-|\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+\.\d+)$")


def split_states(blob):
    text = blob.replace("All- India", "All-India")
    text = re.sub(r"-\s+", "", text)
    text = re.sub(r"\s+", " ", text).strip(" ,")
    found = []
    while text:
        matched = False
        for name in STATES:
            if text.lower().startswith(name.lower()):
                found.append(text[: len(name)])
                text = text[len(name) :].strip(" ,")
                matched = True
                break
        if not matched:
            return found, text
    return found, ""


def tokens_ok(parts, n):
    if len(parts) < n:
        return False
    return all(NUM.match(part) for part in parts[-n:])


reader = PdfReader(ROOT / "_probe" / "in_hces.pdf")
rows = []
problems = []
for page_no, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    if "With Imputation" in text:
        continue
    statement = None
    for code in ("3R", "3U", "4R", "4U"):
        if f"Statement {code}" in text and "item category" in text:
            statement = code
            break
    if not statement:
        continue
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    try:
        col_at = next(i for i, line in enumerate(lines) if line.startswith("(1)"))
        header_start = next(
            i for i, line in enumerate(lines)
            if line.startswith("Value (") or line.startswith("% share")
        )
    except StopIteration:
        problems.append((page_no, statement, lines[:18]))
        continue
    cols = [int(x) for x in re.findall(r"\((\d+)\)", lines[col_at])]
    n_geo = len(cols) - 2
    states, rest = split_states(" ".join(lines[header_start + 1 : col_at]))
    if rest or len(states) != n_geo:
        problems.append((page_no, statement, states, rest, n_geo))
        continue
    sector = "Rural" if statement.endswith("R") else "Urban"
    unit = "Rs." if statement.startswith("3") else "%"
    statistic = "Monthly per capita consumption expenditure" if unit == "Rs." else "Percentage of monthly per capita consumption expenditure"
    pending = None
    for line in lines[col_at + 1 :]:
        if line.startswith("*") or line.startswith("Note:"):
            break
        match = re.match(r"^(\d+)\.\s+(.*)$", line)
        if match and pending is None:
            code, body = match.group(1), match.group(2)
        elif pending:
            code, body = pending
            body = body + " " + line
            pending = None
        else:
            continue
        parts = body.split()
        if not tokens_ok(parts, n_geo):
            pending = (code, body)
            continue
        values = parts[-n_geo:]
        name = " ".join(parts[:-n_geo]).strip()
        for geo, raw in zip(states, values):
            if raw == "-":
                continue
            rows.append({
                "id": f"IN-HCES-{statement}-{code}-{geo}-{unit}",
                "geo": geo,
                "sector": sector,
                "year": "2023-24",
                "category_code": code,
                "category": name,
                "statistic": statistic,
                "value": float(raw.replace(",", "")),
                "unit": unit,
                "source": "mospi-hces",
                "table": f"Statement {statement}",
                "source_url": URL,
                "authority": "National Statistical Office",
                "text_language": "en",
            })
    if pending:
        problems.append((page_no, "unfinished", pending))

print("rows", len(rows), "problems", len(problems), flush=True)
for item in problems:
    print("PROBLEM", item, flush=True)
check = next(r for r in rows if r["geo"] == "Andhra Pradesh" and r["sector"] == "Rural" and r["category_code"] == "1" and r["unit"] == "Rs.")
share = next(r for r in rows if r["geo"] == "Andhra Pradesh" and r["sector"] == "Rural" and r["category_code"] == "1" and r["unit"] == "%")
india = next(r for r in rows if r["geo"] == "All-India" and r["sector"] == "Rural" and r["category_code"] == "32" and r["unit"] == "Rs.")
print("check", check["category"], check["value"], "share", share["value"], "all-india", india["value"], flush=True)
geos = sorted({r["geo"] for r in rows})
print("geos", len(geos), geos, flush=True)
print("statements", sorted({r["table"] for r in rows}), flush=True)
ids = [r["id"] for r in rows]
print("unique", len(set(ids)), flush=True)
if problems or len(ids) != len(set(ids)):
    raise SystemExit(1)
path = ROOT / "in_hces.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
