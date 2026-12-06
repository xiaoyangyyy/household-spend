# -*- coding: utf-8 -*-
"""Solomon Islands 2024/25 HIES tables 17 and 19."""
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
OUT = ROOT / "sb_hies2025.jsonl"
PAGE = "https://statistics.gov.sb/category/statistics/demographic-statistics/household-income-and-expenditure-survey/"
FILE = "https://statistics.gov.sb/download/45/press-releases/2500/sol_2026_hies_basic_report.pdf"
KINDS = ("Cash", "Gift received", "Home production", "Imputed rents (net)", "Total")

# None is a printed dash and is not written.
TABLES = {
    "T17": {
        "title": "Table 17 Total Annual Household Consumption in COICOP Division by Source, $SBD",
        "rows": [
            ("01-Food & non-alcoholic beverages", (3827154078, 277406778, 2709270291, None, 6813831147), 42.2),
            ("02-Alcohol & tobacco", (689561796, None, None, None, 689561796), 4.3),
            ("03-Clothing", (371981345, None, None, None, 371981345), 2.3),
            ("04-Housing", (65044964, None, None, 3287756715, 3352801679), 20.8),
            ("05-Furnishing & equipment", (623639786, None, None, None, 623639786), 3.9),
            ("06-Health", (174569130, None, None, None, 174569130), 1.1),
            ("07-Transport", (1048326638, None, None, None, 1048326638), 6.5),
            ("08-Communication", (401818162, None, None, None, 401818162), 2.5),
            ("09-Recreation sport & culture", (49887475, None, None, None, 49887475), 0.3),
            ("10-Education", (951834324, None, None, None, 951834324), 5.9),
            ("11-Accommodation & food away from home", (1610907796, None, None, None, 1610907796), 10.0),
            ("12-Miscellaneous goods & services", (55001712, None, None, None, 55001712), 0.3),
            ("Total", (9869727206, 277406778, 2709270291, 3287756715, 16144160990), 100.0),
        ],
    },
    "T19": {
        "title": "Table 19 Average Annual Household Consumption in COICOP Division by Source, $SBD",
        "rows": [
            ("01-Food & non-alcoholic beverages", (23724, 1720, 16794, None, 42237), 42.2),
            ("02-Alcohol & tobacco", (4274, None, None, None, 4274), 4.3),
            ("03-Clothing", (2306, None, None, None, 2306), 2.3),
            ("04-Housing", (403, None, None, 20380, 20783), 20.8),
            ("05-Furnishing & equipment", (3866, None, None, None, 3866), 3.9),
            ("06-Health", (1082, None, None, None, 1082), 1.1),
            ("07-Transport", (6498, None, None, None, 6498), 6.5),
            ("08-Communication", (2491, None, None, None, 2491), 2.5),
            ("09-Recreation sport & culture", (309, None, None, None, 309), 0.3),
            ("10-Education", (5900, None, None, None, 5900), 5.9),
            ("11-Accommodation & food away from home", (9986, None, None, None, 9986), 10.0),
            ("12-Miscellaneous goods & services", (341, None, None, None, 341), 0.3),
            ("Total", (61180, 1720, 16794, 20380, 100073), 100.0),
        ],
    },
}


def main():
    rows = []
    for table, spec in TABLES.items():
        for label, values, share in spec["rows"]:
            parts = [value for value in values[:4] if value is not None]
            if abs(values[4] - sum(parts)) > 1:
                raise SystemExit((table, label, values[4], sum(parts)))
            for kind, value in zip(KINDS, values):
                if value is None:
                    continue
                rows.append((table, spec["title"], label, kind, value, "SBD"))
            rows.append((table, spec["title"], label, "%", share, "%"))
    cash = [row[4] for row in rows if row[0] == "T17" and row[2] != "Total" and row[3] == "Cash"]
    if sum(cash) != 9869727206:
        raise SystemExit(sum(cash))
    if sum(row[4] for row in rows if row[0] == "T19" and row[2] != "Total" and row[3] == "Cash") != 61180:
        raise SystemExit("t19 cash")
    with OUT.open("w", encoding="utf-8", newline="\n") as handle:
        for number, (table, title, label, kind, value, unit) in enumerate(rows, start=1):
            body = {
                "id": f"SB-HIES-2025-{table}-{number}",
                "geo": "National",
                "year": "2024/25",
                "category": f"{label}, {kind}",
                "value": value,
                "unit": unit,
                "statistic": title,
                "source": "sinso-hies",
                "table": table,
                "source_url": FILE,
                "page": PAGE,
                "authority": "Solomon Islands National Statistics Office",
                "text_language": "en",
            }
            handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    print("rows", len(rows), flush=True)


if __name__ == "__main__":
    main()
