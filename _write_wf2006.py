# -*- coding: utf-8 -*-
"""Wallis and Futuna EBF 2005-2006 expenditure tables from the official synthesis."""
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = ROOT / "_probe" / "wf2006_synth.pdf"
PARENT = "Wallis et Futuna"
YEAR = "2005-2006"
PAGE = "https://www.statistique.wf/2012/09/13/enquete-budget-des-familles-2005-2006/"
URL = "https://www.statistique.wf/wp-content/uploads/sites/9/2019/01/EBF_2005-2006_Synthese.pdf"
UNIT = "F.FCP"
TRIPLE = re.compile(
    r"(?<!\d)((?:[1-9]\d{0,2})(?: \d{3})+)\s+(\d{1,3}(?: \d{3})*|\d+)\s+(\d+,\d+)"
)
SKIP = ("transfert", "remboursement", "autres menages", "depense totale")


def fold(text):
    return (
        text.lower()
        .replace("’", "'")
        .replace("é", "e")
        .replace("è", "e")
        .replace("ê", "e")
        .replace("à", "a")
        .replace("ô", "o")
        .replace("î", "i")
        .replace("ï", "i")
        .replace("â", "a")
        .replace("ç", "c")
        .replace("\xa0", " ")
    )


def french_int(text):
    return int(text.replace(" ", "").replace("\xa0", ""))


def french_pct(text):
    return float(text.replace(",", ".").replace(" ", ""))


def full_text():
    reader = PdfReader(str(PDF))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def skip_label(label):
    low = fold(label)
    return any(word in low for word in SKIP)


def add(rows, table, geo, category, value, unit, statistic):
    rows.append(
        {
            "table": table,
            "geo": geo,
            "category": category,
            "value": value,
            "unit": unit,
            "statistic": statistic,
        }
    )


def parse_triples(block, table, statistic, places):
    rows = []
    for raw in block.splitlines():
        line = " ".join(raw.replace("\xa0", " ").split())
        found = list(TRIPLE.finditer(line))
        if len(found) != len(places) or skip_label(line):
            continue
        label = line[: found[0].start()].strip(" -")
        if not label or label.lower().startswith("poste"):
            continue
        for place, match in zip(places, found):
            annual, monthly, percent = match.groups()
            geo = PARENT if place == PARENT else f"{PARENT}, {place}"
            add(rows, table, geo, label, french_int(annual), UNIT, statistic + "; Montant annuel")
            add(rows, table, geo, label, french_int(monthly), UNIT, statistic + "; Montant mensuel ménage")
            add(rows, table, geo, label, french_pct(percent), "%", statistic + "; Coefficient budgétaire")
    return rows


def money_tokens(tokens):
    def valid(chunk):
        if chunk == ["0"]:
            return True
        if not 2 <= len(chunk) <= 4:
            return False
        if not chunk[0].isdigit() or chunk[0] in {"0", "000"} or len(chunk[0]) > 3:
            return False
        return all(tok.isdigit() and len(tok) == 3 for tok in chunk[1:])

    ways = []

    def walk(start, chosen):
        if len(chosen) == 4:
            if start == len(tokens):
                ways.append([list(chunk) for chunk in chosen])
            return
        if start >= len(tokens):
            return
        for end in range(start + 1, min(len(tokens), start + 4) + 1):
            chunk = tokens[start:end]
            if valid(chunk):
                chosen.append(chunk)
                walk(end, chosen)
                chosen.pop()

    walk(0, [])
    if not ways:
        return None
    shortest = min(max(len(chunk) for chunk in way) for way in ways)
    ways = [way for way in ways if max(len(chunk) for chunk in way) == shortest]

    def as_numbers(way):
        return [int("".join(chunk)) for chunk in way]

    def gap(way):
        numbers = as_numbers(way)
        return abs(numbers[3] - (numbers[0] + numbers[1] + numbers[2]))

    if len(ways) == 1:
        return as_numbers(ways[0])
    ways.sort(key=gap)
    if gap(ways[0]) == gap(ways[1]) or gap(ways[0]) > 1000:
        return None
    return as_numbers(ways[0])


def parse_t5(block, statistic):
    rows = []
    columns = [
        "Autoproduction consommée",
        "offerte",
        "Prélèvements sur stock",
        "TOTAL",
    ]
    for raw in block.splitlines():
        tokens = raw.replace("\xa0", " ").split()
        parsed = None
        label = ""
        for index, token in enumerate(tokens):
            if not token.isdigit():
                continue
            numbers = money_tokens(tokens[index:])
            if numbers:
                parsed = numbers
                label = " ".join(tokens[:index]).strip(" -")
                break
        if not parsed or not label or "f.cfp" in fold(label) or label.lower().startswith("produits"):
            continue
        for column, value in zip(columns, parsed):
            add(rows, "T5", PARENT, f"{label}, {column}", value, UNIT, statistic)
    return rows


def parse_t3(block, statistic):
    rows = []
    places = ["Wallis", "Futuna", PARENT]
    pattern = re.compile(
        r"^(quartile [1-4]|Ensemble)\s+(\d{1,3}(?: \d{3})?)\s+(\d{1,3}(?: \d{3})?)\s+(\d{1,3}(?: \d{3})?)\s*$"
    )
    for raw in block.splitlines():
        line = " ".join(raw.replace("\xa0", " ").split())
        match = pattern.match(line)
        if not match:
            continue
        label = match.group(1)
        for place, text in zip(places, match.groups()[1:]):
            geo = PARENT if place == PARENT else f"{PARENT}, {place}"
            add(rows, "T3", geo, label, french_int(text), UNIT, statistic)
    return rows


def parse_t6(block, statistic):
    rows = []
    names = [
        ("Part du non monétaire dans la consommation", "%"),
        ("Montant mensuel moyen monétaire alimentation", UNIT),
        ("Montant mensuel moyen autoconsommation alimentaire", UNIT),
        ("Coefficient budgétaire sans autoconsommation", "%"),
        ("Coefficient budgétaire avec autoconsommation", "%"),
    ]
    pattern = re.compile(
        r"^(Wallis et Futuna|Wallis|Futuna)\s+(\d+,\d+)\s+(\d{1,3}(?: \d{3})*)\s+(\d{1,3}(?: \d{3})*)\s+(\d+,\d+)\s+(\d+,\d+)\s*$"
    )
    for raw in block.splitlines():
        line = " ".join(raw.replace("\xa0", " ").split())
        match = pattern.match(line)
        if not match:
            continue
        place = match.group(1)
        geo = PARENT if place == PARENT else f"{PARENT}, {place}"
        values = match.groups()[1:]
        for (category, unit), text in zip(names, values):
            value = french_pct(text) if unit == "%" else french_int(text)
            add(rows, "T6", geo, category, value, unit, statistic)
    return rows


def parse_t8(block, statistic):
    rows = []
    names = [
        ("dépense monétaire", UNIT),
        ("Totale", UNIT),
        ("accroissement dû au non monétaire", UNIT),
        ("accroissement dû au non monétaire", "%"),
    ]
    pattern = re.compile(
        r"^(quartile [1-4]|Total)\s+(\d{1,3}(?: \d{3})?)\s+(\d{1,3}(?: \d{3})?)\s+(\d{1,3}(?: \d{3})?)\s+(\d+,\d+)\s*$"
    )
    for raw in block.splitlines():
        line = " ".join(raw.replace("\xa0", " ").split())
        match = pattern.match(line)
        if not match:
            continue
        label = match.group(1)
        for (category, unit), text in zip(names, match.groups()[1:]):
            value = french_pct(text) if unit == "%" else french_int(text)
            add(rows, "T8", PARENT, f"{label}, {category}", value, unit, statistic)
    return rows


def main():
    text = full_text()
    parts = re.split(r"\n\s*Tableau\s+", text)
    blocks = {}
    for part in parts[1:]:
        number = re.match(r"(\d+)", part)
        if number:
            blocks[number.group(1)] = part
    rows = []
    rows += parse_triples(
        blocks["1"],
        "T1",
        "Tableau 1 - Dépense annuelle totale par postes budgétaires, montants et coefficients budgétaires",
        [PARENT],
    )
    rows += parse_t3(blocks["3"], "Tableau 3 - Dépense mensuelle moyenne par quartile")
    rows += parse_triples(
        blocks["4"],
        "T4",
        "Tableau 4 - Dépense totale par strate",
        ["Wallis", "Futuna"],
    )
    rows += parse_t5(
        blocks["5"],
        "Tableau 5 - Valorisation de l’autoconsommation par famille de produits et origine",
    )
    rows += parse_t6(
        blocks["6"],
        "Tableau 6 - Apport de l’autoconsommation alimentaire dans la dépense alimentaire",
    )
    rows += parse_t8(
        blocks["8"],
        "Tableau 8 - Apport de l’autoconsommation selon les niveaux de dépense monétaire",
    )

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="T1", category="Alimentation - boissons non alcoolisées 01", value=1842000000, unit=UNIT),
        find(table="T1", category="Alimentation - boissons non alcoolisées 01", value=51000, unit=UNIT),
        find(table="T1", category="Alimentation - boissons non alcoolisées 01", value=21.2, unit="%"),
        find(table="T1", category="Alcool - Tabac 02", value=383000000, unit=UNIT),
        find(table="T1", category="Santé 06", value=100, unit=UNIT),
        find(table="T1", category="Santé 06", value=0.0, unit="%"),
        find(table="T4", geo="Wallis et Futuna, Wallis", category="Alimentation - boissons non alcoolisées 01", value=1410000000),
        find(table="T4", geo="Wallis et Futuna, Futuna", category="Santé 06", value=399000),
        find(table="T4", geo="Wallis et Futuna, Futuna", category="Santé 06", value=0.02, unit="%"),
        find(table="T5", category="Viande, Autoproduction consommée", value=177160000),
        find(table="T5", category="Viande, offerte", value=322528000),
        find(table="T5", category="Pain - céréales, Autoproduction consommée", value=0),
        find(table="T5", category="Fruits, TOTAL", value=414057000),
        find(table="T5", category="Légumes - tubercules, TOTAL", value=701726000),
        find(table="T3", geo="Wallis et Futuna, Wallis", category="quartile 1", value=50800),
        find(table="T3", geo=PARENT, category="Ensemble", value=241500),
        find(table="T6", geo="Wallis et Futuna, Futuna", category="Part du non monétaire dans la consommation", value=65.4),
        find(table="T6", geo=PARENT, category="Montant mensuel moyen autoconsommation alimentaire", value=64000),
        find(table="T8", category="quartile 1, dépense monétaire", value=41600),
        find(table="T8", category="quartile 1, accroissement dû au non monétaire", value=172.6, unit="%"),
    ]
    for index, hit in enumerate(checks):
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
    for row in rows:
        low = fold(row["category"])
        if any(word in low for word in ("transfert", "remboursement", "autres menages", "revenu", "credit", "crédit")):
            raise SystemExit(row)
    amounts = [row for row in rows if row["unit"] != "%"]
    shares = [row for row in rows if row["unit"] == "%"]

    def dump(path, records, prefix):
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for number, row in enumerate(records, start=1):
                body = {
                    "id": f"WF-EBF-2006-{prefix}-{number}",
                    "geo": row["geo"],
                    "year": YEAR,
                    "category": row["category"],
                    "value": row["value"],
                    "unit": row["unit"],
                    "statistic": row["statistic"],
                    "source": "stsee-ebf",
                    "table": row["table"],
                    "source_url": URL,
                    "page": PAGE,
                    "authority": "STSEE",
                    "text_language": "fr",
                }
                handle.write(json.dumps(body, ensure_ascii=False) + "\n")
        print(path.name, len(records), flush=True)

    dump(ROOT / "wf_ebf2006.jsonl", amounts, "A")
    dump(ROOT / "wf_ebf2006_share.jsonl", shares, "S")


if __name__ == "__main__":
    main()
