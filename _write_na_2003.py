# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://nsa.org.na/cms-media/api/media/file/NHIES-20034-1.pdf"
PAGE = "https://nsa.org.na/statistics/product/income-expenditure-survey"
reader = PdfReader(ROOT / "_probe" / "na_nhies2003.pdf")
SECTIONS = {
    "Namibia", "Urban", "Rural", "Percentiles", "Deciles",
    "Household composition", "Orphan hood",
    "Caprivi", "Erongo", "Hardap", "Karas", "Kavango", "Khomas", "Kunene",
    "Ohangwena", "Omaheke", "Omusati", "Oshana", "Oshikoto", "Otjozondjupa",
}
GROUP_CATS = (
    "Food/beverages", "Housing", "Clothing/footwear", "Health", "Education",
    "Furnishing/equipment", "Transport/communication", "Other", "Total",
)


def page_text(index):
    text = reader.pages[index].extract_text() or ""
    return text.replace("\u202f", " ").replace("\u00a0", " ").replace("\ufb01", "fi")


def clean_lines(text):
    lines = []
    pending = ""
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or re.fullmatch(r"\d+", line):
            continue
        if re.search(r"Central Bureau of Statistics|Annual consumption and income$|Distribution of annual consumption$", line):
            continue
        if not re.search(r"\d", line):
            if line in SECTIONS:
                lines.append(line)
                pending = ""
                continue
            if re.search(r"Region|Household|Population|Average|consumption|Million|capita|Annual|Table|Figure|language|source|Sex of|Food|Clothing|Transport|Furnishing|Housing|Health|Education|Percentile|decile|attainment|Orphan|N\$|cation|sump|wear|muni|beve|rages|equip|foot-", line):
                pending = ""
                continue
            pending = f"{pending} {line}".strip()
            continue
        if pending:
            line = f"{pending} {line}"
            pending = ""
        lines.append(line)
    return lines


def numeric_tail(line):
    lead = re.match(r"^(\d{1,2}(?:-\d{1,3})?) (\d.*)$", line)
    if lead:
        return lead.group(1), re.findall(r"\d+\.\d+|\d+", lead.group(2))
    match = re.match(r"^(.*?)(\d[\d .]*)$", line)
    if not match:
        return None
    label = match.group(1).strip(" .")
    nums = re.findall(r"\d+\.\d+|\d+", match.group(2))
    if not label or not nums:
        return None
    return label, nums


def take_plain(nums, index):
    token = nums[index]
    value = float(token) if "." in token else int(token)
    return value, index + 1


def take_amount(nums, index):
    if index + 1 < len(nums) and "." not in nums[index] and re.fullmatch(r"\d{3}", nums[index + 1]):
        return int(nums[index] + nums[index + 1]), index + 2
    return int(nums[index]), index + 1


def parse_level(text):
    rows = []
    section = ""
    for line in clean_lines(text):
        if line in SECTIONS:
            section = line
            continue
        found = numeric_tail(line)
        if not found:
            continue
        label, nums = found
        if len(nums) < 7:
            continue
        try:
            _, index = take_plain(nums, 0)
            _, index = take_plain(nums, index)
            size, index = take_plain(nums, index)
            if not isinstance(size, float):
                continue
            million, index = take_amount(nums, index)
            share, index = take_plain(nums, index)
            average, index = take_amount(nums, index)
            per_capita, index = take_amount(nums, index)
        except (IndexError, ValueError):
            continue
        if index != len(nums):
            continue
        geo = f"{section}, {label}" if section else label
        rows.append((geo, million, share, average, per_capita))
    return rows


def parse_group(text):
    rows = []
    section = ""
    for line in clean_lines(text):
        if line in SECTIONS:
            section = line
            continue
        found = numeric_tail(line)
        if not found:
            continue
        label, nums = found
        if len(nums) < 11 or not all("." in token for token in nums[:8]):
            continue
        try:
            percents = []
            index = 0
            for _ in range(8):
                value, index = take_plain(nums, index)
                percents.append(value)
            total, index = take_plain(nums, index)
            million, index = take_amount(nums, index)
            average, index = take_amount(nums, index)
        except (IndexError, ValueError):
            continue
        if index != len(nums) or total != 100:
            continue
        geo = f"{section}, {label}" if section else label
        rows.append((geo, percents + [total], million, average))
    return rows


def between(text, start, end=None):
    part = text.split(start, 1)[1]
    if end and end in part:
        part = part.split(end, 1)[0]
    return part


t811 = parse_level(page_text(107))
t812 = parse_level(page_text(109))
t813 = parse_level(between(page_text(110), "Table 8.1.3", "Table 8.1.4"))
t814 = parse_level(between(page_text(110), "Table 8.1.4"))
t815 = parse_level(between(page_text(111), "Table 8.1.5", "Figure 8.1.5"))
t816 = parse_level(between(page_text(112), "Table 8.1.6"))
t817 = parse_level(between(page_text(113), "Table 8.1.7", "Monthly per capita"))
t911 = parse_group(between(page_text(125), "Table 9.1.1"))
t912 = parse_group(between(page_text(126), "Table 9.1.2"))
t913 = parse_group(between(page_text(127), "Table 9.1.3", "Table 9.1.4 shows"))
t914 = parse_group(between(page_text(128), "Table 9.1.4", "Table 9.1.5 shows"))
t915 = parse_group(between(page_text(128), "Table 9.1.5"))
t916 = parse_group(between(page_text(129), "Table 9.1.6", "The percentile groups"))
t917 = parse_group(between(page_text(130), "Table 9.1.7", "9.2"))


def by(rows):
    return {row[0]: row for row in rows}


assert len(t811) == 16, [row[0] for row in t811]
assert by(t811)["Namibia"] == ("Namibia", 15639, 100, 42078, 8546)
assert by(t811)["Urban"][1:] == (9764, 62.4, 64863, 15393)
assert by(t811)["Rural"][4] == 4914
assert by(t811)["Khomas"][4] == 22367
assert by(t811)["Ohangwena"][4] == 3467
assert by(t812)["Namibia, Female"][4] == 6132
assert by(t812)["Namibia, Male"][2:] == (70.4, 50113, 10204)
assert len(t812) == 9, [row[0] for row in t812]
assert by(t813)["German"][4] == 77630
assert by(t813)["English"][4] == 58039
assert len(t813) == 13, [row[0] for row in t813]
assert by(t814)["Orphan hood, Households with orphans"][4] == 4562
assert by(t814)["Household composition, With relatives"][4] == 5341
assert len(t814) == 8, [row[0] for row in t814]
assert by(t815)["No formal education"][4] == 2910
assert by(t815)["Tertiary"][4] == 35329
assert len(t815) == 6
assert by(t816)["Commercial farming"][4] == 67789
assert by(t816)["Subsistence farming"][4] == 3470
assert by(t816)["Namibia"][1] == 15639
assert len(t816) == 9, [row[0] for row in t816]
assert by(t817)["Percentiles, 1-25"][2] == 6.8
assert by(t817)["Percentiles, 99-100"][2] == 15.3
assert by(t817)["Deciles, 1"][2] == 2.0
assert by(t817)["Deciles, 10"][2] == 43.2
assert len(t817) == 18, [row[0] for row in t817]
assert by(t911)["Namibia"][1][:2] == [24.3, 21.3]
assert by(t911)["Namibia"][1][3:5] == [1.8, 2.7]
assert by(t911)["Urban"][1][0] == 15.7
assert by(t911)["Rural"][1][0] == 38.7
assert len(t911) == 16, [row[0] for row in t911]
assert by(t912)["Namibia, Female"][1][0] == 30.6
assert len(t912) == 9
assert by(t913)["Khoisan"][1][0] == 62.3
assert by(t913)["German"][1][0] == 9.7
assert by(t913)["English"][1][0] == 8.4
assert len(t913) == 13
assert by(t914)["With relatives"][1][0] == 31.6
assert by(t914)["Orphan hood, Households with orphans"][1][0] == 35.3
assert len(t914) == 8, [row[0] for row in t914]
assert by(t915)["Tertiary"][1][7] == 26.1
assert len(t915) == 6
assert by(t916)["Drought/kind receipts"] == ("Drought/kind receipts", [63.1, 22.3, 4.3, 0.7, 0.8, 4.7, 1.7, 2.3, 100], 91, 10321)
assert by(t916)["Subsistence farming"][1][0] == 52.4
assert by(t816)["Drought/other receipts"][1] == 241
assert len(t916) == 10, [row[0] for row in t916]
assert by(t917)["Percentiles, 99-100"][3] == 323386
assert by(t917)["Deciles, 10"][1][0] == 9.4
assert len(t917) == 18, [row[0] for row in t917]

monthly = []
for line in clean_lines(between(page_text(114), "Table 8.1.8")):
    match = re.match(r"^(\d{1,2}) (\d+(?: \d{3})?\.\d+) (\d+(?: \d{3})?\.\d+) (\d+\.\d+)$", line)
    if match:
        monthly.append((
            match.group(1),
            float(match.group(2).replace(" ", "")),
            float(match.group(3).replace(" ", "")),
            float(match.group(4)),
        ))
assert [row[0] for row in monthly] == [str(number) for number in range(1, 11)]
assert monthly[0][1:] == (29.74, 135.13, 4.5)
assert monthly[9][1:] == (31242.11, 49854.20, 1.6)

means = []
shares = []


def add(bucket, table, geo, year, category, value, unit, statistic):
    bucket.append({
        "id": f"NA-NHIES03-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "cbs-nhies",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Central Bureau of Statistics",
        "text_language": "en",
    })


def add_level(rows, table, statistic):
    for geo, million, share, average, per_capita in rows:
        add(means, table, geo, "2003/2004", "Total consumption", million, "million N$", statistic)
        add(means, table, geo, "2003/2004", "Average household consumption", average, "N$", statistic)
        add(means, table, geo, "2003/2004", "Consumption per capita", per_capita, "N$", statistic)
        add(shares, table, geo, "2003/2004", "Total consumption", share, "%", statistic)


def add_group(rows, table, statistic):
    for geo, percents, million, average in rows:
        for category, value in zip(GROUP_CATS, percents):
            add(shares, table, geo, "2003/2004", category, value, "%", statistic)
        add(means, table, geo, "2003/2004", "Total consumption", million, "million N$", statistic)
        add(means, table, geo, "2003/2004", "Average household consumption", average, "N$", statistic)


add_level(t811, "T811", "Table 8.1.1 Annual consumption by region and urban/rural areas")
add_level(t812, "T812", "Table 8.1.2 Annual consumption by urban/rural areas and sex of head of household")
add_level(t813, "T813", "Table 8.1.3 Annual consumption by main language spoken in household")
add_level(t814, "T814", "Table 8.1.4 Annual consumption by household composition and orphan hood")
add_level(t815, "T815", "Table 8.1.5 Annual consumption by highest level of educational attainment of head of household")
add_level(t816, "T816", "Table 8.1.6 Annual consumption by main source of income")
add_level(t817, "T817", "Table 8.1.7 Annual consumption by percentile group after adjusted per capita income")
stat818 = "Table 8.1.8 Monthly per capita consumption, 1993/1994-2003/2004 (in N$)"
for decile, old, new, ratio in monthly:
    add(means, "T818", f"Deciles, {decile}", "1993/1994", "Consumption per capita", old, "N$", stat818)
    add(means, "T818", f"Deciles, {decile}", "2003/2004", "Consumption per capita", new, "N$", stat818)
    add(means, "T818", f"Deciles, {decile}", "2003/2004 / 1993/1994", "Ratio", ratio, "ratio", stat818)
add_group(t911, "T911", "Table 9.1.1 Annual consumption by consumption group, region and urban/rural areas")
add_group(t912, "T912", "Table 9.1.2 Annual consumption by consumption group, urban/rural areas and sex of head of household")
add_group(t913, "T913", "Table 9.1.3 Annual consumption by consumption group and main language spoken in household")
add_group(t914, "T914", "Table 9.1.4 Annual consumption by consumption group, household composition and orphan hood")
add_group(t915, "T915", "Table 9.1.5 Annual consumption by consumption group and highest level of educational attainment of head of household")
add_group(t916, "T916", "Table 9.1.6 Annual consumption by consumption group and main source of income")
add_group(t917, "T917", "Table 9.1.7 Annual consumption by consumption group, percentile group after adjusted per capita income")
assert 18607 not in [row["value"] for row in means + shares]
assert 371678 not in [row["value"] for row in means + shares]
for name, rows in (("na_nhies2003.jsonl", means), ("na_nhies2003_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
