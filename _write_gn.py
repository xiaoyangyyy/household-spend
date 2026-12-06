# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.stat-guinee.org/index.php/publications-ins/rapports-d-enquetes"
PDF = "https://www.stat-guinee.org/images/Documents/Publications/INS/rapports_enquetes/INS_Rapport_Final_EHCVM%20GUINEE_01_03_2021.pdf"
reader = PdfReader(ROOT / "_probe" / "gn_ehcvm.pdf")
parts = []
for index in range(96, 132):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
TEXT = "".join(parts).replace("\u202f", " ").replace("\u00a0", " ")
TEXT = re.sub(r"Nzérékor\s*é", "Nzérékoré", TEXT)
means = []
shares = []
YEAR = "2018/2019"
AMT = re.compile(
    r"(?P<tot>\d{1,3}(?: \d{3})*,\d+|\d+,\d+|\d{1,3}(?: \d{3})+)"
    r"\s+(?P<mh>\d{1,3}(?: \d{3}){1,2})"
    r"\s+(?P<medh>\d{1,3}(?: \d{3}){1,2})"
    r"\s+(?P<mp>\d{1,3}(?: \d{3}){1,2})"
    r"\s+(?P<medp>\d{1,3}(?: \d{3}){1,2})"
    r"(?:\s+(?P<share>\d+,\d+))?"
    r"(?:\s+(?P<pop>\d+,\d+))?"
)
POST = re.compile(
    r"(?P<tot>\d{1,3}(?: \d{3})*,\d+|\d+,\d+)"
    r"\s+(?P<share>\d+,\d+)"
    r"\s+(?P<mean>\d{1,3}(?: \d{3}){1,2})"
    r"\s+(?P<med>\d{1,3}(?: \d{3}){1,2})"
)
GEOS9 = ["Ensemble", "Boké", "Conakry", "Faranah", "Kankan", "Kindia", "Labé", "Mamou", "Nzérékoré"]
GEOS5 = ["Ensemble", "Urbain", "Capitale", "Autres urbains", "Rural"]
GEOS8 = ["Ensemble", "1er quintile", "2e quintile", "3e quintile", "4e quintile", "5e quintile", "Masculin", "Féminin"]


def clean(token):
    number = Decimal(str(token).replace(" ", "").replace("%", "").replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"GN-EHCVM-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": YEAR,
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


def amount_rows(chunk):
    rows = []
    pending = ""
    for raw in chunk.splitlines():
        line = " ".join(raw.split())
        if "8 085 34 8" in line:
            continue
        if not line or line.startswith(("=====", "Dépense", "Totale", "Tableau", "Proportion", "pop")):
            pending = ""
            continue
        match = AMT.search(line)
        if not match:
            pending = line
            continue
        own = line[:match.start()].strip(" :")
        label = own if len(own) >= 3 else pending
        pending = ""
        if label and not label.startswith(("Dépense", "Totale", "Tableau")):
            rows.append((label, match.groupdict()))
    return rows


def write_amounts(table, statistic, rows):
    fields = (
        ("tot", "Dépense totale", "Milliard GNF"),
        ("mh", "Dépense moyenne des ménages", "GNF"),
        ("medh", "Dépense médiane des ménages", "GNF"),
        ("mp", "Dépense moyenne par tête", "GNF"),
        ("medp", "Dépense médiane par tête", "GNF"),
        ("share", "Part de la dépense totale", "%"),
    )
    for label, groups in rows:
        for key, category, unit in fields:
            if groups.get(key):
                bucket = shares if unit == "%" else means
                add(bucket, table, label, category, clean(groups[key]), unit, statistic)


write_amounts("T41", "Tableau 4.1 : Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête par région administrative", amount_rows(block("Tableau 4.1", "Region naturelle")))
write_amounts("T42", "Tableau 4.2 : Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête par région naturelle", amount_rows(block("Tableau 4.2", "Milieu de residence")))
def around(anchor, end, before):
    i = TEXT.find(anchor)
    if i < 0:
        raise SystemExit(anchor)
    j = TEXT.find(end, i)
    if j < 0:
        raise SystemExit(end)
    return TEXT[max(0, i - before):j]


write_amounts("T43", "Tableau 4.3 : Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête milieu de résidence", amount_rows(around("Urbain 33181,7", "4.1.2", 700)))
write_amounts("T44", "Tableau 4.4 : Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête par quintile du bien-être économique du ménage", amount_rows(around("1er quintile 6702,4", "4.1.3", 500)))
write_amounts("T45", "Tableau 4.5 : Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête par sexe du chef de ménage", amount_rows(block("Masculin 61144,9", "4.1.4")))
write_amounts("T46", "Tableau 4.6 : Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête par catégorie socioprofessionnelle du chef de ménage", amount_rows(block("Tableau 4.6", "Secteur institutionnel")))
write_amounts("T47", "Tableau 4.7: Dépense annuelle totale, moyenne et médiane (GNF) des ménages et par tête par secteur institutionnel de l’entreprise du chef de ménage", amount_rows(block("Tableau 4.7", "4.2 Niveau")))

STAT23 = "Tableau 4.23 : Part (%) de la Dépense totale selon les postes de consommation"
for raw in block("Tableau 4.23", "Caractéristiques géographiques").splitlines():
    line = " ".join(raw.split())
    if "8 085 34 8" in line:
        add(means, "T423", "Guinée", "Achat", clean("22 918,5"), "Milliard GNF", STAT23)
        add(shares, "T423", "Guinée", "Achat", clean("31,6"), "%", STAT23)
        add(means, "T423", "Guinée", "Achat", clean("9 432 784"), "GNF", STAT23)
        continue
    match = POST.search(line)
    if not match:
        continue
    label = line[:match.start()].strip()
    if not label or label in {"Ensemble", "Alimentaire", "Non alimentaire"}:
        if label != "Ensemble":
            continue
    groups = match.groupdict()
    add(means, "T423", "Guinée", label, clean(groups["tot"]), "Milliard GNF", STAT23)
    add(shares, "T423", "Guinée", label, clean(groups["share"]), "%", STAT23)
    add(means, "T423", "Guinée", label, clean(groups["mean"]), "GNF", STAT23)
    add(means, "T423", "Guinée", label, clean(groups["med"]), "GNF", STAT23)


def share_rows(chunk, count, decimal):
    number = r"\d+,\d+" if decimal == "," else r"\d+\.\d+"
    token = number + r"|\d+"
    rows = []
    pending = ""
    for raw in chunk.splitlines():
        line = " ".join(raw.split())
        if not line or line.startswith(("=====", "Tableau", "Source", "Milieu", "Quintile", "Rubriques", "Région")):
            continue
        found = re.findall(token, line)
        if len(found) != count:
            if not found and len(line) < 40:
                pending = line
            continue
        own = line[:line.find(found[0])].strip()
        label = own if len(own) >= 3 else (pending + " " + own).strip()
        pending = ""
        if label:
            rows.append((label, [clean(item) for item in found]))
    return rows


def write_shares(table, statistic, rows, geos, unit="%"):
    for label, values in rows:
        kind = "Milliard GNF" if label.startswith("Total") else unit
        for geo, value in zip(geos, values):
            bucket = means if kind != "%" else shares
            add(bucket, table, geo, label, value, kind, statistic)


STAT24 = "Tableau 4.24 Part (%) de la Dépense totale selon la région administrative"
write_shares("T424", STAT24, share_rows(block("Tableau 4.24", "En ce qui concerne la dépense en éducation"), 9, ","), GEOS9)
STAT25 = "Tableau 4.25   Part (%) de la Dépense totale selon le milieu de résidence"
write_shares("T425", STAT25, share_rows(block("Tableau 4.25", "légèrement élevée"), 3, "."), ["Urbain", "Rural", "Autres urbains"])
STAT26 = "Tableau 4.26 : Part (%) de la Dépense totale selon le quintile de bien être du chef de ménage"
write_shares("T426", STAT26, share_rows(block("Tableau 4.26", "Les parts des dépenses"), 5, "."), ["1er quintile", "2e quintile", "3e quintile", "4e quintile", "5e quintile"])
STAT45 = "Tableau 4.45 : Part (%) des postes de consommation non alimentaires par région administrative, région naturelle"
write_shares("T445", STAT45, share_rows(block("Tableau 4.45", "Milieu de résidence"), 9, ","), GEOS9)
STAT46 = "Tableau 4.46 : Part (%) des postes de consommation non alimentaires par milieu de résidence"
write_shares("T446", STAT46, share_rows(block("Tableau 4.46", "3.5.2"), 5, ","), GEOS5)
STAT47 = "Tableau 4.47 : Part (%) des postes de consommation non alimentaires par sexe, quintile, niveau d’instruction du chef de ménage"
write_shares("T447", STAT47, share_rows(block("Tableau 4.47", "CHAPITRE 5"), 8, ","), GEOS8)


def one(bucket, table, geo, category, unit):
    found = [
        row for row in bucket
        if row["table"] == table and row["geo"] == geo and row["category"] == category and row["unit"] == unit
    ]
    if len(found) != 1:
        raise SystemExit((table, geo, category, unit, [(row["value"], row["unit"]) for row in found]))
    return found[0]["value"]


assert one(means, "T41", "Ensemble", "Dépense totale", "Milliard GNF") == 73431.8
assert one(means, "T41", "Conakry", "Dépense moyenne des ménages", "GNF") == 41342802
assert one(means, "T41", "Nzérékoré", "Dépense totale", "Milliard GNF") == 10367.7
assert one(shares, "T41", "Conakry", "Part de la dépense totale", "%") == 22.4
assert one(means, "T42", "Haute Guinée", "Dépense moyenne des ménages", "GNF") == 31993186
assert one(means, "T43", "Rural", "Dépense moyenne des ménages", "GNF") == 25622726
assert one(shares, "T43", "Rural", "Part de la dépense totale", "%") == 54.8
assert one(means, "T44", "1er quintile", "Dépense moyenne par tête", "GNF") == 2780840
assert one(means, "T44", "5e quintile", "Dépense moyenne des ménages", "GNF") == 40637386
assert one(means, "T45", "Féminin", "Dépense médiane des ménages", "GNF") == 19888352
assert one(means, "T46", "Cadre supérieur", "Dépense moyenne des ménages", "GNF") == 49879637
assert one(shares, "T46", "Ensemble", "Part de la dépense totale", "%") == 93.1
assert one(means, "T47", "Ensemble", "Dépense totale", "Milliard GNF") == 73432
assert one(means, "T47", "Organisme international /Ambassade", "Dépense moyenne des ménages", "GNF") == 75752050
assert one(shares, "T423", "Guinée", "Alimentaire total", "%") == 56.9
assert one(means, "T423", "Guinée", "Achat", "Milliard GNF") == 22918.5
assert one(shares, "T423", "Guinée", "Non alimentaire total", "%") == 43.1
assert one(shares, "T424", "Labé", "Alimentaire", "%") == 64
assert one(shares, "T424", "Conakry", "Alimentaire", "%") == 50.5
assert one(shares, "T424", "Labé", "Boissons alcoolisées", "%") == 0
assert one(shares, "T425", "Rural", "Alimentaire", "%") == 59.4
assert one(shares, "T426", "5e quintile", "Repas hors ménage", "%") == 20.1
assert one(means, "T445", "Ensemble", "Total (Milliard)", "Milliard GNF") == 31443.9
assert one(shares, "T445", "Conakry", "Logement", "%") == 16.9
assert one(shares, "T446", "Rural", "Énergie", "%") == 13.5
assert one(shares, "T447", "1er quintile", "Santé", "%") == 11.3
assert one(shares, "T447", "Féminin", "Transport", "%") == 11.2
pop_rows = [row for row in shares if row["table"] in {"T41", "T42", "T43"} and row["value"] in {10.3, 15.8, 35.4, 64.6, 19.6, 9.0, 18.7, 14.9, 9.4, 7.0, 15.0, 22.7, 18.9, 25.0, 17.6}]
assert not pop_rows
assert all(row["category"] != "pop" for row in means + shares)
assert not any(row["value"] == 8085348 for row in means)

for path, rows in ((ROOT / "gn_ehcvm.jsonl", means), (ROOT / "gn_ehcvm_share.jsonl", shares)):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
