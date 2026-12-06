# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19A-" in line]
print("n", len(rows))
bad = [row for row in rows if row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] in {7139, 3969.3, 2.2, 2.20}]
print("bad", len(bad), bad[:3])


def show(pred):
    hit = next(row for row in rows if pred(row))
    print(hit["geo"], hit["category"][:40], hit["statistic"], hit["unit"], hit["value"], hit.get("note"))

show(lambda row: row["id"].startswith("AT-KE-19A-Tabelle_1_1-") and row["category"].startswith("Verbrauchsausgaben insgesamt") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
show(lambda row: row["id"].startswith("AT-KE-19A-Tabelle_1_1-") and row["category"].startswith("Verbrauchsausgaben insgesamt") and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "Euro")
show(lambda row: row["id"].startswith("AT-KE-19A-Tabelle_1_1-") and row["category"].startswith("Ernährung") and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "Euro")
show(lambda row: row["id"].startswith("AT-KE-19A-Tabelle_1_1-") and row["category"].startswith("Ernährung") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "%")
show(lambda row: "Tabelle_4_3a" in row["id"] and row["geo"] == "Wien" and row["category"].startswith("Ernährung") and row["unit"] == "Euro")
show(lambda row: row["geo"] == "Besiedlungsdichte hoch" and row["category"].startswith("Haushaltsausgaben insgesamt") and row["statistic"].startswith("Alle Haushalte, Haushalts") and row["unit"] == "Euro")
show(lambda row: row["geo"] == "Österreich" and row["category"].startswith("Haushaltsausgaben insgesamt") and row["statistic"].startswith("Alle Haushalte, Äquivalenz") and "Tabelle_4_1b" in row["id"] and row["unit"] == "Euro")
show(lambda row: row["geo"] == "Burgenland" and row["category"].startswith("Ernährung") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "%")
print("years", sorted({row["year"] for row in rows}))
print("units", sorted({row["unit"] for row in rows}))
