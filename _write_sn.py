# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.ansd.sn/enquete"
PDF = "https://www.ansd.sn/sites/default/files/2024-07/Rapport_Final_EHCVM_2021-2022_VF_0.pdf"
TEXT = (ROOT / "_probe" / "sn_exp.txt").read_text(encoding="utf-8")
TEXT = TEXT.replace("\u202f", "").replace("\u00a0", "")
means = []
shares = []


def clean(token):
    number = Decimal(token.replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"SN-EHCVM-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2021/2022",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "ansd-ehcvm",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Agence Nationale de la Statistique et de la Démographie",
        "text_language": "fr",
    })


summary = "Dépenses annuelles moyennes de consommation par tête (en FCFA)"
geos = ("Dakar", "Autres urbains", "Ensemble", "Rural", "National")
line = next(item for item in TEXT.splitlines() if item.startswith("Dépenses annuelles moyennes"))
found = [clean(token) for token in re.findall(r"\d+", line)]
if len(found) != 5:
    raise SystemExit(found)
for geo, value in zip(geos, found):
    add(means, "IND", geo, summary, value, "FCFA", "TABLEAUX RECAPITULATIFS DES PRINCIPAUX INDICATEURS")

stat3 = "Tableau III-3 : Répartition des dépenses de consommation par poste selon le statut de pauvreté du ménage"
for line in TEXT.split("===== PAGE 35 =====")[1].split("Tableau III-4")[0].splitlines():
    match = re.match(r"(.+?)\s+(\d+(?:,\d+)?)\s+(\d+(?:,\d+)?)\s+(\d+(?:,\d+)?)\s*$", line.strip())
    if not match:
        continue
    category = match.group(1).strip()
    for geo, token in zip(("Non pauvre", "Pauvre", "Nationale"), match.groups()[1:]):
        add(shares, "T33", geo, category, clean(token), "%", stat3)

stat8 = "Tableau IV-8: Dépenses moyenne d'éducation des ménages"
categories = (
    "Frais de scolarité (y compris les frais d'inscription)",
    "Frais de fournitures (livres, cahiers)",
    "Frais pour les autres matériels scolaires",
    "Autres dépenses",
    "Dépenses totales",
)
share_categories = categories[:4]
for line in TEXT.split("===== PAGE 48 =====")[1].split("Source : ANSD")[0].splitlines():
    stripped = line.strip()
    if stripped == "Plus":
        continue
    if stripped.startswith("pauvre"):
        stripped = "Plus " + stripped
    if not re.match(r"(Plus|Q\d|Total)\b", stripped):
        continue
    parts = stripped.split()
    if parts[0] == "Plus":
        geo = parts[0] + " " + parts[1]
        nums = parts[2:]
    else:
        geo = parts[0]
        nums = parts[1:]
    values = [clean(token) for token in nums]
    if len(values) != 9:
        raise SystemExit((geo, values))
    for category, value in zip(categories, values[:5]):
        add(means, "T48", geo, category, value, "FCFA", stat8)
    for category, value in zip(share_categories, values[5:]):
        add(shares, "T48S", geo, category, value, "%", stat8)

checks = {
    ("IND", "means", "Dakar", summary): 868671,
    ("IND", "means", "Rural", summary): 402240,
    ("IND", "means", "National", summary): 542706,
    ("T33", "shares", "Nationale", "Achat dépense alimentaire"): 35.5,
    ("T33", "shares", "Pauvre", "Logement"): 3,
    ("T33", "shares", "Nationale", "Total"): 100,
    ("T48", "means", "Total", "Dépenses totales"): 120894,
    ("T48", "means", "Plus riche", "Frais de scolarité (y compris les frais d'inscription)"): 138323,
    ("T48S", "shares", "Plus pauvre", "Frais de scolarité (y compris les frais d'inscription)"): 29.8,
}
for (table, kind, geo, category), expected in checks.items():
    rows = means if kind == "means" else shares
    found = [row["value"] for row in rows if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if found != [expected]:
        raise SystemExit((table, geo, category, found))
if any(row["value"] in (369666, 196233) for row in means + shares):
    raise SystemExit("kept a poverty line")
if len({row["id"] for row in means}) != len(means) or len({row["id"] for row in shares}) != len(shares):
    raise SystemExit("duplicate id")
for name, rows in (("sn_ehcvm.jsonl", means), ("sn_ehcvm_share.jsonl", shares)):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
    print(name, len(rows), flush=True)
