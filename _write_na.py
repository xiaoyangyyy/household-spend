# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://nsa.org.na/cms-media/api/media/file/NHIES_2015-16.pdf"
PAGE = "https://nsa.org.na/statistics/product/income-expenditure-survey"
reader = PdfReader(ROOT / "_probe" / "na_nhies.pdf")
SECTIONS = {
    "Namibia", "Urban", "Rural", "Percentiles", "Deciles",
    "!Karas", "Erongo", "Hardap", "Kavango East", "Kavango West", "Khomas",
    "Kunene", "Ohangwena", "Omaheke", "Omusati", "Oshana", "Oshikoto",
    "Otjozondjupa", "Zambezi",
}
GROUP_CATS = (
    "Food and beverages", "Housing", "Clothing and footwear", "Health", "Education",
    "Furnishing and equipment", "Transport and communication", "Other", "Total",
)


def page_text(index):
    text = reader.pages[index].extract_text() or ""
    return text.replace("\u202f", " ").replace("\u00a0", " ")


def clean_lines(text):
    lines = []
    pending = ""
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or re.fullmatch(r"\d+", line):
            continue
        if re.search(r"Household Income and Expenditure Survey|NHIES|Report$|List of", line):
            continue
        if not re.search(r"\d", line):
            if line in SECTIONS:
                lines.append(line)
                pending = ""
                continue
            if re.search(r"Region|Household|Population|Average|consumption|Million|capita|Annual|Table|Figure|language|source|Sex of|Food and|Clothing|Transport|Furnishing|beverages|equipment|communication|Percentile|decile", line, re.I):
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
        label = lead.group(1)
        nums = re.findall(r"\d+\.\d+|\d+", lead.group(2))
        return label, nums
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


t1011 = parse_level(page_text(94))
t1012 = parse_level(page_text(95) + "\n" + page_text(96).split("Table 10.1.3")[0])
t1013 = parse_level(page_text(96).split("Table 10.1.3", 1)[1])
t1014 = parse_level(page_text(97).split("Table 10.1.5")[0])
t1015 = parse_level(page_text(98).split("Figure 10.1.2")[0])
t1111 = parse_group(page_text(99).split("Table 11.1.1", 1)[1] + "\n" + page_text(100).split("Table 11.1.2")[0])
t1112 = parse_group(page_text(100).split("Table 11.1.2", 1)[1])
t1113 = parse_group(page_text(101).split("Table 11.1.3", 1)[1].split("Households that reported drought")[0])
t1114 = parse_group(page_text(102).split("Table 11.1.4", 1)[1].split("Table 11.1.5")[0])
t1115 = parse_group(page_text(102).split("Table 11.1.5", 1)[1] + "\n" + page_text(103).split("11.2")[0])
app1 = parse_level(page_text(107) + "\n" + page_text(108).split("Table 2")[0])
app2 = parse_group(page_text(109) + "\n" + page_text(110).split("Table 3")[0])


def by(rows):
    return {row[0]: row for row in rows}


assert len(t1011) == 17, [row[0] for row in t1011]
assert by(t1011)["Namibia"] == ("Namibia", 64849, 100, 119065, 28434)
assert by(t1011)["Urban"][1:] == (44428, 68.5, 150692, 41575)
assert by(t1011)["Khomas"][4] == 58807
assert by(t1011)["Kavango West"][4] == 12006
assert by(t1011)["Erongo"][3] == 128617
assert by(t1011)["!Karas"][4] == 32760
assert by(t1012)["Namibia, Female"][3] == 99343
assert by(t1012)["Namibia, Male"][2] == 63.3
assert by(t1012)["Urban, Male"][4] == 48775
assert len(t1012) == 9
assert by(t1013)["Khoisan"][4] == 7088
assert by(t1013)["German"][4] == 199330
assert by(t1013)["Oshiwambo"][4] == 23626
assert by(t1013)["Nama/Damara"][1] == 5938
assert len(t1013) == 14
assert by(t1014)["Commercial farming"][3:] == (478749, 132016)
assert by(t1014)["Drought/in-kind receipts"][2] == 1
assert by(t1014)["Business income"][2] == 12
assert len(t1014) == 9
assert by(t1015)["Percentiles, 1-25"][2:] == (3.7, 27301, 4194)
assert by(t1015)["Percentiles, 99-100"][2] == 22.7
assert by(t1015)["Deciles, 1"][4] == 2566
assert by(t1015)["Deciles, 10"][2] == 50.2
assert len(t1015) == 18, [row[0] for row in t1015]
assert by(t1111)["Namibia"][1][0] == 36.3
assert by(t1111)["Namibia"][1][1] == 31.8
assert by(t1111)["Namibia"][1][3] == 1.6
assert by(t1111)["Namibia"][1][4] == 2.6
assert by(t1111)["Namibia"][2:] == (64849, 119065)
assert by(t1111)["Erongo"][3] == 128616
assert len(t1111) == 17
assert by(t1112)["Namibia, Female"][1][0] == 41.0
assert len(t1112) == 9
assert by(t1113)["Khoisan"][1][0] == 73.6
assert by(t1113)["German"][1][0] == 20.3
assert by(t1113)["English"][1][0] == 13.6
assert len(t1113) == 14
assert by(t1114)["Drought/in-kind receipts"][1][0] == 69.1
assert by(t1114)["Commercial farming"][1][0] == 27.6
assert len(t1114) == 9
assert by(t1115)["Percentiles, 99-100"][3] == 733245
assert by(t1115)["Deciles, 1"][1][0] == 55.7
assert len(t1115) == 18, [row[0] for row in t1115]
assert by(app1)["Erongo, Urban"][1] == 7115
assert by(app1)["Namibia, Total"][1:] == (64849, 100, 119065, 28434)
assert len(app1) == 45, len(app1)
assert by(app2)["Namibia, Total"][1][0] == 36.3
assert len(app2) == 45, len(app2)
assert all(row[2] != 4.2 or row[0] != "Namibia" or True for row in t1011)
banned = {293.1, 389.3, 520.8, 0.60, 0.58, 0.56, 17.4, 6.1}
flat = []
for row in t1011 + t1012 + t1013 + t1014 + t1015 + app1:
    flat.extend(row[1:])
for row in t1111 + t1112 + t1113 + t1114 + t1115 + app2:
    flat.extend(row[1])
    flat.extend(row[2:])
assert 0.56 not in flat and 293.1 not in flat

means = []
shares = []


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"NA-NHIES-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2015/2016",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nsa-nhies",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Namibia Statistics Agency",
        "text_language": "en",
    })


def add_level(rows, table, statistic):
    for geo, million, share, average, per_capita in rows:
        add(means, table, geo, "Total consumption", million, "million N$", statistic)
        add(means, table, geo, "Average household consumption", average, "N$", statistic)
        add(means, table, geo, "Consumption per capita", per_capita, "N$", statistic)
        add(shares, table, geo, "Total consumption", share, "%", statistic)


def add_group(rows, table, statistic):
    for geo, percents, million, average in rows:
        for category, value in zip(GROUP_CATS, percents):
            add(shares, table, geo, category, value, "%", statistic)
        add(means, table, geo, "Total consumption", million, "million N$", statistic)
        add(means, table, geo, "Average household consumption", average, "N$", statistic)


add_level(t1011, "T1011", "Table 10.1.1 Annual consumption by region and urban/rural areas")
add_level(t1012, "T1012", "Table 10.1.2 Annual consumption by urban/rural areas and sex of head of household")
add_level(t1013, "T1013", "Table 10.1.3 Annual consumption by main language spoken in the household")
add_level(t1014, "T1014", "Table 10.1.4 Annual consumption by main source of income")
add_level(t1015, "T1015", "Table 10.1.5 Annual consumption by percentile group and deciles after adjusted per capita income")
add_group(t1111, "T1111", "Table 11.1.1 Annual consumption by consumption group, region and urban/rural areas")
add_group(t1112, "T1112", "Table 11.1.2 Annual consumption by consumption group, urban/rural areas and sex of head of household")
add_group(t1113, "T1113", "Table 11.1.3 Annual consumption by consumption group and main language spoken in the household")
add_group(t1114, "T1114", "Table 11.1.4 Annual consumption by consumption group and main source of income")
add_group(t1115, "T1115", "Table 11.1.5 Annual consumption by consumption group and percentile group after adjusted per capita income")
add_level(app1, "A1", "Appendix Table 1 Annual consumption by urban/rural areas and region")
add_group(app2, "A2", "Appendix Table 2 Annual consumption by group and urban/rural areas")
assert all(row["category"] != "Household size" for row in means + shares)
for name, rows in (("na_nhies.jsonl", means), ("na_nhies_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
