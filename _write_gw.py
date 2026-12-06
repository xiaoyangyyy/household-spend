# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.stat-guinebissau.com/Menu_principal/Pubica%C3%A7%C3%B5es/ILAP/perfil_pbreza_2010.pdf"
PAGE = "https://www.stat-guinebissau.com/Menu_principal/Pubica%C3%A7%C3%B5es/relatorios.html"
GEOS = ("Bissau", "Autres régions", "Ensemble")
NUM = re.compile(r"\d{1,3}(?: \d{3})*,\d+")
means = []
shares = []


def clean(text):
    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


def amount(token):
    whole, frac = token.replace(" ", "").split(",")
    return float(f"{whole}.{frac}")


def add(bucket, table, geo, year, category, value, unit, statistic):
    bucket.append({
        "id": "",
        "geo": geo,
        "year": str(year),
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "ine-ilap",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Instituto Nacional de Estatística",
        "text_language": "fr",
    })


reader = PdfReader(str(ROOT / "_probe" / "gw_ilap2010.pdf"))
lines = []
for index in (13, 14, 15):
    for line in (reader.pages[index].extract_text() or "").splitlines():
        line = clean(line)
        if line:
            lines.append(line)

table = None
year = None
category = None
for line in lines:
    if line.startswith("Tableau : Evolution") and "courantes" in line:
        table = "Tcourant"
        year = None
        category = None
        continue
    if line.startswith("Tableau : Evolution") and "réelles" in line:
        table = "Treel"
        year = None
        category = None
        continue
    if line.startswith("Tableau : Répartition"):
        table = "Tpart"
        year = "2010"
        category = None
        continue
    if line.startswith("Evolution") or line.startswith("Indice"):
        table = None
        continue
    if table in {"Tcourant", "Treel"}:
        if line in {"2010", "2002"}:
            year = line
            continue
        if "moyenne par ménage" in line:
            category = "Dépense annuelle moyenne par ménage"
        elif "moyenne par tête" in line:
            category = "Dépense annuelle moyenne par tête"
        found = NUM.findall(line)
        if category and year and len(found) == 3:
            for geo, token in zip(GEOS, found):
                add(means, table, geo, year, category, amount(token), "francs CFA", "Evolution des dépenses par ménage et par tête")
            category = None
        continue
    if table == "Tpart":
        found = NUM.findall(line)
        if len(found) != 9:
            continue
        label = NUM.sub("", line).strip(" -")
        label = re.sub(r"\s+", " ", label).strip()
        if not label:
            continue
        for geo, token in zip(GEOS, (found[2], found[5], found[8])):
            add(shares, "Tpart", geo, "2010", label, amount(token), "%", "Répartition des dépenses annuelles selon la tranche de dépenses annuelles par tête")

by_mean = {(row["table"], row["year"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["geo"], row["category"]): row["value"] for row in shares}
assert by_mean[("Tcourant", "2010", "Ensemble", "Dépense annuelle moyenne par tête")] == 188549.8
assert by_mean[("Tcourant", "2010", "Bissau", "Dépense annuelle moyenne par ménage")] == 1705321.8
assert by_mean[("Tcourant", "2010", "Autres régions", "Dépense annuelle moyenne par tête")] == 169878.0
assert by_mean[("Tcourant", "2002", "Ensemble", "Dépense annuelle moyenne par tête")] == 164061.0
assert by_mean[("Treel", "2010", "Bissau", "Dépense annuelle moyenne par ménage")] == 1467914.3
assert by_mean[("Treel", "2010", "Ensemble", "Dépense annuelle moyenne par ménage")] == 1341073.7
assert ("Treel", "2010", "Ensemble", "Dépense annuelle moyenne par tête") not in by_mean
assert by_share[("Bissau", "235 000 FCFA et +")] == 61.0
assert by_share[("Ensemble", "Moins de 65 000 FCFA")] == 4.7
assert by_share[("Autres régions", "65 000 - 100 000 FCFA")] == 11.5
values = {row["value"] for row in means + shares}
assert 0.46 not in values
assert 33.0 not in values
assert 110400 not in values
assert 1462900 not in values
assert 15712.5 not in values
assert 209015.8 not in values
assert all("pauvret" not in row["category"].lower() for row in means + shares)

for bucket in (means, shares):
    for index, row in enumerate(bucket, start=1):
        row["id"] = f"GW-ILAP-{row['table']}-{index}"

for name, rows in (("gw_ilap.jsonl", means), ("gw_ilap_share.jsonl", shares)):
    path = ROOT / name
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(name, len(rows), flush=True)
