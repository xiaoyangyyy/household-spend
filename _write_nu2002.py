# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://niuestatistics.nu/census/other-surveys/"
FILE = "https://niuestatistics.nu/download/35/census/1286/niue_hies_2002_report.pdf"
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?")
reader = PdfReader(str(ROOT / "_probe" / "nu_hies2002.pdf"))
rows = []
section = None
pending = ""
category = ""
orphan = None


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def as_number(token):
    if "," in token:
        return int(token.replace(",", ""))
    if "." in token:
        return float(token)
    return int(token)


def add(table, category, value, unit, statistic):
    rows.append({
        "id": "",
        "geo": "Niue",
        "year": "2002",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nsu-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Niue Statistics Unit",
        "text_language": "en",
    })


def pair(tokens):
    values = [as_number(token) for token in tokens]
    if len(values) == 1:
        return (("Cash / credit", values[0]),)
    if len(values) == 2:
        return (("Cash / credit", values[0]), ("Home consumption", values[1]))
    return ()


for page in reader.pages:
    if section == "done":
        break
    for raw in (page.extract_text() or "").splitlines():
        line = tidy(raw)
        if not line:
            continue
        if "---" in line:
            continue
        if line.startswith("5.1 Total annual expenditure"):
            section = "T5.1"
            pending = ""
            continue
        if line.startswith("5.24 "):
            section = "T5.24"
            pending = ""
            category = ""
            orphan = None
            continue
        if line.startswith("5.25 "):
            section = "T5.25"
            category = ""
            continue
        if line.startswith("5.26 "):
            section = "T5.26"
            category = ""
            continue
        if line.startswith("Appendix") or line.startswith("5.2 "):
            if section == "T5.1":
                section = None
            elif section in {"T5.24", "T5.25", "T5.26"} and line.startswith("Appendix"):
                section = "done"
                break
            continue
        if section == "T5.1":
            if not re.search(r"\d", line):
                if line.startswith("Annual"):
                    pending = line
                elif pending.startswith("Annual") and "payment" in line.lower():
                    pending = tidy(pending + " " + line)
                else:
                    pending = ""
                continue
            label = tidy(pending + " " + line)
            pending = ""
            found = NUMBER.findall(label)
            name = tidy(NUMBER.sub(" ", label))
            if len(found) < 2 or len(re.sub(r"[^A-Za-z]", "", name)) < 3:
                continue
            if "gift" in name.lower() and "received" in name.lower():
                continue
            add("T5.1", name, as_number(found[0]), "NZD", "5.1 Total annual expenditure and type")
            add("T5.1", name + ", % Total", as_number(found[1]), "%", "5.1 Total annual expenditure and type")
        elif section == "T5.24":
            if "Households" in line and not line.startswith("%"):
                found = NUMBER.findall(line)
                name = tidy(line.split("Households")[0])
                if name:
                    category = name
                else:
                    category = ""
                    orphan = {"households": found}
                continue
            if line.startswith("Expendtiure") or line.startswith("Total Expendtiure"):
                found = NUMBER.findall(line)
                name = "Total" if line.startswith("Total") else category
                if not name and orphan is not None:
                    orphan["expenditure"] = found
                    continue
                for kind, value in pair(found):
                    add("T5.24", name + ", " + kind, value, "NZD", "5.24 Household total annual food expenditure")
                continue
            if line.startswith("Weekly est. exp"):
                found = NUMBER.findall(line)
                target = category
                bucket = None if target else orphan
                if bucket is not None:
                    bucket["weekly"] = found
                    continue
                for kind, value in pair(found):
                    add("T5.24", target + ", " + kind + ", Weekly est. exp", value, "NZD", "5.24 Household total annual food expenditure")
                continue
            if line.startswith("Avg expend."):
                found = NUMBER.findall(line)
                target = category
                if not target and orphan is not None:
                    orphan["average"] = found
                    continue
                for kind, value in pair(found):
                    add("T5.24", target + ", " + kind + ", Avg expend.", value, "NZD", "5.24 Household total annual food expenditure")
                continue
            if "Take-aways" in line:
                category = "Take-aways & food eaten outside the home"
                if orphan:
                    for key, suffix in (("expenditure", ""), ("weekly", ", Weekly est. exp"), ("average", ", Avg expend.")):
                        for kind, value in pair(orphan.get(key, [])):
                            add("T5.24", category + ", " + kind + suffix, value, "NZD", "5.24 Household total annual food expenditure")
                    orphan = None
        elif section in {"T5.25", "T5.26"}:
            statistic = "5.25 Household total annual household operation expenditure" if section == "T5.25" else "5.26 Household total annual transport expenditure"
            if "Households" in line and not line.startswith("%"):
                category = tidy(line.split("Households")[0])
                continue
            if category and (line.startswith("Expenditure") or line.startswith("Total Expenditure")):
                found = NUMBER.findall(line)
                if len(found) == 1:
                    name = "Total" if line.startswith("Total") else category
                    add(section, name, as_number(found[0]), "NZD", statistic)
                continue
            if category and line.startswith("Weekly est. exp"):
                found = NUMBER.findall(line)
                if len(found) == 1:
                    add(section, category + ", Weekly est. exp", as_number(found[0]), "NZD", statistic)
                continue
            if category and (line.startswith("Avg expend.") or line.startswith("Avg. expend.")):
                found = NUMBER.findall(line)
                if len(found) == 1:
                    add(section, category + ", Avg expend.", as_number(found[0]), "NZD", statistic)

cash = [row["value"] for row in rows if row["table"] == "T5.24" and row["category"].endswith(", Cash / credit") and not row["category"].startswith("Total")]
assert sum(cash) == 3374677
by = {(row["table"], row["category"]): row["value"] for row in rows}
assert by[("T5.24", "Vegetables, Home consumption")] == 988496
assert by[("T5.1", "Annual food payments")] == 3374677
assert by[("T5.1", "Annual home consumption")] == 2027396
assert by[("T5.1", "Total")] == 15965681
assert by[("T5.1", "Annual insurance payments, % Total")] == 0.0
assert by[("T5.1", "Annual benfit cont. payments")] == 82859
assert by[("T5.24", "Fruit, Cash / credit")] == 123191
assert by[("T5.24", "Fruit, Home consumption")] == 277285
assert by[("T5.24", "Take-aways & food eaten outside the home, Cash / credit")] == 396378
assert by[("T5.24", "Total, Home consumption")] == 2020919
assert by[("T5.25", "Total")] == 1809888
assert by[("T5.25", "Household services")] == 893824
assert by[("T5.26", "Total")] == 1868338
assert by[("T5.26", "Vehicle purchases")] == 959940
assert all("received" not in row["category"].lower() for row in rows)
assert all(row["value"] != 324 for row in rows)
assert all(row["value"] != 504 for row in rows)
assert len(rows) > 80

for number, row in enumerate(rows, start=1):
    row["id"] = f"NU-HIES-2002-{row['table']}-{number}"

path = ROOT / "nu_hies2002.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
