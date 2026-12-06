# -*- coding: utf-8 -*-
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
sys.path.insert(0, str(ROOT / "_probe"))
from bd_food import parse_food
PDF = ROOT / "_probe" / "bd_hies2022_tables.pdf"
PAGE = "https://bbs.gov.bd/pages/static-pages/6922dc57933eb65569e0fd4c"
URL = "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-bbs/2024/12/bb833d285e814b04b31bcd18b2fae7bb.pdf"
SHARES = (
    "Food & Beverage",
    "Clothing and Footwear",
    "Housing and House Rent",
    "Fuel & Lighting",
    "Household effects",
    "Medical",
    "Education",
    "Miscellaneous item",
)
TABLES = {
    21: (
        "Table 21: Distribution of consumption expenditure of major groups of item by monthly household income groups, 2022",
        "Average monthly consumption exp.",
        "Fuel & Lighting",
    ),
    22: (
        "Table 22: Distribution of consumption expenditure of major groups of item by monthly household per capita income groups, 2022",
        "Average monthly consumption exp. per HH",
        "Fuel & Lighting",
    ),
    23: (
        "Table 23: Distribution of consumption expenditure of major groups of item by monthly household expenditure groups, 2022",
        "Average monthly consumption exp. per HH",
        "Fuel & Lighting",
    ),
    24: (
        "Table 24: Distribution of consumption expenditure of major groups of item by monthly household per capita expenditure groups, 2022",
        "Average monthly consumption exp. per HH",
        "Fuel & Ligting",
    ),
}
PAGE_TABLE = {56: 21, 57: 21, 58: 22, 59: 22, 60: 23, 61: 23, 62: 24, 63: 24}
LINE = re.compile(
    r"^(< \d+|\d+ - \d+|\d+ \+|Total)"
    r"\s+(\d+(?:\.\d+)?)"
    r"\s+(\d+(?:\.\d+)?)"
    r"\s+100"
    r"\s+(\d+(?:\.\d+)?(?:\s+\d+(?:\.\d+)?){7})"
    r"\s*$"
)


def number(text):
    value = Decimal(text)
    if value == value.to_integral():
        return int(value)
    return float(value)


def categories(fuel):
    names = list(SHARES)
    names[3] = fuel
    return names


def main():
    reader = PdfReader(str(PDF))
    if len(reader.pages) != 328:
        raise SystemExit(len(reader.pages))
    if "Detailed Tables" not in (reader.pages[0].extract_text() or ""):
        raise SystemExit("cover")
    amounts = []
    shares = []
    seen = set()
    counts = {21: 0, 22: 0, 23: 0, 24: 0}
    section = None
    for pdf_page, table in PAGE_TABLE.items():
        text = reader.pages[pdf_page - 1].extract_text() or ""
        statistic, amount_name, fuel = TABLES[table]
        names = categories(fuel)
        for raw in text.splitlines():
            line = " ".join(raw.split())
            if line in ("National", "Rural", "Urban"):
                section = line
                continue
            match = LINE.match(line)
            if not match:
                continue
            if section not in ("National", "Rural", "Urban"):
                raise SystemExit((pdf_page, line))
            label, _household_percent, taka, share_text = match.groups()
            parts = share_text.split()
            if len(parts) != 8:
                raise SystemExit((line, parts))
            counts[table] += 1
            geo = section + ", " + label
            amount_id = f"BD-HIES-T{table}-{counts[table]}"
            if amount_id in seen:
                raise SystemExit(amount_id)
            seen.add(amount_id)
            amounts.append({
                "id": amount_id,
                "geo": geo,
                "year": "2022",
                "category": amount_name,
                "value": number(taka),
                "unit": "Taka",
                "statistic": statistic,
                "source": "bbs-hies",
                "table": str(table),
                "source_url": URL,
                "page": PAGE,
                "authority": "Bangladesh Bureau of Statistics",
                "text_language": "en",
            })
            for index, (category, part) in enumerate(zip(names, parts), start=1):
                share_id = f"BD-HIES-T{table}S-{counts[table]}-{index}"
                if share_id in seen:
                    raise SystemExit(share_id)
                seen.add(share_id)
                shares.append({
                    "id": share_id,
                    "geo": geo,
                    "year": "2022",
                    "category": category,
                    "value": number(part),
                    "unit": "percent",
                    "statistic": statistic,
                    "source": "bbs-hies",
                    "table": str(table),
                    "source_url": URL,
                    "page": PAGE,
                    "authority": "Bangladesh Bureau of Statistics",
                    "text_language": "en",
                })
    if counts != {21: 60, 22: 60, 23: 60, 24: 60}:
        raise SystemExit(counts)
    national = next(row for row in amounts if row["id"] == "BD-HIES-T21-20")
    if national["geo"] != "National, Total" or national["value"] != 30603.46:
        raise SystemExit(national)
    food = next(row for row in shares if row["id"] == "BD-HIES-T21S-20-1")
    if food["value"] != 45.76 or food["category"] != "Food & Beverage":
        raise SystemExit(food)
    rural = next(row for row in amounts if row["id"] == "BD-HIES-T21-40")
    urban = next(row for row in amounts if row["id"] == "BD-HIES-T21-60")
    if rural["geo"] != "Rural, Total" or rural["value"] != 26206.83:
        raise SystemExit(rural)
    if urban["geo"] != "Urban, Total" or urban["value"] != 39971.38:
        raise SystemExit(urban)
    reprint = next(row for row in amounts if row["id"] == "BD-HIES-T22-20")
    if reprint["value"] != 30603.46 or reprint["table"] != "22":
        raise SystemExit(reprint)
    if any(row["category"].startswith("%") for row in amounts + shares):
        raise SystemExit("household percent")
    zero_education = next(row for row in shares if row["id"] == "BD-HIES-T23S-1-7")
    if zero_education["value"] != 0 or zero_education["category"] != "Education":
        raise SystemExit(zero_education)
    ligting = next(row for row in shares if row["id"] == "BD-HIES-T24S-1-4")
    if ligting["category"] != "Fuel & Ligting":
        raise SystemExit(ligting)

    food = parse_food(str(PDF))
    if len(food) != 305:
        raise SystemExit(len(food))
    food_stat = "Table 29: Percentage distribution of food expenditure by COICOP food items and locality"
    for index, (serial, code, name, national, rural, urban) in enumerate(food, start=1):
        for geo, value in (("National", national), ("Rural", rural), ("Urban", urban)):
            row = {
                "id": f"BD-HIES-T29-{index}-{geo[0]}",
                "geo": geo,
                "year": "2022",
                "category": name,
                "value": number(value),
                "unit": "percent",
                "statistic": food_stat,
                "source": "bbs-hies",
                "table": "29",
                "source_url": URL,
                "page": PAGE,
                "authority": "Bangladesh Bureau of Statistics",
                "text_language": "en",
            }
            if code:
                row["code"] = code
            if serial:
                row["line"] = serial
            if row["id"] in seen:
                raise SystemExit(row["id"])
            seen.add(row["id"])
            shares.append(row)
    rice = next(row for row in shares if row["id"] == "BD-HIES-T29-3-N")
    if rice["value"] != 17.84 or rice["category"] != "Rice and rice products":
        raise SystemExit(rice)
    rice_rural = next(row for row in shares if row["id"] == "BD-HIES-T29-3-R")
    if rice_rural["value"] != 19.88:
        raise SystemExit(rice_rural)
    restaurant = next(row for row in shares if row.get("code") == "011111" and "Restaurant" in row["category"])
    if restaurant["value"] != 6.28 or not restaurant["category"].endswith("household)"):
        raise SystemExit(restaurant)

    def dump(path, rows):
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
            newline="\n",
        )

    dump(ROOT / "bd_hies.jsonl", amounts)
    dump(ROOT / "bd_hies_share.jsonl", shares)
    print("amounts", len(amounts), "shares", len(shares), flush=True)


if __name__ == "__main__":
    main()
