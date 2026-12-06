# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.instat-mali.org/fr/publications/enquete-modulaire-et-permanente-aupres-des-menages-emop"
PDF = "https://www.instat-mali.org/laravel-filemanager/files/shares/eq/ranuel25_eq.pdf"
reader = PdfReader(ROOT / "_probe" / "ml_emop2025.pdf")
parts = []
for index in list(range(30, 37)) + [95] + list(range(100, 107)):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
TEXT = "".join(parts)
means = []
shares = []
CELL = re.compile(r"-|\d{1,2} \d{3}(?:,\d+)?|\d+(?:,\d+)?")
NUM = re.compile(r"(?:\d{1,3}(?: \d{3})+|\d+)(?:,\d+)?")
F12 = [
    "Alimentation et Boissons non alcoolisées",
    "Boissons alcoolisées, Tabac et Stupéfiants",
    "Articles d'Habillements et Chaussures",
    "Logements, Eau, Electricité, Gaz et Autres Combustibles",
    "Meubles, Articles de ménages et Entretien",
    "Santé",
    "Transport",
    "Communication",
    "Loisirs et Cultures",
    "Enseignements",
    "Restaurants et Hôtels",
    "Biens et services Divers",
]
F15 = [
    "Alimentation et Boissons non alcoolisées",
    "Boissons alcoolisées, Tabac et Stupéfiants",
    "Articles d'Habillement et Chaussures",
    "Logements, Eau, Electricité, Gaz et Autres Combustibles",
    "Meubles, Articles de ménages et Entretien",
    "Santé",
    "Transport",
    "Communication",
    "Loisirs et Cultures",
    "Enseignements",
    "Restaurants et Hôtels",
    "Biens et services divers",
]
REGIONS = [
    "Kayes", "Koulikoro", "Sikasso", "Ségou", "Mopti", "Tombouctou", "Gao", "Kidal",
    "Taoudenni", "Ménaka", "Nioro", "Kita", "Dioïla", "Nara", "Bougouni", "Koutiala",
    "San", "Douentza", "Bandiagara", "Bamako", "Ensemble",
]


def clean(token):
    number = Decimal(token.replace(" ", "").replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic, year="2025"):
    bucket.append({
        "id": f"ML-EMOP-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "instat-emop",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Institut National de la Statistique (INSTAT)",
        "text_language": "fr",
    })


def cells(text):
    return CELL.findall(text)


def block(start, end):
    i = TEXT.find(start)
    if i < 0:
        raise SystemExit(start)
    j = TEXT.find(end, i + len(start))
    if j < 0:
        raise SystemExit(end)
    return TEXT[i:j]


def page_rows(index):
    chunks = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text and text.strip() and tm[5] > 50:
            chunks.append((tm[5], tm[4], text.strip()))

    reader.pages[index].extract_text(visitor_text=visitor)
    chunks.sort(key=lambda item: -item[0])
    groups = []
    for y, x, text in chunks:
        if not groups or groups[-1][0] - y > 2.5:
            groups.append([y, [(x, text)]])
        else:
            groups[-1][1].append((x, text))
    return groups


def number_tokens(parts, xmin):
    return [text for x, text in sorted(parts) if x >= xmin and NUM.fullmatch(text)]


def lines_of(chunk):
    rows = []
    for raw in chunk.splitlines():
        line = raw.strip()
        if not line or line.startswith(("Source", "_____", "Résultats", "=====")):
            continue
        if re.fullmatch(r"\d{1,2}|[IVX]+", line):
            continue
        rows.append(line)
    return rows


def take(line, label):
    if label not in line:
        return None
    rest = line.split(label, 1)[1]
    found = cells(rest)
    return found or None


STAT11 = "Tableau 1.1 : Dépenses annuelles de consommation par type de ménage (FCFA)"
CAT11 = [
    "Dépenses totales",
    "Dépenses par ménage",
    "Dépenses par tête",
    "Dépenses par équivalent adulte",
]
UNIT11 = ["Milliards de FCFA", "FCFA", "FCFA", "FCFA"]
T11_LABELS = {
    "Masculin", "Féminin", "Sans instruction", "Primaire", "Secondaire", "Supérieur",
    "Moins nantis", "Quintile 2", "Quintile 3", "Quintile 4", "Plus nantis",
    "Bamako", "Autres villes", "Rural", "Ensemble",
}
seen11 = set()
for _, parts in page_rows(30):
    label = " ".join(text for x, text in sorted(parts) if x < 180).strip()
    found = number_tokens(parts, 200)
    if label not in T11_LABELS or len(found) != 4:
        continue
    seen11.add(label)
    for category, unit, token in zip(CAT11, UNIT11, found):
        add(means, "T11", label, category, clean(token), unit, STAT11)
if seen11 != T11_LABELS:
    raise SystemExit(("T11", T11_LABELS - seen11))

if not re.search(r"9 794 milliards de FCFA en 2024", TEXT):
    raise SystemExit("2024")
add(means, "P11", "Ensemble", "Dépenses totales", clean("9 794"), "Milliards de FCFA", "1.1. Consommation des ménages", "2024")
if not re.search(r"\(60,8 %\) sont effectuées par les populations du milieu rural", TEXT):
    raise SystemExit("60,8")
add(shares, "P11", "Rural", "Dépenses totales", clean("60,8"), "%", "1.1. Consommation des ménages")

STAT12 = "Tableau 1.2 : Structure de la consommation annuelle moyenne des ménages par quintile (%)"
Q12 = ["Moins nantis", "Quintile 2", "Quintile 3", "Quintile 4", "Plus nantis", "Ensemble"]
C12 = [
    "Consommation alimentaire sans autoconsommation",
    "Autoconsommation alimentaire",
    "Consommation non alimentaire sans les loyers",
    "Loyer payé y compris les imputations",
    "Total",
]
share_rows = []
for line in lines_of(block("Tableau 1.2", "Figure 1.1")):
    found = cells(line)
    if len(found) != 6:
        continue
    if "milliards de FCFA" in line:
        for geo, token in zip(Q12, found):
            add(means, "T12", geo, "Consommation totale", clean(token), "milliards de FCFA", STAT12)
    elif all("," in token for token in found):
        share_rows.append(found)
if len(share_rows) != len(C12):
    raise SystemExit(("T12", len(share_rows)))
for label, found in zip(C12, share_rows):
    for geo, token in zip(Q12, found):
        add(shares, "T12", geo, label, clean(token), "%", STAT12)

fig = re.search(
    r"70,1\s+69,3\s+68,1\s+67,6\s+67,9\s+68,5\s+29,9\s+30,7\s+31,9\s+32,4\s+32,1\s+31,5",
    TEXT,
)
if not fig:
    raise SystemExit("figure")
fig_values = cells(fig.group(0))
stat_fig = "Figure 1.1 : Répartition des parts alimentaires et non alimentaires selon le quintile (%)"
for geo, food, other in zip(Q12, fig_values[:6], fig_values[6:]):
    add(shares, "F11", geo, "Part alimentaire", clean(food), "%", stat_fig)
    add(shares, "F11", geo, "Part non alimentaire", clean(other), "%", stat_fig)

STAT13 = "Tableau 1.3 : Part des dépenses par fonction de consommation selon la région (%)"
for line in lines_of(block("Tableau 1.3", "Fonctions de consommation et niveau de pauvreté")):
    label = next((item for item in sorted(REGIONS, key=len, reverse=True) if line.startswith(item + " ")), None)
    if not label:
        continue
    found = cells(line[len(label):])
    if len(found) != 14:
        raise SystemExit(("T13", label, found))
    for category, token in zip(F12 + ["Total"], found[:-1]):
        if token == "-":
            continue
        add(shares, "T13", label, category, clean(token), "%", STAT13)
    add(means, "T13", label, "Montant", clean(found[-1]), "milliards de FCFA", STAT13)

def coicop_share(table, start, end, functions, geos, stat):
    pending = ""
    for line in lines_of(block(start, end)):
        if "Montant total" in line or line.startswith("FCFA") or line.startswith("Montant en"):
            found = cells(line)
            pending = ""
            if not found:
                continue
            if len(found) != len(geos):
                raise SystemExit((table, "montant", found, line))
            for geo, token in zip(geos, found):
                add(means, table, geo, "Montant total", clean(token), "milliards de FCFA", stat)
            continue
        found = cells(line)
        if not found:
            pending = (pending + " " + line).strip()
            continue
        label_line = (pending + " " + line).strip()
        pending = ""
        label = next((item for item in sorted(functions + ["Total"], key=len, reverse=True) if item in label_line), None)
        if not label:
            continue
        tail = label_line.split(label, 1)[1]
        found = re.findall(r"\b100\b", tail) if label == "Total" and "," not in tail else cells(tail)
        if len(found) != len(geos):
            raise SystemExit((table, label, found, label_line))
        for geo, token in zip(geos, found):
            add(shares, table, geo, label, clean(token), "%", stat)

coicop_share(
    "T14", "Tableau 1.4", "Fonctions de consommation et niveau d’instruction",
    F12, ["Non pauvre", "Pauvre", "Ensemble"],
    "Tableau 1.4 : Part des dépenses par fonction de consommation selon le niveau de pauvreté des ménages (%)",
)
coicop_share(
    "T15", "Tableau 1.5", "Tableau 1.6",
    F15, ["Sans instruction", "Primaire", "Secondaire", "Supérieur", "Ensemble"],
    "Tableau 1.5 : Part des dépenses de consommation par fonction selon le niveau d’instruction du chef du ménage (%)",
)
coicop_share(
    "T16", "Tableau 1.6", "1.3. Poids",
    F15, ["1-3 pers", "4-7 pers", "8-10 pers", "11-15 pers", "16+ pers", "Ensemble"],
    "Tableau 1.6 : Part des dépenses par fonction de consommation selon la taille de ménage (%)",
)

STAT17 = "Tableau 1.7 : Poids des principaux produits alimentaires consommés par ordre d’importance"
for line in lines_of(block("Tableau 1.7", "Tableau 1.8")):
    found = cells(line)
    if len(found) not in (2, 3):
        continue
    label = line[:line.find(found[0])].strip()
    if not label or label.startswith(("Produits", "Montant", "Poids", "Part")):
        continue
    add(means, "T17", "Ensemble", label, clean(found[0]), "millions de FCFA", STAT17)
    add(shares, "T17", "Ensemble", label, clean(found[1]), "%", STAT17)

STAT18 = "Tableau 1.8 : Les dix produits non-alimentaires les plus achetés par milieu"
geo = None
for line in lines_of(block("Tableau 1.8", "Loyers : y compris")):
    if line in {"Bamako", "Autres villes", "Rural"}:
        geo = line
        continue
    match = re.search(r"\d", line)
    if geo and match:
        label = line[:match.start()].strip()
        token = line[match.start():].replace(" ", "")
        if label and re.fullmatch(r"\d+", token):
            add(means, "T18", geo, label, int(token), "millions de FCFA", STAT18)

STAT31 = "Tableau A3 1: Structure de la consommation annuelle moyenne des ménages par région (%)"
C31 = [
    "Consommation alimentaire sans l'autoconsommation",
    "Autoconsommation alimentaire",
    "Consommation non alimentaire sans les loyers",
    "Loyer payé y compris les imputations",
    "Consommation totale",
]
for line in lines_of(block("Tableau A3 1", "Tableau A3 2")):
    label = next((item for item in sorted(REGIONS, key=len, reverse=True) if line.startswith(item + " ")), None)
    if not label:
        continue
    found = cells(line[len(label):])
    if len(found) != 6:
        raise SystemExit(("A31", label, found))
    for category, token in zip(C31, found[:-1]):
        add(shares, "A31", label, category, clean(token), "%", STAT31)
    add(means, "A31", label, "Consommation totale", clean(found[-1]), "milliards de FCFA", STAT31)

STAT32 = "Tableau A3 2: Structure de la consommation annuelle moyenne des ménages par milieu"
G32 = ["Bamako", "Autres villes", "Rural", "Mali"]
C32 = C31[:4] + ["Consommation totale"]
for line in lines_of(block("Tableau A3 2", "===== PAGE 101 =====")):
    if "milliards de FCFA" in line:
        found = cells(line)
        if len(found) != 4:
            raise SystemExit(("A32amt", found))
        for geo, token in zip(G32, found):
            add(means, "A32", geo, "Consommation totale", clean(token), "milliards de FCFA", STAT32)
        continue
    for label in C32:
        if line.startswith(label):
            found = cells(line[len(label):])
            if len(found) != 4:
                raise SystemExit(("A32", label, found))
            for geo, token in zip(G32, found):
                add(shares, "A32", geo, label, clean(token), "%", STAT32)

STAT315 = "Tableau A3 15: Montant des dépenses par fonction de consommation selon la région et niveau national (en milliards de FCFA)"
rows315 = []
for _, parts in page_rows(100):
    blob = " ".join(text for _, text in parts)
    if "Tableau" in blob or "Source" in blob or "Fonction" in blob:
        continue
    found = number_tokens(parts, 90)
    if len(found) == 13:
        rows315.append(found)
labels315 = REGIONS[:-1] + ["Total"]
if len(rows315) != len(labels315):
    raise SystemExit(("A315", len(rows315)))
for label, found in zip(labels315, rows315):
    for category, token in zip(F12 + ["Total"], found):
        add(means, "A315", label, category, clean(token), "milliards de FCFA", STAT315)

def ordered_amounts(page, count, geos, functions, table, unit, stat, year="2025"):
    found_rows = []
    for _, parts in page_rows(page):
        blob = " ".join(text for _, text in parts)
        if "pers" in blob or "Tableau" in blob or "Source" in blob or "Fonction" in blob:
            continue
        found = number_tokens(parts, 180)
        if len(found) == len(geos):
            found_rows.append(found)
    if len(found_rows) != count:
        raise SystemExit((table, len(found_rows)))
    for label, found in zip(functions, found_rows):
        for geo, token in zip(geos, found):
            add(means, table, geo, label, clean(token), unit, stat, year)

FUNDS = F12 + ["Ensemble"]
ordered_amounts(
    101, 13, ["Non pauvre", "Pauvre", "Ensemble"], FUNDS, "A316", "FCFA",
    "Tableau A3 16 : Montant des dépenses par fonction de consommation selon le niveau de pauvreté des ménages (FCFA)",
)
ordered_amounts(
    101, 13, ["Sans instruction", "Primaire", "Secondaire", "Supérieur", "Ensemble"], FUNDS,
    "A317", "million de FCFA",
    "Tableau A3 17 : Montant des dépenses par fonction de consommation selon le niveau d’instruction du chef du ménage (en million de FCFA)",
)
ordered_amounts(
    102, 13, ["1-3 pers", "4-7 pers", "8-10 pers", "11-15 pers", "16 pers et+", "Ensemble"], FUNDS,
    "A318", "million de FCFA",
    "Tableau A3 18: Montant des dépenses par fonction de consommation selon la taille des ménages (en million de FCFA)",
)

STAT319 = "Tableau A3 19 : Le poids des principaux produits alimentaires consommés"
G319 = ["Bamako", "Autres villes", "Rural", "Ensemble"]
for line in lines_of(block("Tableau A3 19", "ANNEXE 4")):
    if line.startswith("Montant"):
        found = cells(line)
        if len(found) != 4:
            raise SystemExit(("A319amt", found))
        for geo, token in zip(G319, found):
            add(means, "A319", geo, "Montant", clean(token), "milliards FCFA", STAT319)
        continue
    found = cells(line)
    if len(found) != 4:
        continue
    label = line[:line.find(found[0])].strip()
    if not label or label in {"Fonction", "Bamako"}:
        continue
    for geo, token in zip(G319, found):
        add(shares, "A319", geo, label, clean(token), "%", STAT319)

STAT41 = "Tableau A4 1 : Répartition des dépenses trimestrielles sans les biens durables, sur les fonctions de consommation (milliards de FCFA, %)"
Q41 = [
    "janvier-mars 2025 (P1)",
    "avril-juin 2025 (P2)",
    "juillet-septembre 2025 (P3)",
    "octobre-décembre 2025 (P4)",
]
pending = ""
for line in lines_of(block("Tableau A4 1", "Tableau A4 2")):
    found_now = cells(line)
    if not found_now:
        pending = (pending + " " + line).strip()
        continue
    label_line = (pending + " " + line).strip()
    pending = ""
    label = next((item for item in F12 + ["Total"] if item in label_line), None)
    if not label:
        continue
    found = cells(label_line.split(label, 1)[1])
    if len(found) != 8:
        raise SystemExit(("A41", label, found, label_line))
    for index, geo in enumerate(Q41):
        add(means, "A41", geo, label, clean(found[index * 2]), "milliards de FCFA", STAT41)
        add(shares, "A41", geo, label, clean(found[index * 2 + 1]), "%", STAT41)

STAT42 = "Tableau A4 2: Dépenses par ménage, par tête et par équivalent adulte (FCFA)"
CAT42 = ["Dépenses par ménage", "Dépenses par tête", "Dépenses par équivalent adulte"]
rows42 = []
for _, parts in page_rows(103):
    found = [token for token in number_tokens(parts, 150) if " " in token and "," not in token]
    if len(found) == 3:
        rows42.append(found)
if len(rows42) != 3:
    raise SystemExit(("A42", len(rows42), rows42))
for category, found in zip(CAT42, rows42):
    for geo, token in zip(("Urbain", "Rural", "Ensemble"), found):
        add(means, "A42", geo, category, clean(token), "FCFA", STAT42)

STAT43 = "Tableau A4 3 : Structure de la consommation trimestrielle des ménages maliens d’octobre à décembre 2024 selon le mode d’acquisition (milliards de FCFA, %)"
for line in lines_of(block("Tableau A4 3", "Tableau A4 4")):
    label = next((item for item in ("Achats", "Autoconsommation", "Cadeau", "Total") if line.startswith(item)), None)
    if not label:
        continue
    found = cells(line[len(label):])
    if len(found) != 6:
        raise SystemExit(("A43", label, found))
    for index, geo in enumerate(("Urbain", "Rural", "Total")):
        add(means, "A43", geo, label, clean(found[index * 2]), "milliards de FCFA", STAT43, "2024")
        add(shares, "A43", geo, label, clean(found[index * 2 + 1]), "%", STAT43, "2024")

F44 = F12[:-1] + ["Biens et services divers"]
STAT44 = "Tableau A4 4 : Part budgétaire des fonctions de consommation d’octobre à décembre 2023 selon le milieu de résidence (milliards de FCFA, %)"
for line in lines_of(block("Tableau A4 4", "Tableau A4 5")):
    label = next((item for item in F44 + ["Total"] if line.startswith(item)), None)
    if not label:
        continue
    found = cells(line[len(label):])
    if len(found) != 6:
        raise SystemExit(("A44", label, found))
    for index, geo in enumerate(("Urbain", "Rural", "Total")):
        add(means, "A44", geo, label, clean(found[index * 2]), "milliards de FCFA", STAT44, "2023")
        add(shares, "A44", geo, label, clean(found[index * 2 + 1]), "%", STAT44, "2023")

F45 = [
    "Alimentation et Boissons non alcoolisées",
    "Boissons alcoolisées, Tabac et Stupéfiants",
    "Articles d'Habillements et Chaussures",
    "Logements, Eau, Electricité, Gaz et Autres combustibles",
    "Meubles, Articles de ménages et Entretien",
    "Santé",
    "Transport",
    "Communication",
    "Loisirs et Cultures",
    "Enseignements",
    "Restaurants et Hôtels",
    "Biens et services divers",
    "Ensemble",
]
STAT45 = "Tableau A4 5: Répartition des dépenses de consommation par région et par fonction (milliards de FCFA, %)"
for line in lines_of(block("Tableau A4 5", "Tableau A4 6")):
    label = next((item for item in ["Total"] + REGIONS[:-1] if line.startswith(item + " ") or line.startswith(item + "\t")), None)
    if label is None and line.startswith("Total"):
        label = "Total"
    if not label:
        continue
    found = cells(line[len(label):])
    if len(found) != 26:
        raise SystemExit(("A45", label, len(found), found))
    for index, category in enumerate(F45):
        add(means, "A45", label, category, clean(found[index * 2]), "milliards de FCFA", STAT45, "2023")
        add(shares, "A45", label, category, clean(found[index * 2 + 1]), "%", STAT45, "2023")

STAT46 = "Tableau A4 6 : Dépenses trimestrielles des ménages par fonction de consommation selon les quintiles (milliards de FCFA, %)"
G46 = ["Moins nantis", "Quintile 2", "Quintile 3", "Quintile 4", "Plus nantis", "Ensemble"]
pending = ""
for line in lines_of(block("Tableau A4 6", "Tableau A4 7")):
    if not cells(line):
        pending = (pending + " " + line).strip()
        continue
    label_line = (pending + " " + line).strip()
    pending = ""
    label = next((item for item in sorted(F44 + ["Total"], key=len, reverse=True) if item in label_line), None)
    if not label:
        continue
    found = cells(label_line.split(label, 1)[1])
    if len(found) != 12:
        raise SystemExit(("A46", label, found, label_line))
    for index, geo in enumerate(G46):
        add(means, "A46", geo, label, clean(found[index * 2]), "milliards de FCFA", STAT46, "2023")
        add(shares, "A46", geo, label, clean(found[index * 2 + 1]), "%", STAT46, "2023")


def one(bucket, table, geo, category, year="2025"):
    found = [
        row for row in bucket
        if row["table"] == table and row["geo"] == geo and row["category"] == category and row["year"] == year
    ]
    if len(found) != 1:
        raise SystemExit((table, geo, category, year, len(found)))
    return found[0]["value"]


assert one(means, "T11", "Ensemble", "Dépenses totales") == 10276
assert one(means, "T11", "Ensemble", "Dépenses par ménage") == 3223618
assert one(means, "T11", "Ensemble", "Dépenses par tête") == 499867
assert one(means, "T11", "Ensemble", "Dépenses par équivalent adulte") == 660174
assert one(means, "T11", "Féminin", "Dépenses totales") == 902
assert one(means, "T11", "Bamako", "Dépenses par ménage") == 4748042
assert one(means, "T11", "Plus nantis", "Dépenses par tête") == 1071519
assert one(means, "T11", "Moins nantis", "Dépenses totales") == 1300
assert one(means, "T12", "Moins nantis", "Consommation totale") == 1709
assert one(means, "T12", "Ensemble", "Consommation totale") == 10276
assert one(shares, "T12", "Ensemble", "Consommation alimentaire sans autoconsommation") == 55.6
assert one(shares, "T12", "Ensemble", "Autoconsommation alimentaire") == 12.9
assert one(shares, "T12", "Moins nantis", "Autoconsommation alimentaire") == 17.3
assert one(shares, "F11", "Ensemble", "Part alimentaire") == 68.5
assert one(shares, "F11", "Ensemble", "Part non alimentaire") == 31.5
assert one(shares, "T13", "Ménaka", "Alimentation et Boissons non alcoolisées") == 85.6
assert one(shares, "T13", "Bamako", "Alimentation et Boissons non alcoolisées") == 54.9
assert one(shares, "T13", "Ensemble", "Logements, Eau, Electricité, Gaz et Autres Combustibles") == 11
assert one(shares, "T13", "Ensemble", "Restaurants et Hôtels") == 0
assert one(means, "T13", "Ensemble", "Montant") == 10275.8
assert one(means, "T13", "Kayes", "Montant") == 878.6
assert all(row["geo"] != "Taoudenni" or row["category"] != "Restaurants et Hôtels" for row in shares if row["table"] == "T13")
assert one(shares, "T14", "Non pauvre", "Alimentation et Boissons non alcoolisées") == 68.1
assert one(means, "T14", "Pauvre", "Montant total") == 2442
assert one(shares, "T15", "Supérieur", "Alimentation et Boissons non alcoolisées") == 55.4
assert one(shares, "T15", "Supérieur", "Logements, Eau, Electricité, Gaz et Autres Combustibles") == 18.3
assert one(shares, "T16", "16+ pers", "Alimentation et Boissons non alcoolisées") == 65.2
assert one(means, "T16", "1-3 pers", "Montant total") == 757
assert one(means, "T17", "Ensemble", "Riz") == 1328.4
assert one(shares, "T17", "Ensemble", "Mil") == 9.8
assert one(means, "T17", "Ensemble", "Total") == 6087.9
assert one(means, "T18", "Bamako", "Loyers") == 277848
assert one(means, "T18", "Rural", "Chaussures et réparation") == 43804
assert one(means, "P11", "Ensemble", "Dépenses totales", "2024") == 9794
assert one(shares, "P11", "Rural", "Dépenses totales") == 60.8
assert one(shares, "A31", "Kayes", "Consommation alimentaire sans l'autoconsommation") == 60.3
assert one(means, "A31", "Kayes", "Consommation totale") == 879
assert one(means, "A31", "Ensemble", "Consommation totale") == 10276
assert one(shares, "A32", "Mali", "Autoconsommation alimentaire") == 12.9
assert one(shares, "A32", "Bamako", "Loyer payé y compris les imputations") == 13.6
assert one(means, "A32", "Rural", "Consommation totale") == 6243
assert one(means, "A315", "Bamako", "Alimentation et Boissons non alcoolisées") == 1123
assert one(means, "A315", "Total", "Alimentation et Boissons non alcoolisées") == 7038
assert one(means, "A315", "Kayes", "Boissons alcoolisées, Tabac et Stupéfiants") == 0
assert one(means, "A316", "Ensemble", "Alimentation et Boissons non alcoolisées") == 7037869478335
assert one(means, "A316", "Ensemble", "Ensemble") == 10275826182645
assert one(means, "A317", "Ensemble", "Alimentation et Boissons non alcoolisées") == 7037869
assert one(means, "A318", "Ensemble", "Ensemble") == 10275826
assert one(shares, "A319", "Bamako", "Riz") == 15.3
assert one(shares, "A319", "Ensemble", "Riz") == 18.9
assert one(means, "A319", "Ensemble", "Montant") == 70378.7
assert one(means, "A41", "janvier-mars 2025 (P1)", "Alimentation et Boissons non alcoolisées") == 2053.8
assert one(shares, "A41", "janvier-mars 2025 (P1)", "Alimentation et Boissons non alcoolisées") == 75.3
assert one(means, "A41", "octobre-décembre 2025 (P4)", "Total") == 2654.2
assert one(means, "A41", "janvier-mars 2025 (P1)", "Restaurants et Hôtels") == 0
assert one(means, "A42", "Rural", "Dépenses par ménage") == 747676
assert one(means, "A43", "Urbain", "Achats", "2024") == 1000.9
assert one(shares, "A43", "Urbain", "Achats", "2024") == 89.8
assert one(means, "A44", "Urbain", "Alimentation et Boissons non alcoolisées", "2023") == 760.4
assert one(means, "A44", "Total", "Total", "2023") == 2757.7
assert one(means, "A45", "Bamako", "Alimentation et Boissons non alcoolisées", "2023") == 379.6
assert one(shares, "A45", "Bamako", "Alimentation et Boissons non alcoolisées", "2023") == 63.8
assert one(means, "A45", "Total", "Ensemble", "2023") == 2757.7
assert one(means, "A46", "Moins nantis", "Alimentation et Boissons non alcoolisées", "2023") == 217.1
assert one(shares, "A46", "Moins nantis", "Alimentation et Boissons non alcoolisées", "2023") == 78.9
assert one(means, "A46", "Ensemble", "Total", "2023") == 2757.7
assert all(row["value"] != 12940 for row in means + shares)
assert all(row["category"] != "Part cumulée" for row in shares)

for path, rows in (
    (ROOT / "ml_emop.jsonl", means),
    (ROOT / "ml_emop_share.jsonl", shares),
):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
