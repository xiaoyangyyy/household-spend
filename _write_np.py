# -*- coding: utf-8 -*-
import json
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = ROOT / "_probe" / "np_nlss.pdf"
PAGE = "https://nsonepal.gov.np/content/12061/12061-nepal-living-standards-survey/"
URL = "https://giwmscdnone.gov.np/media/app/public/36/posts/1719375782_27.pdf"
AUTHORITY = "National Statistics Office"
NOTE = (
    "Unlike in the previous two surveys, the consumption in 2010/11 and 2022/23 "
    "has been calculated based on the last seven days consumption of the household."
)
SHARE4 = (
    "Share of food",
    "Share of rent",
    "Share of education",
    "Share of other non-foods",
)
QUINTILE = ("Poorest", "Second", "Third", "Fourth", "Richest", "Total")
FOOD_COLS = (
    "Poorest",
    "Second",
    "Third",
    "Fourth",
    "Richest",
    "Poor",
    "Non poor",
    "Total",
)

# section, label, household rupees, four shares. Section is printed above the rows.
T112 = [
    ("", "Nepal", "523413", ("51.7", "11.8", "5.2", "31.4")),
    ("", "Koshi", "480979", ("52.4", "9.9", "5.5", "32.2")),
    ("", "Madhesh", "418098", ("57.2", "9.1", "4.1", "29.5")),
    ("", "Bagmati", "754525", ("46.1", "14.7", "6.7", "32.5")),
    ("", "Gandaki", "551478", ("54.6", "12", "4.8", "28.5")),
    ("", "Lumbini", "472972", ("49.3", "12.5", "5.1", "33.1")),
    ("", "Karnali", "386813", ("56.5", "10.9", "3.9", "28.7")),
    ("", "Sudurpaschim", "381277", ("51.7", "12.2", "4.5", "31.7")),
    ("", "Koshi Urban", "522772", ("48.9", "10.9", "6.3", "33.9")),
    ("", "Koshi Rural", "399570", ("59.1", "8.1", "3.8", "29")),
    ("", "Madhesh Urban", "440668", ("56.5", "9.2", "4.4", "29.9")),
    ("", "Madhesh Rural", "350564", ("59.4", "8.8", "3.2", "28.6")),
    ("", "Kathmandu Valley urban (KVU)", "962958", ("38.9", "17.8", "8.5", "34.9")),
    ("", "Bagmati Urban (Except KVU)", "608935", ("49.3", "12.6", "6.1", "32")),
    ("", "Bagmati Rural", "393056", ("61.7", "9.2", "2.7", "26.4")),
    ("", "Gandaki Urban", "611312", ("51.3", "13", "5.7", "29.9")),
    ("", "Gandaki Rural", "423479", ("61.7", "9.8", "3", "25.5")),
    ("", "Lumbini Urban", "525416", ("45.9", "13.4", "5.9", "34.8")),
    ("", "Lumbini Rural", "393214", ("54.4", "11.1", "4", "30.6")),
    ("", "Karnali Urban", "419021", ("53.9", "11.5", "4.7", "29.9")),
    ("", "Karnali Rural", "345302", ("59.9", "10.1", "2.9", "27.2")),
    ("", "Sudurpaschim Urban", "418094", ("48.6", "13.4", "5.2", "32.8")),
    ("", "Sudurpaschim Rural", "310961", ("57.6", "9.9", "3", "29.5")),
    ("Poverty Status", "Poor", "252042", ("60.3", "10.4", "3.1", "26.2")),
    ("Poverty Status", "Non poor", "577773", ("49.9", "12", "5.6", "32.4")),
    ("Consumption Quintile (domain)", "Poorest", "276670", ("59.4", "10.9", "3.2", "26.3")),
    ("Consumption Quintile (domain)", "Second", "372131", ("55.9", "11.2", "3.9", "28.8")),
    ("Consumption Quintile (domain)", "Third", "453969", ("52.9", "11.5", "5.1", "30.4")),
    ("Consumption Quintile (domain)", "Fourth", "558680", ("49.7", "11.9", "5.9", "32.3")),
    ("Consumption Quintile (domain)", "Richest", "835038", ("43.6", "12.7", "6.9", "36.6")),
]

# per capita rupees: poorest, second, third, fourth, richest, total
T113 = [
    ("Nepal", ("57855", "85572", "111525", "145633", "254806", "130853")),
    ("Koshi", ("55104", "83322", "107160", "137901", "243332", "125189")),
    ("Madhesh", ("41417", "57978", "75084", "94729", "166340", "86884")),
    ("Bagmati", ("89713", "134043", "175971", "232038", "413374", "208626")),
    ("Gandaki", ("71096", "106431", "139091", "178877", "305463", "159931")),
    ("Lumbini", ("48655", "74209", "99695", "134448", "231562", "117597")),
    ("Karnali", ("46187", "65418", "82028", "106894", "189417", "97889")),
    ("Sudurpaschim", ("44373", "63666", "79390", "100408", "171087", "91666")),
    ("Koshi Urban", ("60963", "91944", "118077", "151224", "264011", "137054")),
    ("Koshi Rural", ("44001", "66739", "86322", "112544", "203921", "102562")),
    ("Madhesh Urban", ("42936", "59611", "78324", "98950", "181595", "92012")),
    ("Madhesh Rural", ("36921", "53259", "65238", "82677", "121505", "71828")),
    ("Kathmandu Valley urban (KVU)", ("117115", "172229", "223449", "291311", "515230", "263318")),
    ("Bagmati Urban (Except KVU)", ("67402", "104713", "140458", "190591", "343484", "169017")),
    ("Bagmati Rural", ("45606", "69459", "91796", "124853", "227076", "111578")),
    ("Gandaki Urban", ("75978", "114723", "151056", "196574", "344867", "176542")),
    ("Gandaki Rural", ("60562", "88424", "113102", "141209", "218357", "123925")),
    ("Lumbini Urban", ("50688", "80186", "110026", "152949", "270827", "132805")),
    ("Lumbini Rural", ("45688", "65522", "84390", "107781", "174071", "95398")),
    ("Karnali Urban", ("50570", "70543", "87817", "116092", "227197", "110309")),
    ("Karnali Rural", ("41012", "59347", "75232", "96010", "144898", "83233")),
    ("Sudurpaschim Urban", ("47506", "68367", "85967", "110993", "196992", "101909")),
    ("Sudurpaschim Rural", ("38649", "54964", "67471", "81003", "123012", "72861")),
]

# per capita food share: poorest through richest, poor, non poor, total
T114 = [
    ("Nepal", ("59.7", "55.9", "52.5", "49", "43.1", "60.6", "49.9", "52.1")),
    ("Koshi", ("61.7", "56.9", "52.5", "48.6", "42.7", "62.7", "50.4", "52.5")),
    ("Madhesh", ("63.7", "59.3", "59.6", "55.8", "50.2", "64.5", "55.8", "57.8")),
    ("Bagmati", ("55.2", "50.3", "44.2", "42.2", "35.7", "57.8", "43.8", "45.5")),
    ("Gandaki", ("62.1", "59.9", "55.2", "51.1", "42.5", "62.1", "53.1", "54.2")),
    ("Lumbini", ("57.5", "55.4", "49.7", "45.1", "40.8", "57.4", "47.2", "49.7")),
    ("Karnali", ("60.2", "58.9", "58.2", "58.5", "50.5", "62", "55.6", "57.3")),
    ("Sudurpaschim", ("58", "54", "53.4", "49.2", "44.5", "58.1", "48.6", "51.8")),
    ("Koshi Urban", ("60.1", "53.6", "49", "45.3", "38.3", "60.4", "47.2", "49.3")),
    ("Koshi Rural", ("64.6", "63.2", "59.3", "55", "51.1", "66.3", "56.8", "58.6")),
    ("Madhesh Urban", ("62.7", "58.6", "59.6", "54.8", "48.8", "63.4", "55.2", "57")),
    ("Madhesh Rural", ("66.8", "61.3", "59.4", "58.7", "54.2", "67.3", "57.7", "60.1")),
    ("Kathmandu Valley urban (KVU)", ("50.4", "42", "36.3", "34.9", "28.3", "48.5", "37.6", "38.4")),
    ("Bagmati Urban (Except KVU)", ("57.9", "56.7", "47.9", "44", "37", "57.6", "47.3", "48.7")),
    ("Bagmati Rural", ("65", "64.5", "61.6", "60.8", "55.8", "65.9", "60", "61.6")),
    ("Gandaki Urban", ("60.7", "57.6", "51.4", "46.3", "36.4", "60.8", "49", "50.5")),
    ("Gandaki Rural", ("65", "64.9", "63.6", "61.1", "56", "65.5", "61.8", "62.1")),
    ("Lumbini Urban", ("57.1", "53.6", "46.3", "40.9", "35.4", "56", "43.7", "46.7")),
    ("Lumbini Rural", ("58", "58", "54.7", "51.1", "48.7", "59.5", "52.4", "54.1")),
    ("Karnali Urban", ("61", "56.8", "56.5", "55", "43.6", "61.4", "52.5", "54.6")),
    ("Karnali Rural", ("59.4", "61.5", "60.2", "62.8", "58.7", "62.5", "59.6", "60.5")),
    ("Sudurpaschim Urban", ("57.7", "50.3", "51", "45.4", "38.8", "56.4", "45.2", "48.7")),
    ("Sudurpaschim Rural", ("58.5", "60.8", "57.7", "56.4", "55", "60.4", "55.8", "57.7")),
]

# NRs. billions: poorest, second, third, fourth, richest, total
T115 = [
    ("Nepal", ("334.5", "491.2", "643.5", "834.4", "1457.1", "3760.8")),
    ("Koshi", ("52", "77.6", "100", "129.1", "226.6", "585.3")),
    ("Madhesh", ("54.1", "75.1", "99", "121.2", "214.2", "563.5")),
    ("Bagmati", ("106.1", "156.7", "206.9", "272.9", "481.9", "1224.5")),
    ("Gandaki", ("34.2", "50.9", "67", "85.9", "145.4", "383.3")),
    ("Lumbini", ("53.1", "81.3", "108.5", "145.8", "251.9", "640.6")),
    ("Karnali", ("13.7", "19.2", "24.1", "31.4", "55.7", "144.2")),
    ("Sudurpaschim", ("21.4", "30.4", "38", "48.1", "81.5", "219.3")),
    ("Koshi Urban", ("37.6", "56.3", "72.3", "92.8", "161.3", "420.4")),
    ("Koshi Rural", ("14.3", "21.3", "27.7", "36.3", "65.4", "164.9")),
    ("Madhesh Urban", ("41.9", "57.3", "77.7", "93.8", "174.4", "445.2")),
    ("Madhesh Rural", ("12.2", "17.7", "21.3", "27.4", "39.7", "118.4")),
    ("Kathmandu Valley urban (KVU)", ("72.8", "106", "139.1", "180.1", "315.9", "813.9")),
    ("Bagmati Urban (Except KVU)", ("23.8", "36.4", "49.2", "67", "119.5", "295.9")),
    ("Bagmati Rural", ("9.5", "14.3", "18.7", "25.7", "46.5", "114.6")),
    ("Gandaki Urban", ("25", "37.6", "49.8", "64.2", "113", "289.5")),
    ("Gandaki Rural", ("9.2", "13.3", "17.2", "21.7", "32.4", "93.8")),
    ("Lumbini Urban", ("32.8", "52", "71.5", "97.9", "175", "429.3")),
    ("Lumbini Rural", ("20.3", "29.3", "37", "47.9", "76.8", "211.3")),
    ("Karnali Urban", ("8.1", "11.2", "14", "18.5", "36.1", "88")),
    ("Karnali Rural", ("5.6", "8", "10.2", "12.9", "19.6", "56.2")),
    ("Sudurpaschim Urban", ("14.8", "21.2", "26.5", "34.4", "61", "157.8")),
    ("Sudurpaschim Rural", ("6.6", "9.2", "11.5", "13.7", "20.5", "61.5")),
]

T116_DECILE = (
    ("Poorest", "48633"),
    ("Second", "67119"),
    ("Third", "79793"),
    ("Fourth", "91386"),
    ("Fifth", "104651"),
    ("Sixth", "118399"),
    ("Seventh", "134496"),
    ("Eighth", "156698"),
    ("Ninth", "193846"),
    ("Richest", "316462"),
)
T116_QUINTILE = (
    ("Poorest", "57855"),
    ("Second", "85572"),
    ("Third", "111525"),
    ("Fourth", "145633"),
    ("Richest", "254806"),
)

# 1995/96 non-food share is printed as a dash and is not included.
BOX_AMOUNT = {
    "All Nepal": ("6802", "15848", "34829", "130853"),
    "Poorest 20% of population": ("2571", "4913", "13168", "57855"),
    "Richest 20% of population": ("15243", "42236", "78504", "254806"),
}
BOX_SHARE = {
    "Poorest 20% of population": ("27.0", "28.4", "40.6"),
    "Richest 20% of population": ("59.9", "54.2", "56.3"),
}
BOX_YEARS = ("1995/96", "2003/04", "2010/11", "2022/23")
BOX_SHARE_YEARS = ("2003/04", "2010/11", "2022/23")


def number(text):
    value = Decimal(text)
    if value == value.to_integral():
        return int(value)
    return float(value)


def indian(text):
    value = Decimal(text)
    if value != value.to_integral():
        return text
    whole = str(int(value))
    if len(whole) <= 3:
        return whole
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    if head:
        groups.append(head)
    return ",".join(reversed(groups)) + "," + tail


def geo_name(section, label):
    if section:
        return section + ", " + label
    return label


def base(table, statistic, unit, year="2022/23"):
    return {
        "year": year,
        "unit": unit,
        "statistic": statistic,
        "source": "nso-nlss",
        "table": table,
        "source_url": URL,
        "page": PAGE,
        "authority": AUTHORITY,
        "text_language": "en",
    }


def add(rows, seen, row):
    if row["id"] in seen:
        raise SystemExit(row["id"])
    seen.add(row["id"])
    rows.append(row)


def main():
    reader = PdfReader(str(PDF))
    if len(reader.pages) != 348:
        raise SystemExit(len(reader.pages))
    cover = reader.pages[0].extract_text() or ""
    if "NEPAL LIVING STANDARDS SURVEY IV" not in cover or "2022/23" not in cover:
        raise SystemExit(cover[:200])
    chapter = "\n".join((reader.pages[i].extract_text() or "") for i in range(207, 214))
    if "Table 11.2" not in chapter or "5,23,413" not in chapter:
        raise SystemExit("chapter")
    if "1,30,853" not in chapter or "3760.8" not in chapter:
        raise SystemExit("chapter totals")

    amounts = []
    shares = []
    seen_a = set()
    seen_s = set()
    stat112 = "Table 11.2: Nominal household consumption and its distribution by expenditure category"
    for index, (section, label, rupees, parts) in enumerate(T112, start=1):
        printed = indian(rupees)
        if printed not in chapter:
            raise SystemExit(("t112", label, printed))
        for part in parts:
            if part not in chapter:
                raise SystemExit(("t112 share", label, part))
        row = base("11.2", stat112, "NRs.")
        row.update({
            "id": f"NP-NLSS-T112-{index}",
            "geo": geo_name(section, label),
            "category": "Average household consumption",
            "value": number(rupees),
        })
        add(amounts, seen_a, row)
        for part_index, (category, part) in enumerate(zip(SHARE4, parts), start=1):
            share = base("11.2", stat112, "percent")
            share.update({
                "id": f"NP-NLSS-T112S-{index}-{part_index}",
                "geo": geo_name(section, label),
                "category": category,
                "value": number(part),
            })
            add(shares, seen_s, share)

    stat113 = "Table 11.3: Nominal per capita consumption (NRs.)"
    n = 0
    for label, values in T113:
        if len(values) != 6:
            raise SystemExit(label)
        for category, value in zip(QUINTILE, values):
            printed = indian(value)
            if printed not in chapter:
                raise SystemExit(("t113", label, printed))
            n += 1
            row = base("11.3", stat113, "NRs.")
            row.update({
                "id": f"NP-NLSS-T113-{n}",
                "geo": label,
                "category": category,
                "value": number(value),
            })
            add(amounts, seen_a, row)

    stat114 = "Table 11.4: Average per capita Food share by consumption quintile and poverty status"
    n = 0
    for label, values in T114:
        if len(values) != 8:
            raise SystemExit(label)
        for category, value in zip(FOOD_COLS, values):
            if value not in chapter:
                raise SystemExit(("t114", label, value))
            n += 1
            row = base("11.4", stat114, "percent")
            row.update({
                "id": f"NP-NLSS-T114-{n}",
                "geo": label,
                "category": category,
                "value": number(value),
            })
            add(shares, seen_s, row)

    stat115 = "Table 11.5: Total nominal Household consumption (NRs. billions) by domain level consumption quintile"
    n = 0
    for label, values in T115:
        if len(values) != 6:
            raise SystemExit(label)
        for category, value in zip(QUINTILE, values):
            if value not in chapter:
                raise SystemExit(("t115", label, value))
            n += 1
            row = base("11.5", stat115, "NRs. billions")
            row.update({
                "id": f"NP-NLSS-T115-{n}",
                "geo": label,
                "category": category,
                "value": number(value),
            })
            add(amounts, seen_a, row)

    stat116 = "Table 11.6: Average per capita consumption by consumption deciles/ quintiles and Ratios"
    for index, (label, value) in enumerate(T116_DECILE, start=1):
        printed = indian(value)
        if printed not in chapter:
            raise SystemExit(("t116", printed))
        row = base("11.6", stat116, "NRs.")
        row.update({
            "id": f"NP-NLSS-T116D-{index}",
            "geo": "Consumption Deciles(domain), " + label,
            "category": "Per capita consumption",
            "value": number(value),
        })
        add(amounts, seen_a, row)
    for index, (label, value) in enumerate(T116_QUINTILE, start=1):
        printed = indian(value)
        if printed not in chapter:
            raise SystemExit(("t116q", printed))
        row = base("11.6", stat116, "NRs.")
        row.update({
            "id": f"NP-NLSS-T116Q-{index}",
            "geo": "Consumption Quintiles(domain), " + label,
            "category": "Per capita consumption",
            "value": number(value),
        })
        add(amounts, seen_a, row)

    stat_box = "Box 11.1: Nominal per capita consumption, 1995/96 – 2022/23"
    n = 0
    for label, values in BOX_AMOUNT.items():
        for year, value in zip(BOX_YEARS, values):
            printed = indian(value)
            if printed not in chapter:
                raise SystemExit(("box", label, printed))
            n += 1
            row = base("11.1", stat_box, "NRs.", year)
            row.update({
                "id": f"NP-NLSS-B111-{n}",
                "geo": label,
                "category": "Nominal per capita consumption",
                "value": number(value),
            })
            if year in ("2010/11", "2022/23"):
                row["note"] = NOTE
            add(amounts, seen_a, row)
    n = 0
    for label, values in BOX_SHARE.items():
        for year, value in zip(BOX_SHARE_YEARS, values):
            if value not in chapter:
                raise SystemExit(("box share", label, value))
            n += 1
            row = base("11.1", stat_box, "percent", year)
            row.update({
                "id": f"NP-NLSS-B111S-{n}",
                "geo": label,
                "category": "Share of non-food on nominal household consumption",
                "value": number(value),
            })
            if year in ("2010/11", "2022/23"):
                row["note"] = NOTE
            add(shares, seen_s, row)

    if any("Ratio" in row["category"] or "ratio" in row["category"] for row in amounts + shares):
        raise SystemExit("ratio")
    nepal = next(row for row in amounts if row["id"] == "NP-NLSS-T112-1")
    if nepal["value"] != 523413:
        raise SystemExit(nepal)
    food = next(row for row in shares if row["id"] == "NP-NLSS-T112S-1-1")
    if food["value"] != 51.7:
        raise SystemExit(food)
    per_capita = next(row for row in amounts if row["id"] == "NP-NLSS-T113-6")
    if per_capita["geo"] != "Nepal" or per_capita["category"] != "Total" or per_capita["value"] != 130853:
        raise SystemExit(per_capita)
    billions = next(row for row in amounts if row["id"] == "NP-NLSS-T115-6")
    if billions["value"] != 3760.8 or billions["unit"] != "NRs. billions":
        raise SystemExit(billions)

    def dump(path, rows):
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
            newline="\n",
        )

    dump(ROOT / "np_hbs.jsonl", amounts)
    dump(ROOT / "np_hbs_share.jsonl", shares)
    print("amounts", len(amounts), "shares", len(shares), flush=True)


if __name__ == "__main__":
    main()
