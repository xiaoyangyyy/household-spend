# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.dosm.gov.my/portal-main/release-content/household-expenditure-survey-report--malaysia--states-"
text = PdfReader(ROOT / "_probe" / "my_hes_file.bin").pages[1].extract_text()
text = " ".join(text.split())
shares = []
means = []


def add(bucket, row_id, geo, year, category, value, unit):
    bucket.append({
        "id": row_id,
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "source": "dosm-hes",
        "source_url": URL,
        "authority": "Department of Statistics Malaysia",
        "text_language": "en",
    })


pattern = re.search(
    r"composition of expenditure pattern \(([\d.]+)%\).*?four main groups of expenditure which are "
    r"Housing, water, electricity, gas and other fuels \(([\d.]+)%\), "
    r"Food and beverages \(([\d.]+)%\); "
    r"Restaurant and accommodation services \(([\d.]+)%\); and Transport \(([\d.]+)%\)\.",
    text,
    re.S,
)
if not pattern:
    raise SystemExit(text[:400])
combined, housing, food, restaurant, transport = (float(item) for item in pattern.groups())
for key, category, value in (
    ("G", "four main groups of expenditure", combined),
    ("H", "Housing, water, electricity, gas and other fuels", housing),
    ("F", "Food and beverages", food),
    ("R", "Restaurant and accommodation services", restaurant),
    ("T", "Transport", transport),
):
    add(shares, f"MY-HES-2022-{key}", "Malaysia", "2022", category, value, "%")
away = re.search(
    r"spending on food away from home to ([\d.]+) per cent \(2019: ([\d.]+)%\)",
    text,
)
food_2019 = re.search(r"expenditure on Food and beverages to [\d.]+ per cent \(2019: ([\d.]+)%\)", text)
restaurant_2019 = re.search(
    r"Restaurant and accommodation services increased [\d.]+ percentage point to [\d.]+ per cent \(2019: ([\d.]+)%\)",
    text,
)
if not away or not food_2019 or not restaurant_2019:
    raise SystemExit("missing 2019 share")
add(shares, "MY-HES-2022-A", "Malaysia", "2022", "food away from home", float(away.group(1)), "%")
add(shares, "MY-HES-2019-A", "Malaysia", "2019", "food away from home", float(away.group(2)), "%")
add(shares, "MY-HES-2019-F", "Malaysia", "2019", "Food and beverages", float(food_2019.group(1)), "%")
add(shares, "MY-HES-2019-R", "Malaysia", "2019", "Restaurant and accommodation services", float(restaurant_2019.group(1)), "%")
rose = re.search(r"rose from RM([\d,]+) in 2019 to RM([\d,]+) in 2022", text)
if not rose:
    raise SystemExit("missing national mean")
add(means, "MY-HES-2019-M", "Malaysia", "2019", "average monthly household consumption expenditure", int(rose.group(1).replace(",", "")), "RM")
add(means, "MY-HES-2022-M", "Malaysia", "2022", "average monthly household consumption expenditure", int(rose.group(2).replace(",", "")), "RM")
for geo, amount in re.findall(r"(W\.P\. Putrajaya|W\.P\. Kuala Lumpur|Selangor|Melaka|Johor|Pulau Pinang) \(RM([\d,]+)\)", text):
    add(means, f"MY-HES-2022-M-{geo}", geo, "2022", "average monthly household consumption expenditure", int(amount.replace(",", "")), "RM")
if (combined, housing, food, restaurant, transport) != (66.9, 23.2, 16.3, 16.1, 11.3):
    raise SystemExit((combined, housing, food, restaurant, transport))
if (away.group(1), away.group(2), food_2019.group(1), restaurant_2019.group(1)) != ("15.3", "11.2", "16.9", "13.7"):
    raise SystemExit("share mismatch")
if rose.groups() != ("4,609", "5,150") or len(means) != 8 or len(shares) != 9:
    raise SystemExit((rose.groups(), len(means), len(shares)))
putrajaya = next(row for row in means if row["geo"] == "W.P. Putrajaya")
if putrajaya["value"] != 8897:
    raise SystemExit(putrajaya["value"])
for name, rows in (("my_hbs.jsonl", means), ("my_hbs_share.jsonl", shares)):
    path = ROOT / name
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
    print(name, len(rows), flush=True)
