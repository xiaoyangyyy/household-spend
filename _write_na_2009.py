# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://nsa.org.na/cms-media/api/media/file/p19dmrae8os57rbnfuvbrgoae1.pdf"
PAGE = "https://nsa.org.na/statistics/product/income-expenditure-survey"
reader = PdfReader(ROOT / "_probe" / "na_nhies2009.pdf")
SECTIONS = {"Urban", "Rural", "Namibia", "Percentile", "Decile", "Deciles", "Orphan hood"}
GROUP_CATS = (
    "Food/beverages", "Housing", "Clothing/footwear", "Health", "Education",
    "Furnishing/equipment", "Transport/communication", "Other", "Total",
)
TOKEN = re.compile(r"\d*\.\d+|\d+|-")


def page_text(index):
    text = reader.pages[index].extract_text() or ""
    return text.replace("\u202f", " ").replace("\u00a0", " ").replace("\ufb01", "fi")


def pop_amount(work, join_hundred=True):
    last = work.pop()
    if last == "-":
        return None
    if work and re.fullmatch(r"\d{3}", last) and re.fullmatch(r"\d{1,3}", work[-1]) and "." not in work[-1]:
        if work[-1] == "100" and not join_hundred:
            return int(last)
        return int(work.pop() + last)
    return float(last) if "." in last else int(last)


def pop_plain(work):
    last = work.pop()
    if last == "-":
        return None
    return float(last) if "." in last else int(last)


def label_before(line, used):
    spans = list(TOKEN.finditer(line))
    if used == 0 or used > len(spans):
        return re.sub(r"\s+", " ", line).strip(" .")
    cut = spans[-used].start()
    label = re.sub(r"\s+", " ", line[:cut]).strip(" .-")
    label = re.sub(r"-\s+", "-", label)
    label = re.sub(r"/\s+", "/", label)
    for prefix in ("Household composition ", "Main language spoken ", "Main source of income "):
        if label.startswith(prefix):
            label = label[len(prefix):]
    return label.strip()


def parse_level_line(line):
    tokens = TOKEN.findall(line)
    if len(tokens) < 7:
        return None
    work = tokens[:]
    start = len(work)
    try:
        per_capita = pop_amount(work)
        average = pop_amount(work)
        share = pop_plain(work)
        million = pop_amount(work)
        size = pop_plain(work)
        pop_plain(work)
        pop_plain(work)
    except IndexError:
        return None
    if not isinstance(size, float) or None in (per_capita, average, million):
        return None
    used = start - len(work)
    label = label_before(line, used)
    if not label or len(label) > 80 or re.search(r"percent|Table|shows|estimated|compared|NHIES|Page", label, re.I):
        return None
    return label, million, share, average, per_capita


def parse_group_line(line):
    tokens = TOKEN.findall(line)
    if len(tokens) < 11:
        return None
    work = tokens[:]
    start = len(work)
    try:
        average = pop_amount(work)
        million = pop_amount(work, join_hundred=False)
        total = pop_plain(work)
        percents = [pop_plain(work) for _ in range(8)]
    except IndexError:
        return None
    percents.reverse()
    if total != 100 or None in percents or None in (average, million):
        return None
    if not all(isinstance(value, float) for value in percents):
        return None
    used = start - len(work)
    label = label_before(line, used)
    if not label or len(label) > 90 or re.search(r"percent|Table|shows|estimated|compared|NHIES|Page|poverty", label, re.I):
        return None
    return label, percents + [100], million, average


def parse_rows(text, kind):
    rows = []
    section = ""
    pending = ""
    parser = parse_level_line if kind == "level" else parse_group_line
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or re.fullmatch(r"\d+", line):
            continue
        if re.search(r"NHIES|Page \d|Annual Consumption and Income$|Distribution of Annual Consumption$", line):
            continue
        if line in SECTIONS:
            section = line
            pending = ""
            continue
        if not TOKEN.search(line):
            if line.endswith("-") or len(line) > 40 or re.search(r"N\$|%|Million|Average|Popula|consump|capita|percent|Table|NHIES", line, re.I):
                pending = ""
                continue
            pending = f"{pending} {line}".strip()
            continue
        candidate = f"{pending} {line}".strip() if pending else line
        parsed = parser(candidate)
        if parsed is None and pending:
            parsed = parser(line)
        if parsed is None:
            if len(line) < 45 and not re.search(r"percent|compared|household|consumption", line, re.I):
                pending = f"{pending} {line}".strip()
            else:
                pending = ""
            continue
        pending = ""
        label = parsed[0]
        geo = f"{section}, {label}" if section else label
        rows.append((geo, *parsed[1:]))
    return rows


def before_caption(text, marker):
    kept = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped == marker or (stripped.startswith(marker) and len(stripped) <= len(marker) + 8):
            break
        kept.append(raw)
    return "\n".join(kept)


def by(rows):
    return {row[0]: row for row in rows}


t911 = parse_rows(page_text(137), "level")
t912 = parse_rows(page_text(139), "level")
t913 = parse_rows(page_text(140), "level")
t914 = parse_rows(page_text(141), "level")
t915 = parse_rows(page_text(142), "level")
t916 = parse_rows(page_text(144), "level")
t917 = parse_rows(page_text(145).split("72 times")[0], "level")
t1011 = parse_rows(before_caption(page_text(158), "Table 10.1.1"), "group")
t1012 = parse_rows(before_caption(page_text(159), "Table 10.1.2"), "group")
t1013 = parse_rows(before_caption(page_text(160), "Table 10.1.3"), "group")
t1014 = parse_rows(before_caption(page_text(161), "Table 10.1.4"), "group")
t1015 = parse_rows(before_caption(page_text(162), "Table 10.1.5"), "group")
t1016 = parse_rows(before_caption(page_text(163), "Table 10.1.6"), "group")
t1017 = parse_rows(before_caption(page_text(164), "Table 10.1.7"), "group")

assert by(t911)["Namibia"] == ("Namibia", 28544, 100, 65348, 13813), by(t911).get("Namibia")
assert by(t911)["Khomas"][4] == 31173
assert by(t911)["Kavango"][4] == 5521
assert by(t911)["Rural"][4] == 7841
assert len(t911) == 16, [row[0] for row in t911]
assert by(t912)["Namibia, Male"][2:] == (69.5, 79586, 17237)
assert by(t912)["Namibia, Female"][3] == 46474
assert len(t912) == 9, [row[0] for row in t912]
assert by(t913)["German"][4] == 144911
assert by(t913)["Rukavango"][4] == 5620
assert by(t913)["Others"][1:3] == (36, 0.1)
assert by(t913)["Caprivi languages"][1] == 840
assert len(t913) == 14, [row[0] for row in t913]
assert by(t914)["with relatives"][2] == 51.4
assert by(t914)["with head or head and spouse"][1] == 4878
assert by(t914)["Orphan hood, Households with orphans"][3] == 52005
assert len(t914) == 8, [row[0] for row in t914]
assert by(t915)["No formal education"][3:] == (27459, 4864)
assert by(t915)["Tertiary"][3] == 201158
assert len(t915) == 6, [row[0] for row in t915]
assert by(t916)["Commercial farming"][4] == 98133
assert by(t916)["War veterans/ex-combatants grant"][1:3] == (10, None)
assert by(t916)["State special maintenance grants (Disabled 16 yrs or less)"][1:3] == (2, None)
assert by(t916)["Other"][3:] == (47813, 12109)
assert len(t916) == 19, [row[0] for row in t916]
assert by(t917)["Percentile, 1-25"][2:] == (7.5, 19668, 2917)
assert by(t917)["Percentile, 99-100"][2] == 16.0
assert by(t917)["Decile, 10"][4] == 96626
assert len(t917) == 18, [row[0] for row in t917]
assert by(t1011)["Namibia"][1][0] == 23.7
assert by(t1011)["Namibia"][1][1] == 23.0
assert by(t1011)["Namibia"][1][7] == 17.9
assert by(t1011)["Urban"][1][0] == 15.3
assert by(t1011)["Rural"][1][0] == 39.1
assert len(t1011) == 16, [row[0] for row in t1011]
assert by(t1012)["Namibia, Female"][1][0] == 31.1
assert by(t1012)["Rural, Female"][1][3] == 0.9
assert len(t1012) == 9, [row[0] for row in t1012]
assert by(t1013)["German"][1][0] == 9.9
assert by(t1013)["English"][1][1] == 28.7
assert by(t1013)["Total"][1][5] == 7.6
assert by(t1013)["Nama/Damara"][1][0] == 26.4
assert len(t1013) == 12, [row[0] for row in t1013]
assert by(t1014)["With relatives"][1][0] == 28.2
assert by(t1014)["Household with orphans"][1][0] == 33.9
assert len(t1014) == 8, [row[0] for row in t1014]
assert by(t1015)["No formal Education"][2:] == (379, 44599)
assert by(t1015)["Total"][1][0] == 23.73
assert by(t1015)["Primary"][1][0] == 37.74
assert len(t1015) == 5, [row[0] for row in t1015]
assert by(t1016)["No income"][1][4] == 0.0
assert by(t1016)["Other, specify"][2] == 171
assert by(t1016)["State old pension"][1][0] == 47.92
assert len(t1016) == 20, [row[0] for row in t1016]
assert by(t1017)["Percentile, 1-25"][1][0] == 53.3
assert by(t1017)["Deciles, 10"][1][0] == 9.8
assert len(t1017) == 18, [row[0] for row in t1017]

means = []
shares = []


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"NA-NHIES09-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2009/2010",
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
        if share is not None:
            add(shares, table, geo, "Total consumption", share, "%", statistic)


def add_group(rows, table, statistic):
    for geo, percents, million, average in rows:
        for category, value in zip(GROUP_CATS, percents):
            add(shares, table, geo, category, value, "%", statistic)
        add(means, table, geo, "Total consumption", million, "million N$", statistic)
        add(means, table, geo, "Average household consumption", average, "N$", statistic)


add_level(t911, "T911", "Table 9.1.1 Annual consumption by region and urban/rural areas")
add_level(t912, "T912", "Table 9.1.2 Annual consumption by urban/rural areas and sex of head of household")
add_level(t913, "T913", "Table 9.1.3 Annual consumption by main language spoken in household")
add_level(t914, "T914", "Table 9.1.4 Annual consumption by household composition and orphan hood")
add_level(t915, "T915", "Table 9.1.5 Annual consumption by highest level of educational attainment of head of household")
add_level(t916, "T916", "Table 9.1.6 Annual consumption by main source of income")
add_level(t917, "T917", "Table 9.1.7 Annual consumption by percentile group/decile after adjusted per capita income")
add_group(t1011, "T1011", "Table 10.1.1 Annual household by consumption group, region and urban/rural areas")
add_group(t1012, "T1012", "Table 10.1.2 Annual consumption by consumption group, urban/rural areas and sex of head of household")
add_group(t1013, "T1013", "Table 10.1.3 Annual consumption by consumption group and main langauge spoken in household")
add_group(t1014, "T1014", "Table 10.1.4 Annual consumption by consumption group, household composition and orphan hood")
add_group(t1015, "T1015", "Table 10.1.5 Annual consumption by consumption group and highest level of educational attainment of head of household")
add_group(t1016, "T1016", "Table 10.1.6 Annual consumption by consumption group and main source of income")
add_group(t1017, "T1017", "Table 10.1.7 Annual consumption by consumption group and percentile group/decile after adjusted per capita income")
values = [row["value"] for row in means + shares]
assert 204.05 not in values and 277.54 not in values and 377.96 not in values
assert 70 not in values
for name, rows in (("na_nhies2009.jsonl", means), ("na_nhies2009_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
