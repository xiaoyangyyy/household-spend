# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.stat-guinee.org/images/Documents/Publications/INS/rapports_enquetes/INS_Rapport_Final_EHCVM%20GUINEE_01_03_2021.pdf"
PAGE = "https://www.stat-guinee.org/index.php/publications-ins/rapports-d-enquetes"
reader = PdfReader(ROOT / "_probe" / "gn_ehcvm.pdf")
parts = []
for index in list(range(196, 201)) + list(range(214, 217)) + list(range(336, 341)):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
TEXT = "".join(parts).replace("\u202f", " ").replace("\u00a0", " ")
NUM = re.compile(r"\d{1,3}(?: \d{3}){1,2}(?! \d)|\d{5,7}")
means = []


def clean(token):
    number = Decimal(token.replace(" ", ""))
    return int(number)


def add(table, geo, category, value, statistic):
    means.append({
        "id": f"GN-EHCVM-{table}-{len([row for row in means if row['table'] == table]) + 1}",
        "geo": geo,
        "year": "2018/2019",
        "category": category,
        "value": value,
        "unit": "GNF",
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


def rows(chunk, count):
    found = []
    section = ""
    for raw in chunk.splitlines():
        line = raw.strip()
        if not line or line.startswith(("=====", "Tableau", "Ménage", "Moyenne", "Médiane", "Dépense", "inscription", "fournitures", "autres")):
            continue
        nums = NUM.findall(line)
        if len(nums) != count:
            if line.startswith(("Région", "Milieu", "Zone", "Sexe", "Quintile", "Taille", "Type", "Niveau")):
                section = line
            continue
        label = line[:line.find(nums[0])].strip(" :")
        if not label:
            continue
        geo = f"{section}, {label}" if section else label
        found.append((geo, [clean(token) for token in nums]))
    return found


def write(table, statistic, found, categories):
    for label, values in found:
        for category, value in zip(categories, values):
            add(table, label, category, value, statistic)


HH = ["Dépense moyenne des ménages", "Dépense médiane des ménages", "Dépense moyenne par tête", "Dépense médiane par tête"]
HH2 = ["Dépense moyenne des ménages", "Dépense médiane des ménages"]
RENT = ["Dépense loyer moyenne", "Dépense loyer médiane", "Dépense globale moyenne", "Dépense globale médiane"]
EDU = [
    "inscription et scolarisation", "cotisation", "fournitures scolaires", "autres matériels",
    "uniformes", "restauration", "transport", "autres (répétition, etc.)",
]
SAN = [
    "Consultation de médecin généraliste", "Consultation de médecin spécialiste",
    "Consultation de dentiste", "Consultation du guérisseur", "Examens médicaux",
    "Médicaments hors hospitalisation", "Hospitalisation",
]

write("T630", "Tableau 6.30 : Dépenses moyenne et médiane annuelles (GNF) en éducation des ménages et des individus", rows(block("Tableau 6.30", "6.8.3"), 4), HH)
write("T631", "Tableau 6.31 : Dépenses moyenne et médiane des ménages annuelles (GNF) en éducation par taille du ménage", rows(block("1 pers*", "Cette tendance"), 2), HH2)
write("T632", "Tableau 6.32 : Dépenses moyenne et médiane annuelles (GNF) en éducation des ménages et des individus par quintile de bien-être économique et sexe", rows(block("Quintile", "===== PAGE 199 ====="), 4), HH)
write("T634", "Tableau 6.34: Dépenses moyenne et médiane annuelles (GNF) en éducation des individus", rows(block("Tableau 6.34", "CHAPITRE 7"), 8), EDU)
write("T719", "Tableau 7.19 : Dépenses moyenne et médiane annuelle en santé (GNF) par ménage et tête", rows(block("Tableau 7.19", "Tableau 7.20a"), 4), HH)
write("T720A", "Tableau 7.20a : Dépenses moyenne et médiane annuelle en santé (GNF) par ménage et tête par sexe, niveau d’instruction et quintile", rows(block("Tableau 7.20a", "===== PAGE 216 ====="), 4), HH)
write("T720B", "Tableau 7.20b : Dépense moyenne (GNF) annuelle en santé par tête selon les postes de dépenses", rows(block("Tableau 7.20b", "7.9.2"), 7), SAN)
write("T721", "Tableau 7.21 : Dépense moyenne (GNF) annuelle par ménage en santé selon la taille des ménages", rows(block("Tableau 7.21", "===== PAGE 217 ====="), 2), HH2)
write("T1141", "Tableau 11.41 : Dépenses annuelle moyenne et médiane (GNF) des ménages en loyer", rows(block("Dépense loyer", "Tableau 11.41"), 4), RENT)
write("T1142", "Tableau 11.42", rows(block("Tableau 11.42", "On remarque qu’à l’exception"), 4), RENT)
write("T1143", "Tableau 11.43 : Dépenses annuelle moyenne et médiane (GNF) de location et de logement", rows(block("Niveau d'instruction du CM", "11.12 Dépenses spécifiques"), 4), RENT)


def one(table, geo, category):
    found = [row for row in means if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if len(found) != 1:
        raise SystemExit((table, geo, category, len(found), found[:3]))
    return found[0]["value"]


assert one("T630", "Total", "Dépense moyenne des ménages") == 861654
assert one("T630", "Région administrative, Conakry", "Dépense moyenne des ménages") == 1973301
assert one("T630", "Région administrative, Labé", "Dépense moyenne par tête") == 202321
assert one("T631", "11 pers ou plus", "Dépense moyenne des ménages") == 1425306
assert one("T632", "Quintile, 5e quintile", "Dépense moyenne des ménages") == 1390037
assert one("T632", "Quintile, 1er quintile", "Dépense moyenne par tête") == 155236
assert one("T634", "Total", "transport") == 566573
assert one("T634", "Région administrative, Conakry", "inscription et scolarisation") == 496684
assert one("T634", "Type d'établissement, Communautaire", "transport") == 1163772
assert one("T719", "Ensemble", "Dépense moyenne des ménages") == 1210925
assert one("T719", "Région administrative, Labé", "Dépense moyenne des ménages") == 736998
assert one("T720B", "Ensemble", "Hospitalisation") == 276883
assert one("T720B", "Région administrative, Mamou", "Hospitalisation") == 414801
assert one("T721", "Taille du ménage, 1 pers*", "Dépense moyenne des ménages") == 375780
assert one("T1141", "Ensemble", "Dépense loyer médiane") == 1566344
assert one("T1141", "Région administrative, Conakry", "Dépense globale moyenne") == 3047399
assert one("T1142", "Type de logement, villa, immeuble", "Dépense loyer moyenne") == 12332251
assert one("T1143", "Quintile, Très riche", "Dépense loyer moyenne") == 2202550
assert all(row["value"] not in {1258923, 395917, 284516} for row in means)

path = ROOT / "gn_ehcvm.jsonl"
with path.open("a", encoding="utf-8", newline="\n") as handle:
    for row in means:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("added", len(means), flush=True)
