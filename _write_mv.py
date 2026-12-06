# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PDF = "https://statisticsmaldives.gov.mv/mbs/wp-content/uploads/2016/03/HIES-Report-2016-Expenditure.pdf"
PAGE = "https://statisticsmaldives.gov.mv/household-income-expenditure-survey-2016/"
GEOS = ("Republic", "Male'", "Atolls")
HH = (
    "Average Monthly expenditure per household",
    "Median Monthly expenditure per household",
    "Per capita expenditure per month",
    "Median Per capita expenditure per month",
)
means = []
shares = []


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"MV-HIES-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2016",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nbs-hies",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "National Bureau of Statistics",
        "text_language": "en",
    })


def grid(table, rows, categories, statistic, bucket, unit):
    for geo, values in rows:
        if len(values) != len(categories):
            raise SystemExit(f"{table} {geo} {values}")
        for category, value in zip(categories, values):
            add(bucket, table, geo, category, value, unit, statistic)


stat23 = "Table 2.3: Summary of Monthly Expenditure by locality, 2016"
rows23 = (
    ("Republic", (25119, 19843, 4768, 3850)),
    ("Male'", (34341, 30560, 6505, 5653)),
    ("Atolls", (18498, 15040, 3517, 2847)),
)
grid("T23", rows23, HH, stat23, means, "MVR")

stat24 = "Table 2.4: Average and median monthly household expenditure and per capita expenditure by Atolls, 2016"
rows24 = (
    ("Republic", (25119, 19843, 4768, 3850)),
    ("Male'", (34341, 30560, 6505, 5653)),
    ("Atolls", (18498, 15040, 3517, 2847)),
    ("North Thiladhunmathi (HA)", (18552, 13588, 3844, 3209)),
    ("South Thiladhunmathi (HDh)", (15809, 12722, 3157, 2538)),
    ("North Miladhunmadulu (Sh)", (18522, 15106, 3408, 2871)),
    ("South Miladhunmadulu (N)", (16788, 12864, 3428, 2732)),
    ("North Maalhosmadulu (R)", (18753, 15040, 3579, 2926)),
    ("South Maalhosmadulu (B)", (14657, 11971, 2937, 2404)),
    ("Faadhippolhu (Lh)", (19307, 15639, 3821, 3352)),
    ("Male' Atoll (K)", (17521, 14830, 2999, 2465)),
    ("North Ari Atoll (AA)", (18137, 13990, 2982, 2523)),
    ("South Ari Atoll (ADh)", (21740, 18488, 3307, 2870)),
    ("Felidhu Atoll (V)", (16566, 13484, 3418, 2722)),
    ("Mulakatholhu (M)", (16454, 13615, 3296, 2665)),
    ("North Nilandhe Atoll (F)", (19852, 16724, 3235, 2481)),
    ("South Nilandhe Atoll (Dh)", (19648, 16879, 3069, 2608)),
    ("Kolhumadulu (Th)", (17805, 15397, 3416, 2854)),
    ("Hadhdhunmathi (L)", (21303, 15915, 3717, 2886)),
    ("North Huvadhu Atoll (GA)", (19331, 16262, 4118, 3202)),
    ("South Huvadhu Atoll (GDh)", (20381, 16586, 4149, 3100)),
    ("Gnaviyani (Gn)", (22043, 18937, 4129, 3395)),
    ("Addu (S)", (18726, 16168, 3721, 3247)),
)
grid("T24", rows24, HH, stat24, means, "MVR")

stat25 = "Table 2.5: Average household and per capita monthly expenditure by per capita expenditure quintiles, 2016"
cats25 = (
    "Average household expenditure, Republic",
    "Average household expenditure, Male'",
    "Average household expenditure, Atolls",
    "Per capita Expenditure, Republic",
    "Per capita Expenditure, Male'",
    "Per capita Expenditure, Atolls",
)
rows25 = (
    ("1", (9578, 9736, 9562, 1561, 1588, 1558)),
    ("2", (16165, 18090, 15739, 2698, 2772, 2679)),
    ("3", (22557, 27289, 19850, 3856, 3903, 3820)),
    ("4", (28096, 31117, 24111, 5492, 5587, 5338)),
    ("5", (40502, 43698, 32910, 10251, 10375, 9879)),
    ("Average", (25119, 34341, 18498, 4768, 6505, 3517)),
)
grid("T25", rows25, cats25, stat25, means, "MVR")

stat26 = "Table 2.6: Summary indicators on expenditure, 2016"
cats26 = (
    "Average Monthly expenditure per household",
    "Median Monthly expenditure per household",
    "Per capita expenditure per month",
    "Median Per capita expenditure per month",
    "Expenditure per person per day",
    "Median expenditure per person per day",
)
rows26 = (
    ("Republic", (25119, 19843, 4768, 3850, 157, 127)),
    ("Male'", (34341, 30560, 6505, 5653, 214, 186)),
    ("Atolls", (18498, 15040, 3517, 2847, 116, 94)),
)
grid("T26", rows26, cats26, stat26, means, "MVR")

stat27 = "Table 2.7: Average household expenditure and per capita expenditure by household size, 2016"
for size, values in (
    ("1 to 2", (8714, 12221, 6451)),
    ("3", (6210, 8054, 4744)),
    ("4", (5540, 7823, 3877)),
    ("5", (4968, 6827, 3462)),
    ("6", (4742, 6564, 3480)),
    ("7", (3996, 5646, 3079)),
    ("8", (4456, 5887, 3099)),
    ("9", (3527, 4589, 2895)),
    ("10+", (3559, 4632, 2809)),
    ("Average", (4768, 6505, 3517)),
):
    for geo, value in zip(GEOS, values):
        add(means, "T27", geo, size, value, "MVR", stat27)

def by_place(table, rows, statistic, bucket, unit):
    for category, values in rows:
        if len(values) != 3:
            raise SystemExit(f"{table} {category}")
        for geo, value in zip(GEOS, values):
            add(bucket, table, geo, category, value, unit, statistic)


stat28 = "Table 2.8: Average household expenditure and per capita monthly expenditure by broad expenditure groups, 2016"
rows28 = (
    ("Foods & beverages", (5411, 6185, 4856), (1027, 1172, 923)),
    ("Tobacco & chewing products", (432, 427, 436), (82, 81, 83)),
    ("Clothing and footwear", (1070, 1274, 923), (203, 241, 176)),
    ("Housing, water, electricity, gas and other fuels", (5751, 10709, 2192), (1092, 2029, 417)),
    ("Furnishings, household equipment and routine household maintenance", (1661, 1824, 1544), (315, 345, 293)),
    ("Health", (1632, 1742, 1554), (310, 330, 295)),
    ("Transport", (2130, 2468, 1888), (404, 467, 359)),
    ("Communication", (1865, 2401, 1481), (354, 455, 282)),
    ("Recreation and culture", (1325, 1670, 1077), (252, 316, 205)),
    ("Education", (1022, 1806, 459), (194, 342, 87)),
    ("Restaurants and hotels", (1447, 2174, 925), (275, 412, 176)),
    ("Miscellaneous goods and services", (1371, 1661, 1163), (260, 315, 221)),
    ("Average", (25119, 34341, 18498), (4768, 6505, 3517)),
)
by_place("T28", tuple((name, household) for name, household, _per_capita in rows28), stat28, means, "MVR")
by_place("T28PC", tuple((name, per_capita) for name, _household, per_capita in rows28), stat28, means, "MVR")

stat29 = "Table 2.9: Breakdown of expenditure by coicop 3-digit, Republic 2016"
rows29 = (
    ("Foods & beverages", (22, 18, 26)),
    ("Food", (18.39, 14.89, 23.07)),
    ("Non- alcoholic beverages", (2.32, 2.41, 2.19)),
    ("Food not stated", (0.83, 0.71, 0.99)),
    ("Tobacco & chewing products", (2, 1, 2)),
    ("Tobacco", (1.32, 0.99, 1.76)),
    ("Narcotics", (0.40, 0.25, 0.59)),
    ("Clothing and footwear", (4, 4, 5)),
    ("Clothes not elsewhere classified", (0.11, 0.09, 0.14)),
    ("Clothing", (3.16, 2.74, 3.73)),
    ("Footwear", (0.98, 0.88, 1.12)),
    ("Housing, water, electricity, gas and other fuels", (23, 31, 12)),
    ("Housing not stated", (0.00, 0.00, 0.01)),
    ("Actual rentals for Housing", (13.63, 23.10, 1.01)),
    ("Maintenance and repair of the dwelling", (1.66, 0.49, 3.23)),
    ("Water supply and miscellaneous services relating to the dwelling", (2.08, 3.35, 0.38)),
    ("Electricity, gas & other fuels", (5.53, 4.25, 7.23)),
    ("Furnishings, household equipment and routine household maintenance", (7, 5, 8)),
    ("Furnishing not elsewhere classified", (0.04, 0.05, 0.03)),
    ("Furniture and furnishings, carpets and other floor coverings", (1.30, 1.18, 1.45)),
    ("Household textiles", (0.36, 0.31, 0.44)),
    ("Household appliances", (2.14, 1.60, 2.85)),
    ("Glassware, tableware and household utensils", (0.37, 0.29, 0.47)),
    ("Tools and equipment for house and garden", (0.36, 0.13, 0.67)),
    ("Goods and services for routine household maintenance", (2.05, 1.76, 2.44)),
    ("Health", (6, 5, 8)),
    ("Medical products, appliances and equipment", (3.08, 2.52, 3.84)),
    ("Outpatient services", (3.18, 2.38, 4.24)),
    ("Hospital services", (0.23, 0.17, 0.31)),
    ("Transport", (8, 7, 10)),
    ("Transport not elsewhere classified", (0.00, 0.00, 0.00)),
    ("Purchase of vehicles", (3.02, 2.93, 3.13)),
    ("Operation of personal transport equipment", (0.74, 0.66, 0.84)),
    ("Transport services", (4.72, 3.59, 6.23)),
    ("Communication", (7, 7, 8)),
    ("Postal services", (0.01, 0.01, 0.01)),
    ("Telephone and telefax equipment", (0.89, 0.86, 0.94)),
    ("Telephone and telefax services", (6.52, 6.12, 7.06)),
    ("Recreation and culture", (5, 5, 6)),
    ("Recreation and cultural services not elsewhere classified", (1.53, 1.21, 1.97)),
    ("Audio-visual, photographic and information processing equipment", (1.12, 0.96, 1.33)),
    ("Other major durables for recreation and culture", (0.00, 0.00, 0.01)),
    ("Other recreational items and equipment, gardens and pets", (0.42, 0.44, 0.39)),
    ("Recreational and cultural services", (1.34, 1.51, 1.12)),
    ("Newspapers, books and stationery", (0.86, 0.74, 1.01)),
    ("Education", (4, 5, 2)),
    ("Pre-primary and primary education", (1.24, 1.65, 0.68)),
    ("Secondary education", (0.86, 1.20, 0.41)),
    ("Tertiary education", (1.08, 1.48, 0.55)),
    ("Education not definable by level", (0.88, 0.92, 0.84)),
    ("Restaurants and hotels", (6, 6, 5)),
    ("Catering services", (5.07, 5.79, 4.12)),
    ("Accommodation services", (0.69, 0.54, 0.88)),
    ("Miscellaneous goods and services", (5, 5, 6)),
    ("Miscellaneous not else where classified", (0.03, 0.03, 0.02)),
    ("Personal care", (4.93, 4.25, 5.83)),
    ("Personal effects n.e.c.", (0.31, 0.30, 0.34)),
    ("Insurance", (0.19, 0.26, 0.10)),
)
by_place("T29", rows29, stat29, shares, "%")

stat210 = "Table 2.10: Share of household expenditure and monthly average within housing category, 2016"
rows210_share = (
    ("Actual rentals for Housing", (14, 23, 1)),
    ("Maintenance and repair of the dwelling", (2, 0, 3)),
    ("Water supply and miscellaneous services relating to the dwelling", (2, 3, 0)),
    ("Electricity, gas & other fuels", (6, 4, 7)),
    ("Housing not stated", (0, 0, 0)),
)
rows210_mean = (
    ("Actual rentals for Housing", (11686, 12554, 3748)),
    ("Maintenance and repair of the dwelling", (839, 380, 1107)),
    ("Water supply and miscellaneous services relating to the dwelling", (826, 1188, 181)),
    ("Electricity, gas & other fuels", (1415, 1497, 1357)),
    ("Housing not stated", (1006, 996, 1015)),
)
by_place("T210", rows210_share, stat210, shares, "%")
by_place("T210", rows210_mean, stat210, means, "MVR")

stat211 = "Table 2.11: Summary statistics on rent, 2016"
for category, values in (
    ("Share of rent out of total household expenditure", (14, 23, 1)),
):
    for geo, value in zip(GEOS, values):
        add(shares, "T211", geo, category, value, "%", stat211)
for category, values in (
    ("Average monthly household expenditure on rent", (11686, 12554, 3748)),
    ("Median monthly household expenditure on rent", (12000, 12000, 2500)),
    ("Per capita monthly expenditure on rent", (2227, 2313, 1047)),
    ("Median per capita monthly expenditure on rent", (1857, 2000, 800)),
):
    for geo, value in zip(GEOS, values):
        add(means, "T211", geo, category, value, "MVR", stat211)

stat213 = "Table 2.13: Average household expenditure between rented and owner-occupied households in Male', 2016"
cats213 = (
    "Average monthly household expenditure, Owner occupied households",
    "Average monthly household expenditure, Rented households",
    "Per capita monthly expenditure, Owner occupied households",
    "Per capita monthly expenditure, Rented households",
)
rows213 = (
    ("Foods & beverages", (5826, 6394, 1160, 1178)),
    ("Tobacco & chewing products", (764, 724, 133, 124)),
    ("Clothing and footwear", (1233, 1421, 232, 259)),
    ("Housing, water, electricity, gas and other fuels", (3197, 15145, 624, 2790)),
    ("Furnishings, household equipment and routine household maintenance", (1890, 1814, 372, 333)),
    ("Health", (2738, 2064, 507, 365)),
    ("Transport", (2064, 2858, 404, 520)),
    ("Communication", (2393, 2440, 475, 450)),
    ("Recreation and culture", (1709, 1756, 331, 319)),
    ("Education", (2220, 2331, 372, 402)),
    ("Restaurants and hotels", (2968, 2883, 557, 524)),
    ("Miscellaneous goods and services", (1602, 1740, 314, 320)),
    ("Average expenditure", (25527, 39584, 5060, 7292)),
)
for product, values in rows213:
    for geo, value in zip(
        (
            "Owner occupied households",
            "Rented households",
            "Owner occupied households, per capita",
            "Rented households, per capita",
        ),
        values,
    ):
        add(means, "T213", geo, product, value, "MVR", stat213)

by_mean = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["category"]): row["value"] for row in shares}
assert by_mean[("T23", "Republic", "Average Monthly expenditure per household")] == 25119
assert by_mean[("T23", "Male'", "Average Monthly expenditure per household")] == 34341
assert by_mean[("T23", "Atolls", "Per capita expenditure per month")] == 3517
assert by_mean[("T24", "South Maalhosmadulu (B)", "Average Monthly expenditure per household")] == 14657
assert by_mean[("T24", "Gnaviyani (Gn)", "Median Monthly expenditure per household")] == 18937
assert by_mean[("T25", "1", "Average household expenditure, Republic")] == 9578
assert by_mean[("T25", "5", "Per capita Expenditure, Atolls")] == 9879
assert by_mean[("T28", "Republic", "Foods & beverages")] == 5411
assert by_mean[("T28", "Male'", "Housing, water, electricity, gas and other fuels")] == 10709
assert by_mean[("T28", "Atolls", "Housing, water, electricity, gas and other fuels")] == 2192
assert by_mean[("T28PC", "Atolls", "Housing, water, electricity, gas and other fuels")] == 417
assert by_share[("T29", "Republic", "Food")] == 18.39
assert by_share[("T29", "Republic", "Foods & beverages")] == 22
assert by_share[("T29", "Atolls", "Housing not stated")] == 0.01
assert by_share[("T29", "Republic", "Transport not elsewhere classified")] == 0.0
assert by_share[("T210", "Republic", "Housing not stated")] == 0
assert by_mean[("T210", "Male'", "Actual rentals for Housing")] == 12554
assert by_mean[("T211", "Atolls", "Median monthly household expenditure on rent")] == 2500
assert by_mean[("T213", "Rented households", "Housing, water, electricity, gas and other fuels")] == 15145
assert by_mean[("T213", "Owner occupied households, per capita", "Average expenditure")] == 5060
written = {row["value"] for row in means + shares}
assert 2186 not in written and 29 not in written and 5.3 not in written and 5800 not in written
for name, rows in (("mv_hies.jsonl", means), ("mv_hies_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
