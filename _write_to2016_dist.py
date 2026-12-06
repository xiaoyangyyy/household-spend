# -*- coding: utf-8 -*-
"""Tables 70-79 of the Tonga 2015/2016 HIES report."""
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
OUT = ROOT / "to_hies2016.jsonl"
PAGE = "https://tongastats.gov.to/survey/hies-survey/"
FILE = "https://tongastats.gov.to/download/47/household-income-expenditure-survey/1160/household-income-and-expenditure-survey-report-2015-2016.pdf"
PCT = re.compile(r"\d+%")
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
    mode = False
    title = ""
    table = ""
    for page in reader.pages:
        text = page.extract_text() or ""
        if "List of tables" in text:
            mode = False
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
                mode = 70 <= number <= 79
                continue
            if not mode:
                continue
            if line.startswith(("Non-consumption", "Investment", "Figure")):
                mode = False
                continue
            found = [int(token[:-1]) for token in PCT.findall(line)]
            if len(found) != 7:
                continue
            label = tidy(PCT.sub(" ", line)).strip(" -")
            if not label or blocked(label) or label.lower().startswith("total expenditure"):
                continue
            for kind, value in zip(TYPES, found):
                rows.append({
                    "geo": geo_from(title),
                    "category": f"{label}, {kind}",
                    "value": value,
                    "unit": "%",
                    "statistic": title,
                    "table": table,
                })

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="T70", geo="Total", category="Food and non-alcoholic beverages, Cash", value=24),
        find(table="T70", geo="Total", category="Food and non-alcoholic beverages, Total", value=33),
        find(table="T70", geo="Total", category="Housing, water, electricity, gas, Imputed rents", value=13),
        find(table="T70", geo="Total", category="Health, Total", value=0),
        find(table="T70", geo="Total", category="Total consumption expenditure, Total", value=88),
        find(table="T71", geo="urban", category="Food and non-alcoholic beverages, Total", value=29),
        find(table="T79", geo="Ongo Niua", category="Food and non-alcoholic beverages, Total"),
    ]
    for index, hit in enumerate(checks):
        if index == 6:
            if len(hit) != 1:
                raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
            continue
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
    for row in rows:
        if any(word in row["category"].lower() for word in ("donation", "tax", "land and house")):
            raise SystemExit(row)
    existing = OUT.read_text(encoding="utf-8").splitlines()
    start = len(existing)
    with OUT.open("a", encoding="utf-8", newline="\n") as handle:
        for offset, row in enumerate(rows, start=start + 1):
            body = {
                "id": f"TO-HIES-2016-P-{offset}",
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
    print("added", len(rows), "file", start + len(rows), "t79", checks[6][0]["value"], flush=True)


if __name__ == "__main__":
    main()
