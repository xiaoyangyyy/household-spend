# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.instat.mg/p/epm-enquete-permanente-aupres-des-menages-2021-2022"
PDF = "https://www.instat.mg/documents/upload/main/INSTAT_Epm21-22_06-2024.pdf"
reader = PdfReader(ROOT / "_probe" / "mg_epm.pdf")
parts = []
for index in range(200, 212):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
TEXT = "".join(parts).replace("\u202f", " ").replace("\u00a0", " ")
means = []
shares = []
AMT = re.compile(r"\d{1,3}(?: \d{3}){1,2}")
PCT = re.compile(r"\d+,\d+")


def clean(token):
    number = Decimal(token.replace(" ", "").replace("%", "").replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"MG-EPM-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2021-2022",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "instat-epm",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Institut National de la Statistique (INSTAT)",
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


def amount_rows(chunk):
    pending = ""
    rows = []
    for raw in chunk.splitlines():
        line = raw.strip()
        if not line or line.startswith(("=====", "INSTAT", "RAPPORT", "MARS", "Source", "Milieu", "Tableau")):
            continue
        if re.fullmatch(r"\d{1,3}", line):
            continue
        found = AMT.findall(line)
        if len(found) != 3:
            if not found and not line.startswith(("Rural", "Urbain", "Ensemble", "Statut", "Activité", "Profession", "Secteur", "Nature", "Niveau", "Sexe", "Taille", "Age", "Situation")):
                pending = line
            else:
                pending = ""
            continue
        own = line[:line.find(found[0])].strip(" -")
        label = own if len(own) >= 3 else (pending + " " + own).strip()
        pending = ""
        if label:
            rows.append((label, [clean(token) for token in found]))
    return rows


STAT71 = "Tableau 7.1: Niveau de consommation annuelle par tête selon les caractéristiques économiques du chef de ménage et le milieu de résidence (en Ariary)"
rows71 = amount_rows(block("Tableau 7.1", "7.1.3"))
STAT72 = "Tableau 7.2: Niveau de consommation annuelle par tête selon les caractéristiques du chef de ménage et le milieu de résidence (en Ariary)"
rows72 = amount_rows(block("Tableau 7.2", "7.2 STRUCTURE"))
for table, stat, rows in (("T71", STAT71, rows71), ("T72", STAT72, rows72)):
    for label, values in rows:
        for geo, value in zip(("Rural", "Urbain", "Ensemble"), values):
            add(means, table, f"{geo}, {label}", "Niveau de consommation annuelle par tête", value, "Ariary", stat)


def percent_rows(chunk):
    rows = []
    for raw in chunk.splitlines():
        line = raw.strip()
        found = PCT.findall(line)
        if len(found) != 3 or "%" not in line:
            continue
        label = line[:line.find(found[0])].strip()
        if label and not label.startswith("Milieu"):
            rows.append((label, [clean(token) for token in found]))
    return rows


STAT73 = "Tableau 7.3: Part de l’alimentation selon la région et le milieu de résidence"
rows73 = percent_rows(block("Tableau 7.3", "7.2.3"))
STAT74 = "Tableau 7.4: Part de l’alimentation dans la consommation selon les caractéristiques économiques du chef de ménage"
rows74 = percent_rows(block("Tableau 7.4", "7.2.4"))
for table, stat, rows in (("T73", STAT73, rows73), ("T74", STAT74, rows74)):
    for label, values in rows:
        for geo, value in zip(("Rural", "Urbain", "Ensemble"), values):
            add(shares, table, f"{geo}, {label}", "Part de l’alimentation", value, "%", stat)

G73 = [
    "Produits alimentaires et boissons non alcoolisées",
    "Habillement et chaussures",
    "Logement, eau, électricité, gaz et autres combustibles",
    "Ameublement, équipement ménager et entretien",
    "Santé",
    "Transport",
    "Communication",
    "Loisirs et culture",
    "Enseignement, éducation",
    "Hôtellerie, café, restauration",
    "Autres biens et services",
    "Coûts d'usage des biens durables",
]
chart = block("Produits alimentaires et", "===== PAGE 212 =====")
found = re.findall(r"\d+,\d+%", chart)
if len(found) != 12:
    raise SystemExit(("G73", found))
stat73g = "Graphique 7.3: Structure de la consommation des ménages moyens à Madagascar"
for label, token in zip(G73, found):
    add(shares, "G73", "Madagascar", label, clean(token), "%", stat73g)
if abs(sum(clean(token) for token in found) - 100) > 0.2:
    raise SystemExit(found)

STAT74G = "Graphique 7.4: Part de certains aliments dans la consommation alimentaire"
food74 = [
    ("Plus pauvre", "49,20", "5,90"),
    ("Pauvre", "49,10", "7,80"),
    ("Moyen", "42,80", "10,80"),
    ("Riche", "33,20", "13,30"),
    ("Plus riche", "19,40", "16,60"),
]
for geo, rice, meat in food74:
    if f"{rice}%{meat}%".replace(" ", "") not in TEXT.replace(" ", ""):
        raise SystemExit(geo)
    add(shares, "G74", geo, "Riz", clean(rice), "%", STAT74G)
    add(shares, "G74", geo, "Viande et poisson", clean(meat), "%", STAT74G)

if "34,0%" not in TEXT or "16,1%" not in TEXT:
    raise SystemExit("provinces")
add(shares, "P72", "Antananarivo", "part de la consommation totale", clean("34,0"), "%", "7.2.1 Analyse de l’inégalité spatiale de la consommation")
add(shares, "P72", "Toamasina", "part de la consommation totale", clean("16,1"), "%", "7.2.1 Analyse de l’inégalité spatiale de la consommation")
add(shares, "P72", "Toliara", "part de la consommation totale", 11, "%", "7.2.1 Analyse de l’inégalité spatiale de la consommation")


def one(bucket, table, geo, category):
    found = [row for row in bucket if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if len(found) != 1:
        raise SystemExit((table, geo, category, len(found)))
    return found[0]["value"]


assert one(means, "T71", "Ensemble, Ensemble", "Niveau de consommation annuelle par tête") == 1374484
assert one(means, "T71", "Rural, Ensemble", "Niveau de consommation annuelle par tête") == 1203717
assert one(means, "T71", "Urbain, Ensemble", "Niveau de consommation annuelle par tête") == 2034365
assert one(means, "T71", "Ensemble, Agriculture", "Niveau de consommation annuelle par tête") == 1112546
assert one(means, "T71", "Ensemble, Directeurs, cadres, professions intellectuelles et scientifiques", "Niveau de consommation annuelle par tête") == 2285523
assert one(means, "T72", "Ensemble, Universitaire", "Niveau de consommation annuelle par tête") == 3129591
assert one(means, "T72", "Ensemble, Femme", "Niveau de consommation annuelle par tête") == 1453667
assert one(means, "T72", "Ensemble, Aucun", "Niveau de consommation annuelle par tête") == 856488
assert one(shares, "T73", "Ensemble, Ensemble", "Part de l’alimentation") == 65.8
assert one(shares, "T73", "Rural, Ensemble", "Part de l’alimentation") == 68.5
assert one(shares, "T73", "Urbain, Ensemble", "Part de l’alimentation") == 59.2
assert one(shares, "T73", "Ensemble, Analamanga", "Part de l’alimentation") == 59.5
assert one(shares, "T73", "Ensemble, Androy", "Part de l’alimentation") == 68.6
assert one(shares, "T74", "Ensemble, Directeurs, cadres, professions intellectuelles et scientifiques", "Part de l’alimentation") == 56.4
assert one(shares, "G73", "Madagascar", "Produits alimentaires et boissons non alcoolisées") == 65.8
assert one(shares, "G73", "Madagascar", "Logement, eau, électricité, gaz et autres combustibles") == 17
assert one(shares, "G73", "Madagascar", "Hôtellerie, café, restauration") == 0
assert one(shares, "G74", "Plus pauvre", "Riz") == 49.2
assert one(shares, "G74", "Plus riche", "Viande et poisson") == 16.6
assert one(shares, "P72", "Antananarivo", "part de la consommation totale") == 34
assert all(row["value"] != 1453000 for row in means)
assert all("Exploitation minière" not in row["geo"] for row in means)
assert len(rows71) == 26 and len(rows72) == 23 and len(rows73) == 24 and len(rows74) == 8

for path, rows in (
    (ROOT / "mg_epm.jsonl", means),
    (ROOT / "mg_epm_share.jsonl", shares),
):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), "t71", len(rows71), "t72", len(rows72), flush=True)
