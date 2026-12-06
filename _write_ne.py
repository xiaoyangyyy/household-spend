# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.stat-niger.org/?rapport_enquete=enquete-harmonisee-sur-les-conditions-de-vie-des-menages-ehcvm"
PDF = "https://www.stat-niger.org/wp-content/uploads/rapport_enquete/EHCVM/rapport_indicateurs_sociaux.pdf"
reader = PdfReader(ROOT / "_probe" / "ne_indicateurs.pdf")
parts = []
for index in (94, 95, 96, 143, 145, 146, 147, 148):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
TEXT = "".join(parts).replace("\u202f", " ").replace("\u00a0", " ")
means = []
shares = []
SKIP = {
    "Région de résidence", "Région", "Milieu de résidence", "Milieu", "Genre", "Sexe",
    "Qui gère l'école", "Frais scolarité", "Frais",
}


def clean(token):
    number = Decimal(token.replace(" ", "").replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic, year):
    bucket.append({
        "id": f"NE-EHCVM-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "ins-ehcvm",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Institut National de la Statistique",
        "text_language": "fr",
    })


def block(start, end):
    i = TEXT.find(start)
    if i < 0:
        raise SystemExit(start)
    j = TEXT.find(end, i + len(start))
    if j < 0:
        raise SystemExit(end)
    return TEXT[i:j]


def education(table, start, end, categories, stat):
    pending = ""
    rows = []
    for raw in block(start, end).splitlines():
        line = raw.strip()
        if not line or line.startswith(("Source", "=====", "RAPPORT", "Tableau")):
            continue
        if re.fullmatch(r"\d{1,3}", line):
            continue
        nums = re.findall(r"\d+(?:,\d+)?", line)
        if len(nums) < len(categories):
            if len(line) < 30 and line not in SKIP and not line.startswith("Frais"):
                pending = (pending + " " + line).strip()
            else:
                pending = ""
            continue
        whole = (pending + " " + line).strip()
        pending = ""
        found = re.findall(r"\d+(?:,\d+)?", whole)
        if len(found) < len(categories):
            continue
        found = found[-len(categories):]
        label = re.sub(r"(?:\d+(?:,\d+)?\s*)+$", "", whole).strip()
        if not label or label in SKIP:
            continue
        rows.append((label, found))
    if not rows:
        raise SystemExit(table)
    for label, found in rows:
        for category, token in zip(categories, found):
            if category == "Bourses":
                continue
            add(means, table, label, category, clean(token), "FCFA", stat, "2020-2021")
    return rows


CAT8 = [
    "Frais scolarité", "Cotisation", "Cahiers & livres", "Autres fournitures",
    "Uniforme", "Cantine", "Transport", "Autres dépenses",
]
CAT9 = CAT8 + ["Bourses"]
rows60 = education(
    "T60", "Tableau 60", "Source : Enquête EHCVM 2021", CAT8,
    "Tableau 60:Répartition des dépenses moyennes par élève effectuées en 2020-2021 au primaire",
)
rows61 = education(
    "T61", "Tableau 61", "Source : Enquête EHCVM 2021", CAT8,
    "Tableau 61:Répartition des dépenses moyennes par élève du niveau secondaire 1 par élève",
)
rows62 = education(
    "T62", "Tableau 62", "Source : Enquête EHCVM 2021", CAT9,
    "Tableau 62:Répartition des dépenses d'éducation du secondaire 2 par élève en 2020-2021",
)

def label_before(line, found):
    label = line
    for token in reversed(found):
        label = label[:label.rfind(token)].rstrip()
    return label.strip()


STAT99 = "Tableau 99: Coefficients budgétaires de 2014 à 2022 (%)"
YEARS = ["2014", "2018/2019", "2021/2022"]
for raw in block("Tableau 99", "===== PAGE 146 =====").splitlines():
    line = raw.strip()
    found = re.findall(r"\d+,\d+|\b100\b", line)
    if len(found) != 3:
        continue
    label = label_before(line, found)
    if not label or label.startswith("Poste"):
        continue
    for year, token in zip(YEARS, found):
        add(shares, "T99", "Niger", label, clean(token), "%", STAT99, year)

STAT100 = "Tableau 100: Part des dépenses alimentaires dans les dépenses totales de ménages (%)"
for raw in block("Tableau 100", "Source : Enquête EHCVM 2021").splitlines():
    line = raw.strip()
    found = re.findall(r"\d+,\d+|\b100\b", line)
    if len(found) != 3:
        continue
    label = label_before(line, found)
    if not label or label.startswith(("Milieu", "Région", "Statut", "Niveau")):
        continue
    for year, token in zip(YEARS, found):
        add(shares, "T100", label, "Alimentaire", clean(token), "%", STAT100, year)

chart = block("Graphique 9", "Céréales")
singles = []
for raw in chart.splitlines():
    line = raw.strip()
    if re.search(r"0,0\s+5,0", line):
        break
    if re.fullmatch(r"\d+,\d+", line):
        singles.append(line)
labels = [
    "Poissons et fruits de mer",
    "Boissons non alcoolisées",
    "Sucres, chocolat et confiseries",
    "Fruits",
    "Lait, fromage et oeufs",
    "Huiles et graisses",
    "Epices, condiments et autres",
    "Legumineuses et tubercules",
    "Viandes",
    "Repas et boissons non alcoolisées des fêtes",
    "Légumes",
    "Repas et Boissons non alcoolisées pris hors menage",
    "Céréales",
]
if len(singles) != len(labels):
    raise SystemExit(("G9", singles))
stat9 = "Graphique 9 : Part des groupes d’aliments dans les dépenses alimentaires des ménages en 2021/2022 (%)"
for label, token in zip(labels, singles):
    add(shares, "G9", "Niger", label, clean(token), "%", stat9, "2021/2022")
if abs(sum(clean(token) for token in singles) - 100) > 0.05:
    raise SystemExit(singles)

page = TEXT
if not re.search(r"1 033 000 FCFA", page):
    raise SystemExit("food amount")
if not re.search(r"264 000\s*FCFA", page):
    raise SystemExit("housing amount")
if not re.search(r"46 500 FCFA", page):
    raise SystemExit("health amount")
add(
    means, "P92", "Niger",
    "consommation de produits alimentaires à domicile ou en dehors du domicile",
    1033000, "FCFA",
    "9.2.2. Consommation alimentaire selon les postes de produits alimentaires en 2021/202",
    "2021/2022",
)
add(
    means, "P93", "Niger",
    "Logement, eau, électricité, gaz et autres combustibles",
    264000, "FCFA",
    "9.3.1 Logement, eau, electricite, gaz et autres combustibles",
    "2021/2022",
)
add(
    means, "P93", "Niger", "Sante", 46500, "FCFA",
    "9.3.5 Sante", "2021/2022",
)


def one(bucket, table, geo, category, year=None):
    found = [
        row for row in bucket
        if row["table"] == table and row["geo"] == geo and row["category"] == category
        and (year is None or row["year"] == year)
    ]
    if len(found) != 1:
        raise SystemExit((table, geo, category, year, len(found)))
    return found[0]["value"]


def geo_value(rows, name, index):
    found = [item for item in rows if item[0] == name]
    if len(found) != 1:
        raise SystemExit((name, [item[0] for item in rows]))
    return clean(found[0][1][index])


assert geo_value(rows60, "Niamey", 0) == 17376.6
assert geo_value(rows60, "Diffa", 0) == 162.7
assert geo_value(rows60, "Agadez", 6) == 0
assert geo_value(rows60, "La Communauté", 0) == 0
assert geo_value(rows60, "Total", 0) == 3265.7
assert geo_value(rows61, "Niamey", 0) == 39736.5
assert geo_value(rows61, "Total", 0) == 12598.7
assert geo_value(rows62, "Niamey", 0) == 103605.7
assert geo_value(rows62, "Total", 0) == 56320.3
assert geo_value(rows62, "Total", 8) == 2821.9
assert all(row["category"] != "Bourses" for row in means)
assert one(shares, "T99", "Niger", "Alimentaire", "2021/2022") == 60.2
assert one(shares, "T99", "Niger", "Alimentaire", "2014") == 59.6
assert one(shares, "T99", "Niger", "Logement, eau, électricité, gaz et autres combustibles", "2021/2022") == 15.8
assert one(shares, "T99", "Niger", "Loisirs et culture", "2021/2022") == 0
assert one(shares, "T99", "Niger", "Restaurants et Hotels", "2018/2019") == 0
assert one(shares, "T100", "Rural", "Alimentaire", "2021/2022") == 65.2
assert one(shares, "T100", "Urbain", "Alimentaire", "2014") == 42.8
assert one(shares, "T100", "Niamey", "Alimentaire", "2021/2022") == 45.2
assert one(shares, "T100", "Zinder", "Alimentaire", "2021/2022") == 67
assert one(shares, "T100", "Q1", "Alimentaire", "2021/2022") == 68.2
assert one(shares, "T100", "Pauvre", "Alimentaire", "2021/2022") == 66.7
assert one(shares, "G9", "Niger", "Céréales") == 37.7
assert one(shares, "G9", "Niger", "Viandes") == 6.9
assert one(shares, "G9", "Niger", "Poissons et fruits de mer") == 1
assert one(shares, "G9", "Niger", "Repas et Boissons non alcoolisées pris hors menage") == 20.1
assert one(means, "P92", "Niger", "consommation de produits alimentaires à domicile ou en dehors du domicile", "2021/2022") == 1033000
assert one(means, "P93", "Niger", "Logement, eau, électricité, gaz et autres combustibles", "2021/2022") == 264000
assert one(means, "P93", "Niger", "Sante", "2021/2022") == 46500
assert len(rows60) == 19 and len(rows61) == 18 and len(rows62) == 18

for path, rows in (
    (ROOT / "ne_ehcvm.jsonl", means),
    (ROOT / "ne_ehcvm_share.jsonl", shares),
):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
