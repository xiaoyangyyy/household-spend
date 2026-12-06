# -*- coding: utf-8 -*-
import json
from pathlib import Path

root = Path(r"D:\555\household-spend")
total = 0
files = 0
for path in root.glob("*.jsonl"):
    files += 1
    with path.open(encoding="utf-8") as handle:
        total += sum(1 for _ in handle)
print("files", files, "total", total)

def show(path, **wanted):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            if all(record[key] == value for key, value in wanted.items()):
                print(record["table"], record["geo"], record["category"], record["value"], record["unit"])

amounts = root / "nc_bdf2019.jsonl"
shares = root / "nc_bdf2019_share.jsonl"
show(amounts, table="AG-age-menage", geo="Nouvelle-Calédonie", category="01 - Produits alimentaires")
show(amounts, table="AG-age-uc", geo="Nouvelle-Calédonie", category="01 - Produits alimentaires")
show(amounts, table="AC-age-menage", geo="Nouvelle-Calédonie", category="Ensemble")
show(shares, table="LIEU-mag", category="Hypermarché")
show(amounts, table="DT-csp-mensuelles", category="01-Pain et céréales, produits à base de céréales (yc pâtisserie, riz, pâtes)", geo="Nouvelle-Calédonie, Agriculteurs, artisans, commerçants, chefs d'ent.")
# mortgage and taxes absent
bad = 0
with amounts.open(encoding="utf-8") as handle:
    for line in handle:
        low = line.lower()
        if "remboursement" in low or "impôt" in low or "impot" in low or "transfert" in low or "gros travaux" in low:
            bad += 1
            print("BAD", line[:180])
print("bad", bad)
