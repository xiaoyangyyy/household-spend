# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://vnso.gov.vu/images/Pictures/NSDP_Baseline/Analysis/Report/Income_Expenditure.pdf"
PAGE = "https://vnso.gov.vu/index.php/en/census-and-surveys/survey-reports"
reader = PdfReader(ROOT / "_probe" / "vu_income_exp.pdf")
NUM = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")


def page_lines():
    rows = []
    for page in reader.pages:
        text = page.extract_text() or ""
        text = text.replace("\u202f", " ").replace("\u00a0", " ")
        for raw in text.splitlines():
            line = re.sub(r"\s+", " ", raw).strip()
            if line:
                rows.append(line)
    return rows


def nums(text):
    parsed = []
    for token in NUM.findall(text):
        parsed.append(int(token.replace(",", "")))
    return parsed


def section(lines, start, end):
    def contents_line(index, line):
        return index < 203 and line.startswith(("Table", "Figure")) and re.search(r"\s\d{1,3}$", line) is not None

    begin = next(i for i, line in enumerate(lines) if line.startswith(start) and not contents_line(i, line))
    finish = next(i for i, line in enumerate(lines) if i > begin and line.startswith(end) and not contents_line(i, line))
    return lines[begin:finish]


def one(lines, prefix):
    hits = [line for line in lines if line.startswith(prefix) and re.match(r"\d", line[len(prefix):])]
    if len(hits) != 1:
        raise SystemExit(repr(prefix) + " " + str(len(hits)) + " " + str(hits[:3]))
    return hits[0][len(prefix):]


means = []
shares = []


def add(bucket, table, geo, year, category, value, unit, statistic):
    bucket.append({
        "id": f"VU-NSDP-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "vnso-nsdp",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Vanuatu National Statistics Office",
        "text_language": "en",
    })


lines = page_lines()
T1_CATS = (
    "FOOD, BEVERAGE", "ALCOHOL, TOBACCO, KAVA", "CLOTHING, FOOTWEAR", "HOUSING, UTILITIES",
    "FURNISHINGS, ASSETS", "HEALTH", "TRANSPORT", "COMMS.", "RECREATION, CULTURE", "EDUCATION",
    "RESTAURANT", "MISC.", "TRANSFERS", "TOTAL",
)
T1_GEOS = (
    "Torba - rural", "Sanma - rural", "Penama - rural", "Malampa - rural", "Shefa - rural", "Tafea - rural",
    "Sanma - urban", "Shefa - urban", "Urban", "Rural", "Male", "Female", "30 and under", "31 to 64",
    "65 and over", "With disability", "Without disability", "Lowest", "2", "3", "4", "Highest", "TOTAL",
)
stat1 = "Table 1 Average annual household expenditure (Vatu) by strata and COICOP Division"
block = section(lines, "Table 1 Average annual household expenditure", "Household income")
for geo in T1_GEOS:
    values = nums(one(block, geo + " "))
    if len(values) != 14:
        raise SystemExit(f"T1 {geo} {values}")
    for category, value in zip(T1_CATS, values):
        if category == "TRANSFERS":
            continue
        add(means, "T1", geo, "2019-2020", category, value, "Vatu", stat1)

T11_CATS = ("CASH", "FOOD AWAY FROM HOME", "GIFTS", "HOME PRODUCTION", "RENTS", "TOTAL")
stat11 = "Table 11 Total monthly household expenditure, by population group and expenditure source"
block = section(lines, "Table 11 Total monthly household expenditure", "Figure 10")
block += section(lines, "65 and over 276,852,411", "The value of household expenditure were recorded")
for geo in (
    "Torba - rural", "Sanma - rural", "Penama - rural", "Malampa - rural", "Shefa - rural", "Tafea - rural",
    "Sanma - urban", "Shefa - urban", "Urban", "Rural", "Male", "Female", "30 and under", "31 to 64",
    "65 and over", "With disability", "Without Disability", "1", "2", "3", "4", "5", "TOTAL",
):
    values = nums(one(block, geo + " "))
    if len(values) != 6:
        raise SystemExit(f"T11 {geo} {values}")
    for category, value in zip(T11_CATS, values):
        add(means, "T11", geo, "2019-2020", category, value, "Vatu", stat11)

T12_CATS = (
    "FOOD, BEVERAGE", "HOUSING, UTILITIES", "TRANSPORT", "ALCOHOL, TOBACCO, KAVA", "RESTAURANTS",
    "MISCELLANEOUS", "COMMUNICATION", "FURNISHINGS, ASSETS", "EDUCATION", "CLOTHING, FOOTWEAR",
    "TRANSFERS", "RECREATION, CULTURE", "HEALTH",
)
stat12 = "Table 12 Composition of household expenditure, by COICOP Divisions 1 to 12 and cash transfers"
block = section(lines, "Tafea-rural 54%", "Figure 13")
for geo in (
    "Tafea-rural", "Shefa-rural", "Malampa-rural", "Penama-rural", "Sanma-rural", "Torba-rural",
    "National", "Rural", "Urban", "Highest", "4", "3", "2", "Lowest", "Without disability", "With disability",
    "65 and over", "31 to 64", "30 and under", "Female", "Male", "Shefa-urban", "Sanma-urban",
):
    values = nums(one(block, geo + " "))
    if len(values) != 13:
        raise SystemExit(f"T12 {geo} {values}")
    for category, value in zip(T12_CATS, values):
        if category == "TRANSFERS":
            continue
        add(shares, "T12", geo, "2019-2020", category, value, "%", stat12)

T14_CATS = (
    "VEGETABLES", "BREAD, CEREALS", "FRUIT", "FISH, SEAFOOD", "MEAT", "RESTAURANTS", "OTHER FOOD",
    "DAIRY", "OILS, FATS", "SUGAR, ACONFECTIONARY", "COFFEE, TEA, COCOA", "NON-aLCOHOLIC BEVERAGE", "CANTEENS",
)
stat14 = "Table 14 Composition of household expenditure on food and non-alcoholic beverages, by COICOP Divisions 1 to 12"
block = section(lines, "Table 14", "HOUSEHOLD WITH PERSONS WITHOUT DISABILITY")
for geo in (
    "National", "Rural", "Urban", "Highest", "4", "3", "2", "Lowest", "Without disability", "With disability",
    "65 and over", "31 to 64", "30 and under", "Female", "Male", "Shefa-urban", "Sanma-urban", "Tafea-rural",
    "Shefa-rural", "Malampa-rural", "Penama-rural", "Sanma-rural", "Torba-rural",
):
    values = nums(one(block, geo + " "))
    if len(values) != 13:
        raise SystemExit(f"T14 {geo} {values}")
    for category, value in zip(T14_CATS, values):
        add(shares, "T14", geo, "2019-2020", category, value, "%", stat14)

T15_CATS = (
    "IMPUTED RENTALS", "WATER", "ACTUAL RENTALS", "ELECTRICITY", "GAS", "SERVICES FOR MAINTENANCE",
    "SOLID FUELS", "LIQUID FUELS",
)
stat15 = "Table 15 Composition of household expenditure on housing, water and energy, by COICOP Division 5"
block = section(lines, "Table 15 Composition of household expenditure on housing", "The percentage breakdown of household expenditure on housing")
for geo in (
    "National", "Rural", "Urban", "Highest", "4", "3", "2", "Lowest", "Without disability", "With disability",
    "65 and over", "31 to 64", "30 and under", "Female", "Male", "Shefa-urban", "Sanma-urban", "Tafea-rural",
    "Shefa-rural", "Malampa-rural", "Penama-rural", "Sanma-rural", "Torba-rural",
):
    values = nums(one(block, geo + " "))
    if len(values) != 8:
        raise SystemExit(f"T15 {geo} {values}")
    for category, value in zip(T15_CATS, values):
        add(shares, "T15", geo, "2019-2020", category, value, "%", stat15)

T16_CATS = (
    "PUBLIC TRANSPORT, ROAD", "PUBLIC TRANSPORT, AIR", "FUEL", "MOTOR CAR", "PUBLIC TRANSPORT, SEA",
    "OTHER", "SPARE PARTS", "MAINTENANCE", "MOTORCYCLE",
)
stat16 = "Table 16 Composition of household expenditure on transportation, by COICOP Division 7"
block = section(lines, "Table 16 Composition of household expenditure on transportation", "Composition of expenditure on alcohol")
for geo in (
    "National", "Rural", "Urban", "Highest", "4", "3", "2", "Lowest", "Without disability", "With disability",
    "65 and over", "31 to 64", "30 and under", "Female", "Male", "Shefa-urban", "Sanma-urban", "Tafea-rural",
    "Shefa-rural", "Malampa-rural", "Penama-rural", "Sanma-rural", "Torba-rural",
):
    values = nums(one(block, geo + " "))
    if len(values) != 9:
        raise SystemExit(f"T16 {geo} {values}")
    for category, value in zip(T16_CATS, values):
        add(shares, "T16", geo, "2019-2020", category, value, "%", stat16)

T17_CATS = ("KAVA", "TOBACCO", "BEER", "WINE", "CEREMONIES", "SPIRITS", "BETEL NUT")
stat17 = "Table 17 Composition of household expenditure on alcohol, tobacco, kava and betel nut, by COICOP Division 2"
block = section(lines, "Table 17 Composition of household expenditure on alcohol", "The percentage breakdown of household expenditure on alcohol")
for geo in (
    "National", "Rural", "Urban", "Highest", "4", "3", "2", "Lowest", "Without disability", "With disability",
    "65 and over", "31 to 64", "30 and under", "Female", "Male", "Shefa-urban", "Sanma-urban", "Tafea-rural",
    "Shefa-rural", "Malampa-rural", "Penama-rural", "Sanma-rural", "Torba-rural",
):
    values = nums(one(block, geo + " "))
    if len(values) != 7:
        raise SystemExit(f"T17 {geo} {values}")
    for category, value in zip(T17_CATS, values):
        add(shares, "T17", geo, "2019-2020", category, value, "%", stat17)

stat23 = "Table 23 Average expenditure and income estimates compared with previous 2010 HIES"
block = section(lines, "Table 23", "The Percentage of households receiving income")
for geo in (
    "Torba - rural", "Sanma - rural", "Penama - rural", "Malampa - rural", "Shefa - rural", "Tafea - rural",
    "Sanma - urban", "Shefa - urban", "Urban", "Rural", "TOTAL",
):
    values = nums(one(block, geo + " "))
    if len(values) < 3:
        raise SystemExit(f"T23 {geo} {values}")
    for year, value in zip(("2019", "2010 nominal", "2010 real"), values[:3]):
        add(means, "T23", geo, year, "Average monthly household expenditure", value, "Vatu", stat23)

stat26 = "Table 26 Average monthly household expenditure, by national expenditure quintile"
block = section(lines, "Table 26 Average monthly household expenditure", "The Composition of Intermediate")
for geo in (
    "National", "Rural", "Urban", "Without disability", "With disability", "65 and over", "31 to 64",
    "30 and under", "Female", "Male", "Shefa-urban", "Sanma-urban",
):
    values = nums(one(block, geo + " "))
    if len(values) != 5:
        raise SystemExit(f"T26 {geo} {values}")
    for category, value in zip(("QUINTILE 1", "QUINTILE 2", "QUINTILE 3", "QUINTILE 4", "QUINTILE 5"), values):
        add(means, "T26", geo, "2019-2020", category, value, "Vatu", stat26)

by_mean = {(row["table"], row["geo"], row["year"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["category"]): row["value"] for row in shares}
assert by_mean[("T1", "TOTAL", "2019-2020", "TOTAL")] == 1221205
assert by_mean[("T1", "TOTAL", "2019-2020", "FOOD, BEVERAGE")] == 560026
assert by_mean[("T1", "Torba - rural", "2019-2020", "TOTAL")] == 754026
assert by_mean[("T11", "Torba - rural", "2019-2020", "TOTAL")] == 160660943
assert by_mean[("T11", "Urban", "2019-2020", "TOTAL")] == 2493349333
assert by_mean[("T11", "TOTAL", "2019-2020", "CASH")] == 4285677914
assert by_mean[("T11", "5", "2019-2020", "CASH")] == 1718149268
assert by_mean[("T23", "TOTAL", "2019", "Average monthly household expenditure")] == 101767
assert by_mean[("T23", "TOTAL", "2010 nominal", "Average monthly household expenditure")] == 76200
assert by_mean[("T23", "Shefa - urban", "2019", "Average monthly household expenditure")] == 163460
assert by_mean[("T26", "National", "2019-2020", "QUINTILE 1")] == 43162
assert by_mean[("T26", "National", "2019-2020", "QUINTILE 5")] == 177021
assert by_share[("T12", "National", "FOOD, BEVERAGE")] == 46
assert by_share[("T12", "National", "HOUSING, UTILITIES")] == 13
assert by_share[("T12", "Rural", "FOOD, BEVERAGE")] == 50
assert by_share[("T12", "National", "HEALTH")] == 0
assert by_share[("T14", "National", "VEGETABLES")] == 21
assert by_share[("T15", "National", "IMPUTED RENTALS")] == 61
assert by_share[("T15", "Torba-rural", "LIQUID FUELS")] == 11
assert by_share[("T16", "National", "PUBLIC TRANSPORT, ROAD")] == 72
assert by_share[("T16", "National", "MOTORCYCLE")] == 0
assert by_share[("T17", "National", "KAVA")] == 55
assert by_share[("T17", "National", "BETEL NUT")] == 0
assert all(row["category"] != "TRANSFERS" for row in means + shares)
written = {row["value"] for row in means + shares}
assert 27830 not in written and 295495 not in written and 83899 not in written
for name, rows in (("vu_nsdp.jsonl", means), ("vu_nsdp_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
