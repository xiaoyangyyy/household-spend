# -*- coding: utf-8 -*-
"""Top expenditure items in the Tonga 2015/2016 HIES report."""
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
OUT = ROOT / "to_hies2016.jsonl"
PAGE = "https://tongastats.gov.to/survey/hies-survey/"
FILE = "https://tongastats.gov.to/download/47/household-income-expenditure-survey/1160/household-income-and-expenditure-survey-report-2015-2016.pdf"
PCT = re.compile(r"\d+(?:\.\d+)?%")
GEOS = (
    "Tongatapu - urban",
    "Tongatapu - rural",
    "Vava'u",
    "Ha'apai",
    "'Eua",
    "Ongo Niua",
    "Total",
)
SKIP = ("church", "cash transfer", "donation", "tax")


def tidy(text):
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", text).strip()


def as_percent(token):
    body = token[:-1]
    if "." in body:
        return float(body)
    return int(body)


def main():
    reader = PdfReader(str(ROOT / "_probe" / "to_hies2016.pdf"))
    rows = []
    table = ""
    title = ""
    for page in reader.pages:
        text = page.extract_text() or ""
        if "List of tables" in text:
            table = ""
            continue
        for raw in text.splitlines():
            line = tidy(raw)
            if not line:
                continue
            match = re.match(r"Table (\d+):", line)
            if match:
                number = int(match.group(1))
                title = line
                table = f"T{number}" if number in {13, 14, 19, 20, 21} else ""
                continue
            if not table:
                continue
            if line.startswith(("Figure", "The ", "Looking", "In terms", "Major ", "Table ")):
                if line.startswith("Table "):
                    continue
                table = ""
                continue
            found = PCT.findall(line)
            expected = 14 if table == "T14" else 7
            if len(found) != expected:
                continue
            label = tidy(PCT.sub(" ", line)).strip(" -")
            if not label or any(word in label.lower() for word in SKIP):
                continue
            values = [as_percent(token) for token in found]
            if table == "T14":
                pairs = list(zip(GEOS, values[0::2], values[1::2]))
                for geo, cash, subsist in pairs:
                    rows.append((table, title, geo, f"{label}, Cash", cash))
                    rows.append((table, title, geo, f"{label}, Subsist", subsist))
            else:
                for geo, value in zip(GEOS, values):
                    rows.append((table, title, geo, label, value))

    def find(table, geo, category):
        return [row for row in rows if row[0] == table and row[2] == geo and row[3] == category]

    checks = [
        ("T13", "Total", "Tubers (taro, cassava, etc.)", 15),
        ("T13", "Ongo Niua", "Bread", 0),
        ("T13", "Total", "Preserved meat (cormed beef)", 2),
        ("T14", "Ongo Niua", "Tubers (taro, cassava, etc.), Cash", 0),
        ("T14", "Ongo Niua", "Tubers (taro, cassava, etc.), Subsist", 100),
        ("T14", "Total", "Tubers (taro, cassava, etc.), Cash", 31),
        ("T14", "Total", "Chicken (fresh of frozen), Cash", 99),
        ("T19", "Total", "Imputed rents", 10),
        ("T19", "Ongo Niua", "Purchase of vehicles", 0),
        ("T20", "Total", "Fuel", 6.9),
        ("T20", "Ongo Niua", "Purchase of vehicles", 0.0),
        ("T21", "Total", "Tubers (taro, cassava, etc)", 55),
        ("T21", "Total", "Seafood", 2),
        ("T21", "Ongo Niua", "Chicken", 0),
    ]
    for index, (table, geo, category, value) in enumerate(checks):
        hit = find(table, geo, category)
        if len(hit) != 1 or hit[0][4] != value or type(hit[0][4]) is not type(value):
            raise SystemExit(f"check {index} {hit[:1]}")
    if any("church" in row[3].lower() or "transfer" in row[3].lower() for row in rows):
        raise SystemExit("transfer written")
    existing = OUT.read_text(encoding="utf-8").splitlines()
    start = len(existing)
    with OUT.open("a", encoding="utf-8", newline="\n") as handle:
        for offset, (table, title, geo, category, value) in enumerate(rows, start=start + 1):
            body = {
                "id": f"TO-HIES-2016-F-{offset}",
                "geo": geo,
                "year": "2015/2016",
                "category": category,
                "value": value,
                "unit": "%",
                "statistic": title,
                "source": "tsd-hies",
                "table": table,
                "source_url": FILE,
                "page": PAGE,
                "authority": "Tonga Statistics Department",
                "text_language": "en",
            }
            handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    print("added", len(rows), "file", start + len(rows), flush=True)


if __name__ == "__main__":
    main()
