# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://ess.gov.et/households/"
PDF = "https://ess.gov.et/wp-content/uploads/2024/09/Household-Income-Consumption-and-Expenditure-Survey-Statistical-Report-2010-2011.pdf"
TEXT = (ROOT / "_probe" / "et_b7.txt").read_text(encoding="utf-8")
TEXT = TEXT.split("===== PAGE 248 =====")[0]
means = []
shares = []
QUINTILES = ("1", "2", "3", "4", "5", "Total")


def clean(token):
    number = Decimal(token.replace(",", ""))
    if number == number.to_integral():
        return int(number)
    return float(number)


def numbers(line):
    return [clean(token) for token in re.findall(r"\d[\d,]*\.\d+", line)]


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"ET-HCE-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2010/11",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "csa-hce",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Central Statistical Agency",
        "text_language": "en",
    })


table = None
domain = None
category = None
statistic = None
pending = None
for raw in TEXT.splitlines():
    match = re.search(r"Table (B7\.\d)\(([ab])\)", raw)
    if match:
        pending = (match.group(1).replace(".", "") + match.group(2).upper(), re.sub(r"\s+", " ", raw).strip())
        category = None
        continue
    domain_match = re.search(r"COUNTRY - (TOTAL|URBAN|RURAL)", raw) if pending else None
    if domain_match:
        table = pending[0]
        domain = "COUNTRY - " + domain_match.group(1)
        statistic = pending[1] + " " + domain
        pending = None
        category = None
        continue
    if table is None:
        continue
    stripped = raw.strip()
    indicator = None
    for name in ("Not Stated", "In-Kind", "Cash", "Total"):
        if stripped.startswith(name) and "PHh" in raw:
            category = None if name == "Not Stated" else name
            indicator = "PHh"
            break
    else:
        if category is None:
            continue
        if re.search(r"\bPP\b", raw):
            indicator = "PP"
        elif re.search(r"\bPc\b", raw):
            indicator = "Pc"
        elif "%" in raw:
            indicator = "%"
    if category is None or indicator is None:
        continue
    found = numbers(raw)
    if len(found) != 6:
        continue
    for quintile, value in zip(QUINTILES, found):
        geo = f"{domain}, {quintile}"
        if indicator == "%":
            add(shares, table + "S", geo, category, value, "%", statistic)
        else:
            add(means, table, geo, f"{category}, {indicator}", value, "Birr", statistic)

checks = {
    ("B71A", "means", "COUNTRY - TOTAL, Total", "Cash, PHh"): 12232.62,
    ("B71A", "means", "COUNTRY - TOTAL, Total", "Total, PHh"): 21262.53,
    ("B71A", "means", "COUNTRY - TOTAL, Total", "Total, PP"): 4463.47,
    ("B71AS", "shares", "COUNTRY - TOTAL, Total", "Cash"): 57.53,
    ("B73A", "means", "COUNTRY - RURAL, Total", "Total, PP"): 3776.11,
    ("B71B", "means", "COUNTRY - TOTAL, Total", "Cash, Pc"): 2567.89,
    ("B72A", "means", "COUNTRY - URBAN, Total", "Total, PHh"): 29163.83,
}
for (table_id, kind, geo, category), expected in checks.items():
    rows = means if kind == "means" else shares
    found = [row["value"] for row in rows if row["table"] == table_id and row["geo"] == geo and row["category"] == category]
    if found != [expected]:
        raise SystemExit((table_id, geo, category, found))
if any(row["category"].startswith("Not Stated") or row["value"] == "-" for row in means + shares):
    raise SystemExit("kept a dash")
if any("Salary" in row["category"] or "Wage" in row["category"] for row in means + shares):
    raise SystemExit("kept an income source")
if len({row["id"] for row in means}) != len(means) or len({row["id"] for row in shares}) != len(shares):
    raise SystemExit("duplicate id")
for name, rows in (("et_hce.jsonl", means), ("et_hce_share.jsonl", shares)):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
    print(name, len(rows), flush=True)
