# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.insd.bf/fr/statistiques-sociales/statistiques-sur-les-conditions-de-vie-des-menages"
PDF = "https://www.insd.bf/sites/default/files/2024-10/EHCVM%202021_Agregat_consommation.pdf"
reader = PdfReader(ROOT / "_probe" / "bf_agregat.pdf")
means = []
shares = []

T21 = {
    "Boucle du Mouhoun", "Cascades", "Centre", "Centres-Est", "Centre-Ouest",
    "Centre-Nord", "Centre-Sud", "Est", "Hauts-Bassins", "Nord", "Plateau-Central",
    "Sahel", "Sud-Ouest", "Urbain", "Rural", "National",
}
T23 = (T21 - {"Centres-Est"}) | {"Centre-Est"}
HEAD = {
    "Masculin", "Féminin", "Aucun", "Primaire",
    "Post-primaire/Enseignement général", "Post-primaire /Enseignement technique",
    "Secondaire général", "Secondaire technique", "Post-secondaire", "Supérieur",
    "Cadre supérieur", "Cadre moyen/Agent de maitrise", "Ouvrier/employé qualifié",
    "Ouvrier/employé non qualifié", "Manœuvre, aide-ménagère", "Manœuvre aide-ménagère",
    "Stagiaire ou Apprenti rémunéré", "Stagiaire ou Apprenti non rémunéré",
    "Travailleur Familial", "Travailleur pour propre compte", "Patron", "Sans emploi",
    "Total",
}
DECILE = {f"Décile {i}" for i in range(1, 11)} | {"Total"}
YEARS = {"1994", "1998", "2003", "2009", "2018", "2021"}
SKIP_LABEL = {
    "Région", "Région de résidence", "Milieu de résidence", "Sexe",
    "Niveau d'instruction", "Catégorie socioprofessionnelle", "Décile", "Année",
}


def clean(token):
    number = Decimal(token.replace(" ", "").replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic, year="2021"):
    bucket.append({
        "id": f"BF-EHCVM-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "insd-ehcvm",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Institut National de la Statistique et de la Démographie",
        "text_language": "fr",
    })


def clusters(page):
    chunks = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text and text.strip() and tm[5] > 55:
            chunks.append((tm[5], tm[4], text.strip()))

    page.extract_text(visitor_text=visitor)
    chunks.sort(key=lambda item: -item[0])
    groups = []
    for y, x, text in chunks:
        if not groups or groups[-1][0] - y > 3:
            groups.append([y, [(x, text)]])
        else:
            groups[-1][1].append((x, text))
    return groups


def join_label(parts):
    label = ""
    for text in parts:
        if text == "-":
            label += "-"
        elif not label or label.endswith("-"):
            label += text
        else:
            label += " " + text
    return re.sub(r"\s+", " ", label).strip()


def pieces(parts):
    labels = []
    numbers = []
    for x, text in sorted(parts, key=lambda item: item[0]):
        if text in YEARS and x < 100:
            labels.append(text)
        elif re.fullmatch(r"\d[\d ]*", text) or re.fullmatch(r"\d+,\d+", text):
            numbers.append((x, text))
        else:
            labels.append(text)
    return join_label(labels), numbers


def joined_amount(numbers):
    return clean("".join(numbers))


STAT = {
    "T21": "Tableau 2. 1 volume des dépenses totales annuelles de consommation des ménages en 2021",
    "T22": "Tableau 2. 2 dépenses annuelles de consommation des ménages selon le sexe, le niveau d’instruction et la catégorie socioprofessionnelle du chef de ménages en 2021",
    "T23": "Tableau 2. 3 dépenses moyenne annuelle par ménage et par tête au Burkina Faso en 2021",
    "T24": "Tableau 2. 4 dépenses moyennes annuelles de consommation par ménage et par tête selon le sexe, le niveau d’instruction et la catégorie socioprofessionnelle du chef de ménages en 2021",
    "T26": "Tableau 2. 6 dépense annuelle de consommation des ménages selon les déciles en 2021",
    "ANX": "Annexe xxx : valeurs non comparables des dépenses moyennes annuelles par ménage et par tête de 1994 à 2021",
}
CAT_TOTAL = "Dépense totale annuelle des ménage"
CAT_HOUSE = "Dépense moyenne annuelle par ménage"
CAT_HEAD = "Dépense moyenne annuelle par tête"
CAT_SHARE = "Contribution à la dépense totale"
mode = None
pending = ""


def take(label, numbers):
    global pending
    if label in SKIP_LABEL or label.startswith((
        "Dépense", "Contribution", "Désagrégation", "% dans", "Graphique", "Source",
    )):
        pending = ""
        return None
    if not numbers:
        if label.endswith("Enseignement") or label.endswith(" non"):
            pending = label
        else:
            pending = ""
        return None
    if pending:
        label = (pending + " " + label).strip()
        pending = ""
    if mode == "T21" and label in T21:
        amounts = [text for _, text in numbers if "," not in text]
        commas = [text for _, text in numbers if "," in text]
        if len(commas) != 1 or not amounts:
            raise SystemExit(("T21", label, numbers))
        return ("amount-share", label, joined_amount(amounts), clean(commas[0]))
    if mode == "T22" and label in HEAD:
        amounts = [text for _, text in numbers if "," not in text]
        commas = [text for x, text in sorted(numbers) if "," in text]
        if len(commas) != 2 or not amounts:
            raise SystemExit(("T22", label, numbers))
        return ("amount-share", label, joined_amount(amounts), clean(commas[0]))
    if mode in {"T23", "T24", "ANX"} and label in (T23 if mode == "T23" else HEAD if mode == "T24" else YEARS):
        left = [text for x, text in numbers if x < 400]
        right = [text for x, text in numbers if x >= 400]
        if not left or not right:
            raise SystemExit((mode, label, numbers))
        return ("two", label, joined_amount(left), joined_amount(right))
    if mode == "T26" and label in DECILE:
        left = [text for x, text in numbers if x < 270]
        mid = [text for x, text in numbers if 270 <= x < 420]
        right = [text for x, text in numbers if x >= 420]
        if not left or not mid or not right:
            raise SystemExit(("T26", label, numbers))
        return ("three", label, joined_amount(left), joined_amount(mid), joined_amount(right))
    return None


def consume(page):
    global mode, pending
    grouped = clusters(page)
    index = 0
    while index < len(grouped):
        _, parts = grouped[index]
        raw = " ".join(text for _, text in sorted(parts))
        match = re.search(r"Tableau 2\.\s*(\d)", raw)
        if match:
            mode = {"1": "T21", "2": "T22", "3": "T23", "4": "T24", "5": None, "6": "T26"}[match.group(1)]
            pending = ""
            index += 1
            continue
        if "ANNEXES" in raw or "Annexe xxx" in raw:
            mode = "ANX"
            pending = ""
            index += 1
            continue
        label, numbers = pieces(parts)
        if index + 1 < len(grouped) and numbers:
            next_label, next_numbers = pieces(grouped[index + 1][1])
            if next_label in {"général", "technique", "rémunéré"} and not next_numbers:
                label = (label + " " + next_label).strip()
                index += 1
        got = take(label, numbers)
        if got and got[0] == "amount-share":
            _, geo, amount, share = got
            add(means, mode, geo, CAT_TOTAL, amount, "FCFA", STAT[mode])
            add(shares, mode, geo, CAT_SHARE, share, "%", STAT[mode])
        elif got and got[0] == "two":
            _, geo, household, head = got
            year = geo if mode == "ANX" else "2021"
            geo_name = "National" if mode == "ANX" else geo
            house_cat = CAT_HOUSE if mode != "ANX" else "Dépense moyenne annuelle par ménage"
            head_cat = CAT_HEAD if mode != "ANX" else "Dépense de consommation moyenne annuelle par tête"
            add(means, mode, geo_name, house_cat, household, "FCFA", STAT[mode], year)
            add(means, mode, geo_name, head_cat, head, "FCFA", STAT[mode], year)
        elif got and got[0] == "three":
            _, geo, total, household, head = got
            add(means, mode, geo, "Dépense annuelle des ménages", total, "FCFA", STAT[mode])
            add(means, mode, geo, CAT_HOUSE, household, "FCFA", STAT[mode])
            add(means, mode, geo, CAT_HEAD, head, "FCFA", STAT[mode])
        index += 1


for page_index in (24, 25, 26, 27, 28, 29, 34):
    consume(reader.pages[page_index])

page25 = reader.pages[24].extract_text() or ""
if not re.search(r"2018, ces dépenses sont estimées à 6621,80 milliards FCFA", page25):
    raise SystemExit("missing 2018 total")
add(
    means, "P18", "Burkina Faso",
    "dépenses totales annuelles de consommation des ménages",
    clean("6621,80"), "milliards FCFA",
    "2.1.1 Dépenses totales annuelles de consommation des ménages", "2018",
)
sentence = re.search(
    r"50,5%\s+pour\s+les ménages en milieu urbain et 49,5%\s+pour ceux du milieu rural",
    page25,
)
if not sentence:
    raise SystemExit("missing 2018 shares")
stat18 = "2.1.1 Dépenses totales annuelles de consommation des ménages"
add(shares, "P18", "milieu urbain", CAT_SHARE, clean("50,5"), "%", stat18, "2018")
add(shares, "P18", "milieu rural", CAT_SHARE, clean("49,5"), "%", stat18, "2018")

page30 = reader.pages[29].extract_text() or ""
named = (
    ("biens alimentaires", r"investi\s+4\s*3,5\s*%"),
    ("santé", r"santé\s*\(\s*4\s*,\s*6\s*%\)"),
    ("éducation", r"éducation\s*\(\s*1,5\s*%\)"),
    ("biens durables", r"investi\s+6,1\s*%[\s\S]{0,80}biens durables"),
)
stat_structure = "2.2.4 La structure des dépenses"
for category, pattern in named:
    if not re.search(pattern, page30):
        raise SystemExit(category)
values = {"biens alimentaires": "43,5", "santé": "4,6", "éducation": "1,5", "biens durables": "6,1"}
for category, token in values.items():
    add(shares, "STR", "Burkina Faso", category, clean(token), "%", stat_structure)

def one(bucket, table, geo, category, year="2021"):
    found = [
        row for row in bucket
        if row["table"] == table and row["geo"] == geo and row["category"] == category and row["year"] == year
    ]
    if len(found) != 1:
        raise SystemExit((table, geo, category, year, found))
    return found[0]["value"]

assert one(means, "T21", "Centre", CAT_TOTAL) == 2406876591572
assert one(shares, "T21", "Centre", CAT_SHARE) == 29.6
assert one(means, "T21", "National", CAT_TOTAL) == 8142005399019
assert one(shares, "T21", "National", CAT_SHARE) == 100
assert one(means, "T21", "Centres-Est", CAT_TOTAL) == 682908600317
assert one(shares, "T21", "Rural", CAT_SHARE) == 57.1
assert one(means, "T22", "Féminin", CAT_TOTAL) == 780410053408
assert one(shares, "T22", "Féminin", CAT_SHARE) == 9.6
assert one(means, "T22", "Travailleur Familial", CAT_TOTAL) == 2454732210
assert one(shares, "T22", "Travailleur Familial", CAT_SHARE) == 0
assert one(means, "T22", "Total", CAT_TOTAL) == 8142005399019
assert one(means, "T22", "Post-primaire/Enseignement général", CAT_TOTAL) == 780313271707
assert one(means, "T22", "Ouvrier/employé non qualifié", CAT_TOTAL) == 455009996080
assert one(means, "T22", "Masculin", CAT_TOTAL) + one(means, "T22", "Féminin", CAT_TOTAL) == 8142005399019
assert one(means, "T23", "Centre", CAT_HOUSE) == 4227012
assert one(means, "T23", "Centre", CAT_HEAD) == 725444
assert one(means, "T23", "Sahel", CAT_HOUSE) == 1553981
assert one(means, "T23", "National", CAT_HEAD) == 383648
assert one(means, "T24", "Supérieur", CAT_HOUSE) == 6105102
assert one(means, "T24", "Cadre supérieur", CAT_HEAD) == 2001704
assert one(means, "T24", "Total", CAT_HOUSE) == 2518394
assert one(means, "T24", "Manœuvre aide-ménagère", CAT_HOUSE) == 2003610
assert "Manœuvre, aide-ménagère" not in {row["geo"] for row in means if row["table"] == "T24"}
assert "Manœuvre aide-ménagère" not in {row["geo"] for row in means if row["table"] == "T22"}
assert one(means, "T26", "Décile 1", "Dépense annuelle des ménages") == 209401531283
assert one(means, "T26", "Décile 1", CAT_HOUSE) == 647361
assert one(means, "T26", "Décile 1", CAT_HEAD) == 159541
assert one(means, "T26", "Décile 10", CAT_HEAD) == 805122
assert one(means, "T26", "Total", "Dépense annuelle des ménages") == 8142005399019
assert one(means, "ANX", "National", CAT_HOUSE, "1994") == 532045
assert one(means, "ANX", "National", "Dépense de consommation moyenne annuelle par tête", "2003") == 135244
assert one(means, "ANX", "National", CAT_HOUSE, "2018") == 2055833
assert one(means, "ANX", "National", "Dépense de consommation moyenne annuelle par tête", "2018") == 425460
assert one(means, "ANX", "National", CAT_HOUSE, "2021") == 2518394
assert one(means, "P18", "Burkina Faso", "dépenses totales annuelles de consommation des ménages", "2018") == 6621.8
assert one(shares, "P18", "milieu urbain", CAT_SHARE, "2018") == 50.5
assert one(shares, "STR", "Burkina Faso", "biens alimentaires") == 43.5
assert one(shares, "STR", "Burkina Faso", "santé") == 4.6
assert one(shares, "STR", "Burkina Faso", "éducation") == 1.5
assert one(shares, "STR", "Burkina Faso", "biens durables") == 6.1
assert all(row["value"] not in {85.6, 70.5, 80.8, 14.2, 0.39, 0.3, 0.4} for row in shares)
assert [row["table"] for row in means].count("T21") == 16
assert [row["table"] for row in means].count("T22") == 22
assert [row["table"] for row in means].count("T23") == 32
assert [row["table"] for row in means].count("T24") == 44
assert [row["table"] for row in means].count("T26") == 33
assert [row["table"] for row in means].count("ANX") == 12
assert len(means) == 160
assert len(shares) == 44

for path, rows in (
    (ROOT / "bf_ehcvm.jsonl", means),
    (ROOT / "bf_ehcvm_share.jsonl", shares),
):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
