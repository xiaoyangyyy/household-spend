# -*- coding: utf-8 -*-
"""COICOP class totals in the Tonga 2015/2016 HIES report."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
OUT = ROOT / "to_hies2016.jsonl"
PAGE = "https://tongastats.gov.to/survey/hies-survey/"
FILE = "https://tongastats.gov.to/download/47/household-income-expenditure-survey/1160/household-income-and-expenditure-survey-report-2015-2016.pdf"
PDFTOTEXT = r"C:\Program Files\MiKTeX\miktex\bin\x64\pdftotext.exe"
LAYOUT = ROOT / "_probe" / "to2016_class_layout.txt"
NUM = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
NAMES = (
    "Cash",
    "Subsistence",
    "Cash - gifts",
    "Home produced - gifts",
    "Imputed rents",
    "Income in kind consumed",
    "Total",
)
DIVISIONS = (
    "Food and non-alcoholic beverages",
    "Alcoholic beverages, tobacco",
    "Clothing and footwear",
    "Housing, water, electricity, gas",
    "Furnishings, HH equipment",
    "Health",
    "Transport",
    "Communication",
    "Recreation and culture",
    "Education",
    "Restaurants and hotels",
    "Miscellaneous goods and services",
)
STOP = ("current transfer", "taxes", "investment", "donation", "non-consumption")


def tidy(text):
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-")
    return re.sub(r"[ \t]+", " ", text).strip()


def as_number(token):
    return int(token.replace(",", ""))


def geo_from(title):
    low = title.lower()
    if "ongo niua" in low:
        return "Ongo Niua"
    if "ha'apai" in low or "haapai" in low:
        return "Ha'apai"
    if "vava" in low:
        return "Vava'u"
    if "eua" in low:
        return "'Eua"
    if "tongatapu" in low and "urban" in low:
        return "Tongatapu (urban)"
    if "tongatapu" in low and "rural" in low:
        return "Tongatapu (rural)"
    if "tongatapu" in low:
        return "Tongatapu"
    if "urban" in low:
        return "urban"
    if "rural" in low:
        return "rural"
    return "Total"


def centers_of(lines):
    ends = []
    for line in lines:
        for match in NUM.finditer(line):
            if match.start() >= 25:
                ends.append(match.end())
    if not ends:
        return []
    ends.sort()
    groups = [[ends[0]]]
    for end in ends[1:]:
        if end - groups[-1][-1] <= 4:
            groups[-1].append(end)
        else:
            groups.append([end])
    return [round(sum(group) / len(group)) for group in groups]


def columns_of(centers):
    if not centers:
        return []
    if len(centers) == 7:
        return list(zip(centers, NAMES))
    if centers[-1] < 105 and len(centers) <= 3:
        if len(centers) == 3:
            labels = ["Cash", "Cash - gifts", "Total"]
        elif len(centers) == 2:
            labels = ["Cash", "Total"]
        else:
            labels = ["Total"]
        return list(zip(centers, labels))
    gaps = [right - left for left, right in zip(centers, centers[1:])]
    pitch = sorted(gaps)[len(gaps) // 2]
    labels = [NAMES[0]]
    name_index = 0
    for gap in gaps[:-1]:
        name_index += max(1, round(gap / pitch))
        labels.append(NAMES[min(name_index, 5)])
    labels.append("Total")
    if len(labels) != len(centers):
        raise SystemExit(("columns", centers, labels))
    return list(zip(centers, labels))


def column_of(end, columns):
    name = min(columns, key=lambda item: abs(item[0] - end))
    if abs(name[0] - end) > 4:
        return None
    return name[1]


def main():
    subprocess.run(
        [PDFTOTEXT, "-f", "101", "-l", "132", "-layout", str(ROOT / "_probe" / "to_hies2016.pdf"), str(LAYOUT)],
        check=True,
        capture_output=True,
    )
    text = LAYOUT.read_text(encoding="utf-8")
    pages = re.split(r"\f", text)
    rows = []
    title = ""
    table = ""
    group = ""
    stopped = False
    pending = ""
    for page in pages:
        lines = page.splitlines()
        columns = columns_of(centers_of(lines))
        index = 0
        while index < len(lines):
            raw = lines[index]
            line = raw.rstrip()
            index += 1
            folded = tidy(line)
            if not folded or folded.lower().startswith("household expenditure by coicop"):
                continue
            match = re.match(r"Table (\d+):", folded)
            if match:
                number = int(match.group(1))
                if number >= 98:
                    table = ""
                    continue
                title = folded
                table = f"T{number}"
                group = ""
                stopped = False
                pending = ""
                continue
            if not table:
                continue
            if any(folded.startswith(name) for name in DIVISIONS):
                group = folded
                stopped = False
                pending = ""
                continue
            if any(word in folded.lower() for word in STOP) or folded == "Total":
                stopped = True
                group = ""
                pending = ""
                continue
            found = list(NUM.finditer(line))
            found = [item for item in found if item.start() >= 25]
            if not found:
                if folded[:1].islower() and pending:
                    pending = tidy(pending + " " + folded)
                elif not folded[:1].islower():
                    pending = folded
                continue
            if stopped or not group:
                pending = ""
                continue
            label = tidy(line[:found[0].start()])
            if not label:
                label = pending
            pending = ""
            if index < len(lines):
                nxt = tidy(lines[index])
                if nxt and nxt[:1].islower() and not NUM.search(lines[index]):
                    label = tidy(label + " " + nxt)
                    index += 1
            if not label or label.lower().startswith("sub-total") and False:
                continue
            placed = []
            for item in found:
                name = column_of(item.end(), columns)
                if name is None:
                    raise SystemExit(("column", table, label, item.group(), item.end(), columns))
                placed.append((name, as_number(item.group())))
            total = [value for name, value in placed if name == "Total"]
            parts = [value for name, value in placed if name != "Total"]
            if len(total) != 1 or not parts:
                raise SystemExit(("shape", table, label, placed, line))
            if abs(total[0] - sum(parts)) > 20:
                raise SystemExit(("sum", table, label, placed, total[0] - sum(parts)))
            for name, value in placed:
                rows.append({
                    "table": table,
                    "geo": geo_from(title),
                    "category": f"{label}, {name}",
                    "value": value,
                    "statistic": f"{title}; {group}",
                })

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="T88", geo="Total", category="Bread and cereals, Cash", value=24753060),
        find(table="T88", geo="Total", category="Bread and cereals, Total", value=25677810),
        find(table="T88", geo="Total", category="Coffee, tea and cocoa, Cash - gifts", value=25880),
        find(table="T88", geo="Total", category="Sub-total, Total", value=179387090),
        find(table="T88", geo="Total", category="Imputed rentals of owner occupiers, Imputed rents", value=56853330),
        find(table="T88", geo="Total", category="Spirits, Cash", value=3599200),
        find(table="T88", geo="Total", category="Motor cars, Cash", value=17938530),
        find(table="T88", category="Glassware, tableware and HH utensiles, Cash - gifts", value=11190),
        find(table="T88", geo="Total", category="Income in kind from employer, Income in kind consumed", value=1013410),
        find(table="T97", geo="Ongo Niua", category="Income in kind from employer, Income in kind consumed", value=36560),
        find(table="T89", geo="urban", category="Bread and cereals, Cash"),
    ]
    for index, hit in enumerate(checks):
        if index == 11:
            if len(hit) != 1:
                raise SystemExit(f"urban bread {len(hit)}")
            continue
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
    coffee_sub = find(table="T88", geo="Total", category="Coffee, tea and cocoa, Subsistence")
    if coffee_sub:
        raise SystemExit(coffee_sub)
    if any(any(word in row["category"].lower() for word in ("tax", "investment", "transfer", "donation")) for row in rows):
        raise SystemExit("non-consumption written")
    if len({row["table"] for row in rows}) != 10:
        raise SystemExit(sorted({row["table"] for row in rows}))
    existing = OUT.read_text(encoding="utf-8").splitlines()
    start = len(existing)
    with OUT.open("a", encoding="utf-8", newline="\n") as handle:
        for offset, row in enumerate(rows, start=start + 1):
            body = {
                "id": f"TO-HIES-2016-C-{offset}",
                "geo": row["geo"],
                "year": "2015/2016",
                "category": row["category"],
                "value": row["value"],
                "unit": "TOP",
                "statistic": row["statistic"],
                "source": "tsd-hies",
                "table": row["table"],
                "source_url": FILE,
                "page": PAGE,
                "authority": "Tonga Statistics Department",
                "text_language": "en",
            }
            handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    print("added", len(rows), "file", start + len(rows), "urban bread", checks[8][0]["value"], flush=True)


if __name__ == "__main__":
    main()
