# -*- coding: utf-8 -*-
"""Further expenditure tables from the Tonga 2015/2016 HIES report."""
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
OUT = ROOT / "to_hies2016.jsonl"
PAGE = "https://tongastats.gov.to/survey/hies-survey/"
FILE = "https://tongastats.gov.to/download/47/household-income-expenditure-survey/1160/household-income-and-expenditure-survey-report-2015-2016.pdf"
CELL = re.compile(r"(?<!\d)(\d{1,3}(?:,\d{3})*|\d+)|(?<![A-Za-z])-(?![A-Za-z])")
PCT = re.compile(r"\d+%")
FIVE = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
SHARE_GEOS = (
    "Tongatapu - urban",
    "Tongatapu - rural",
    "Vava'u",
    "Ha'apai",
    "'Eua",
    "Ongo Niua",
    "Total",
)
AMOUNT_FIELDS = (
    "Total household expenditure",
    "Average household expenditure",
    "Median household expenditure",
    "Average per capita expenditure",
    "Median per capita expenditure",
)
TYPES = (
    "Cash",
    "Subsistence",
    "Cash - gifts",
    "Home produced - gifts",
    "Imputed rents",
    "Income in kind consumed",
    "Total",
)
SKIP_WORDS = ("donation", "tax", "investment", "plant", "land and house")


def tidy(text):
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", text).strip()


def as_number(token):
    return int(token.replace(",", ""))


def cells(line):
    found = []
    for match in CELL.finditer(line):
        found.append(None if match.group(1) is None else as_number(match.group(1)))
    return found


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


def blocked(label):
    low = label.lower()
    return any(word in low for word in SKIP_WORDS)


def main():
    reader = PdfReader(str(ROOT / "_probe" / "to_hies2016.pdf"))
    rows = []
    mode = None
    title = ""
    table = ""
    for page in reader.pages:
        text = page.extract_text() or ""
        if "List of tables" in text:
            mode = None
            continue
        for raw in text.splitlines():
            line = tidy(raw)
            if not line:
                continue
            match = re.match(r"Table (\d+):", line)
            if match:
                number = int(match.group(1))
                title = line
                table = f"T{number}"
                if 22 <= number <= 69:
                    mode = "matrix"
                elif number in {10, 12, 16, 18}:
                    mode = "share"
                elif number in {11, 15, 17}:
                    mode = "strata"
                else:
                    mode = None
                continue
            if mode is None:
                continue
            if line.startswith(("Non-consumption", "Investment", "Figure", "Table ")):
                mode = None
                continue
            if mode == "matrix":
                found = cells(line)
                if len(found) != 7:
                    continue
                cut = CELL.search(line)
                label = line[:cut.start()].strip(" -")
                if not label or blocked(label) or label.lower().startswith("total expenditure"):
                    continue
                unit = "TOP '000" if "000" in title else "TOP"
                for kind, value in zip(TYPES, found):
                    if value is None:
                        continue
                    rows.append({
                        "geo": geo_from(title),
                        "category": f"{label}, {kind}",
                        "value": value,
                        "unit": unit,
                        "statistic": title,
                        "table": table,
                    })
            elif mode == "share":
                found = [int(token[:-1]) for token in PCT.findall(line)]
                if len(found) != 7:
                    continue
                label = tidy(PCT.sub(" ", line)).strip(" -")
                if not label or blocked(label):
                    continue
                for geo, value in zip(SHARE_GEOS, found):
                    rows.append({
                        "geo": geo,
                        "category": label,
                        "value": value,
                        "unit": "%",
                        "statistic": title,
                        "table": table,
                    })
            elif mode == "strata":
                found = FIVE.findall(line)
                if len(found) != 5:
                    continue
                label = tidy(FIVE.sub(" ", line)).strip(" -")
                if label not in {"Tongatapu - urban", "Tongatapu - rural", "Vava'u", "Ha'apai", "'Eua", "Ongo Niua", "Total"}:
                    continue
                for category, token in zip(AMOUNT_FIELDS, found):
                    rows.append({
                        "geo": label,
                        "category": category,
                        "value": as_number(token),
                        "unit": "TOP",
                        "statistic": title,
                        "table": table,
                    })

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="T22", geo="Total", category="Food and non-alcoholic beverages, Cash", value=132405),
        find(table="T22", geo="Total", category="Food and non-alcoholic beverages, Total", value=179387),
        find(table="T22", geo="Total", category="Housing, water, electricity, gas, Imputed rents", value=69750),
        find(table="T22", geo="Total", category="Alcoholic beverages, Tobacco, Cash - gifts", value=2),
        find(table="T22", geo="Total", category="Total consumption expenditure, Total", value=482204),
        find(table="T23", geo="urban", category="Food and non-alcoholic beverages, Total", value=39080),
        find(table="T23", geo="urban", category="Alcoholic beverages, Tobacco, Cash - gifts", value=0),
        find(table="T24", geo="rural", category="Food and non-alcoholic beverages, Subsistence", value=27142),
        find(table="T10", geo="Total", category="Cash", value=67),
        find(table="T10", geo="'Eua", category="In-kind income consumed", value=0),
        find(table="T12", geo="Ongo Niua", category="Fish and seafood", value=23),
        find(table="T12", geo="Total", category="Coffee, tea and cocoa", value=1),
        find(table="T16", geo="Ongo Niua", category="Electricity", value=0),
        find(table="T11", geo="Total", category="Average household expenditure", value=10000),
        find(table="T15", geo="Total", category="Total household expenditure", value=111224620),
        find(table="T15", geo="Ha'apai", category="Median per capita expenditure", value=590),
    ]
    for index, hit in enumerate(checks):
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
    for row in rows:
        low = row["category"].lower()
        if any(word in low for word in ("donation", "tax", "investment", "land and house")):
            raise SystemExit(row)
    existing = OUT.read_text(encoding="utf-8").splitlines()
    start = len(existing)
    with OUT.open("a", encoding="utf-8", newline="\n") as handle:
        for offset, row in enumerate(rows, start=start + 1):
            body = {
                "id": f"TO-HIES-2016-D-{offset}",
                "geo": row["geo"],
                "year": "2015/2016",
                "category": row["category"],
                "value": row["value"],
                "unit": row["unit"],
                "statistic": row["statistic"],
                "source": "tsd-hies",
                "table": row["table"],
                "source_url": FILE,
                "page": PAGE,
                "authority": "Tonga Statistics Department",
                "text_language": "en",
            }
            handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    print("added", len(rows), "file", start + len(rows), flush=True)


if __name__ == "__main__":
    main()
