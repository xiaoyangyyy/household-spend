import csv
from collections import Counter
from pathlib import Path

path = Path(r"D:\555\household-spend\_probe\oecd_2022_labels.csv")
with path.open(encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    print("fields", reader.fieldnames)
    row = next(reader)
    for k, v in row.items():
        if v:
            print(f"  {k}={v[:80]}")
    tables = Counter()
    sectors = Counter()
    trans = Counter()
    prices = Counter()
    units = Counter()
    transforms = Counter()
    mults = Counter()
    currencies = Counter()
    n_xdc = 0
    for row in reader:
        tables[row.get("TABLE_IDENTIFIER", "") + "|" + row.get("Table identifier", "")] += 1
        sectors[row.get("SECTOR", "")] += 1
        trans[row.get("TRANSACTION", "")] += 1
        prices[row.get("PRICE_BASE", "") + "|" + row.get("Price base", "")] += 1
        units[row.get("UNIT_MEASURE", "") + "|" + row.get("Unit of measure", "")] += 1
        transforms[row.get("TRANSFORMATION", "")] += 1
        mults[row.get("UNIT_MULT", "") or row.get("Unit multiplier", "")] += 1
        currencies[row.get("CURRENCY", "") or row.get("Currency", "")] += 1
        if row.get("UNIT_MEASURE") == "XDC" and row.get("PRICE_BASE") == "V":
            n_xdc += 1
print("tables", tables)
print("sectors", sectors)
print("trans", trans)
print("prices", prices)
print("units", units)
print("transforms", transforms)
print("mults", mults)
print("currencies", currencies)
print("xdc current", n_xdc)
