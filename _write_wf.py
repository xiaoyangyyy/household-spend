# -*- coding: utf-8 -*-
"""Wallis and Futuna EBF 2019/2020 expenditure tables from the official volumes."""
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = ROOT / "_probe" / "wf_vol4.pdf"
VOL1 = ROOT / "_probe" / "wf_vol1.pdf"
PARENT = "Wallis et Futuna"
YEAR = "2019/2020"
PAGE = "https://www.statistique.wf/2022/11/09/resultats-de-lenquete-budget-des-familles-2019-2020/"
URL = "https://www.statistique.wf/download/110/ebf-2019-2020/1673/wallis_and_futuna_hies_2020_vol4_tableaux.pdf"
URL1 = "https://www.statistique.wf/download/110/ebf-2019-2020/1672/wallis_and_futuna_hies_2020_vol1_rapport_depenses.pdf"
TYPE_COLS = [
    "Personne seule",
    "Couple sans enfant",
    "Couple avec enfant(s)",
    "Famille monoparentale",
    "Famille complexe",
    "Ensemble",
]
ISLAND = ["Futuna", "Wallis", "Ensemble"]
SEX = ["Homme", "Femme", "Ensemble"]
QUINTILE = ["Q1", "Q2", "Q3", "Q4", "Q5", "Ensemble"]
SKIP_SECTIONS = {"1", "3", "5", "8"}
WELL = re.compile(r"^\d{1,3}(?: \d{3})*$")
PAIR = re.compile(r"(\d{1,3}(?: \d{3})*)\s{2,}(\d{1,3})\b")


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
    )


def lines_of(path):
    reader = PdfReader(str(path))
    rows = []
    for page in reader.pages:
        text = page.extract_text() or ""
        rows.extend(text.splitlines())
    return rows


def to_int(chunk):
    return int(chunk.replace(" ", ""))


def parse_amounts(rest, count):
    chunks = [chunk for chunk in re.split(r"\s{2,}", rest.strip()) if chunk]
    if len(chunks) == count and all(WELL.match(chunk) for chunk in chunks):
        return [to_int(chunk) for chunk in chunks]
    groups = rest.split()
    if not groups or any((not group.isdigit()) or len(group) > 3 for group in groups):
        return None
    if len(groups) % count != 0:
        return None
    size = len(groups) // count
    if size < 1 or size > 3:
        return None
    numbers = []
    for index in range(count):
        part = groups[index * size:(index + 1) * size]
        if any(len(group) != 3 for group in part[1:]):
            return None
        numbers.append(int("".join(part)))
    return numbers


def parse_pairs(rest, count):
    matches = list(PAIR.finditer(rest))
    if len(matches) != count:
        return None
    covered = "".join(rest[match.start():match.end()] for match in matches)
    digits_in = re.sub(r"\D", "", rest)
    digits_out = re.sub(r"\D", "", covered)
    if digits_in != digits_out:
        return None
    return [to_int(match.group(1)) for match in matches]


def skip_label(label):
    low = fold(label)
    return any(
        word in low
        for word in ("profit d'un autre", "profit d’un autre", "transfert", "impot", "taxe", "investissement", "revenu")
    )


def geo_for(name):
    if fold(name) == "ensemble":
        return PARENT
    return f"{PARENT}, {name}"


def split_data(line):
    match = re.match(
        r"^(?P<label>(?:\d[\d ]*\.\s+.+?|\d+\s*[–-]\s+.+?|Montant estimé mensuels des loyers imputés|Viande|Poisson|Fruits|Légumes|Tubercules|Autres|TOTAL|Total))\s+(?P<rest>\d.*)$",
        line.strip(),
    )
    if not match:
        return None
    return match.group("label").strip(), match.group("rest").strip()


def columns_for(subsection, header):
    low = fold(subsection)
    if "quintile" in low:
        return QUINTILE
    if "ile de residence" in low:
        return ISLAND
    if "sexe" in low:
        return SEX
    if "type" in low:
        return TYPE_COLS
    if "age" in low and header:
        parts = header.replace("Ensemble", " Ensemble").split()
        # header is already tokens like 15–34ans
        tokens = header.split()
        if tokens and fold(tokens[-1]) == "ensemble" and len(tokens) >= 2:
            return tokens
    return None


def parse_volume():
    records = []
    section = ""
    subsection = ""
    header = ""
    pending = ""
    statistic = ""
    for raw in lines_of(PDF):
        line = raw.strip()
        if not line or line in {"DRAFT"} or line.startswith("©") or line.startswith("Enquête budget"):
            continue
        if re.match(r"^Vol 4", line) or re.match(r"^\d+$", line):
            continue
        section_match = re.match(r"^(\d+)\s+[A-ZÉÈÊ].+", line)
        if section_match and not re.match(r"^\d+\s*[–-]", line):
            section = section_match.group(1)
            statistic = line
            subsection = ""
            pending = ""
            continue
        sub_match = re.match(r"^(\d+_\d+)\s+Par\b", line)
        if sub_match:
            if "..." in line or "…" in line or ".3" in line[-4:]:
                continue
            subsection = line
            header = ""
            pending = ""
            continue
        if section in SKIP_SECTIONS or section not in {"2", "4", "6", "7"}:
            continue
        if line.startswith("Les dépenses") or line.startswith("Population des"):
            continue
        if any(line.startswith(prefix) for prefix in ("Futuna", "Homme", "Q1", "Personne", "Couple", "Famille", "Montant", "Nbre", "15–", "15_", "Ile ", "Sexe", "Type", "Âge", "Age", "Quintile")) and not split_data(line):
            pending = ""
            if re.search(r"\dans\b", line) or line.startswith("Q1") or line.startswith("Futuna") or line.startswith("Homme"):
                header = line
            continue
        if pending:
            line = (pending + " " + line).strip()
            pending = ""
        split = split_data(line)
        if not split:
            if re.match(r"^\d", line) and len(line) < 120:
                pending = line
            continue
        label, rest = split
        if skip_label(label):
            continue
        if section == "6":
            columns = ISLAND
            numbers = parse_pairs(rest, len(columns))
            if numbers is None and fold(label) in {"total", "total"}:
                numbers = parse_amounts(rest, len(columns))
            table = "T6"
            stat = statistic
        else:
            columns = columns_for(subsection, header)
            if not columns:
                continue
            numbers = parse_amounts(rest, len(columns))
            table = subsection.split()[0].replace("_", "-")
            stat = statistic + "; " + subsection
        if not numbers or len(numbers) != len(columns):
            continue
        for name, value in zip(columns, numbers):
            records.append(
                {
                    "geo": geo_for(name),
                    "category": label,
                    "value": value,
                    "unit": "F.CFP",
                    "statistic": stat,
                    "table": table,
                    "source_url": URL,
                }
            )
    return records


def parse_shares():
    records = []
    capturing = False
    columns = QUINTILE
    for raw in lines_of(VOL1):
        line = raw.strip()
        if not capturing:
            if "29,0" in line and "Alimentation" in line:
                capturing = True
            else:
                continue
        if line.startswith("Graphique") or line.startswith("Des mutations"):
            break
        split = split_data(line)
        if not split:
            continue
        label, rest = split
        if skip_label(label):
            continue
        percents = re.findall(r"\d+,\d", rest)
        if len(percents) != len(columns):
            continue
        for name, text in zip(columns, percents):
            records.append(
                {
                    "geo": geo_for(name),
                    "category": label,
                    "value": float(text.replace(",", ".")),
                    "unit": "%",
                    "statistic": "Tableau 1 - Structure de la dépense de consommation par quintiles de niveau de vie (en%)",
                    "table": "V1-T1",
                    "source_url": URL1,
                }
            )
    return records


def main():
    amounts = parse_volume()
    shares = parse_shares()

    def find(rows, **wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(amounts, table="2-1", geo="Wallis et Futuna, Futuna", category="1 – Alimentation et boissons non alcoolisées", value=35499700),
        find(amounts, table="2-1", geo=PARENT, category="1 – Alimentation et boissons non alcoolisées", value=141224100),
        find(amounts, table="2-1", geo=PARENT, category="Total", value=678691300),
        find(amounts, table="2-2", geo=PARENT, category="1 – Alimentation et boissons non alcoolisées", value=141224000),
        find(amounts, table="2-2", geo=PARENT, category="4 – Logement", value=84083300),
        find(amounts, table="4-1", geo=PARENT, category="Fruits", value=11424500),
        find(amounts, table="4-2", geo="Wallis et Futuna, Homme", category="Viande", value=6501000),
        find(amounts, table="T6", geo="Wallis et Futuna, Futuna", category="111. Pain et céréales", value=8463000),
        find(amounts, table="T6", geo="Wallis et Futuna, Futuna", category="441. Service des eaux", value=0),
        find(amounts, table="T6", geo=PARENT, category="TOTAL", value=678691500),
        find(amounts, table="7-1", geo=PARENT, category="Montant estimé mensuels des loyers imputés", value=204796100),
        find(amounts, table="2-3", geo="Wallis et Futuna, Personne seule", category="10 – Education", value=0),
        find(amounts, table="2-5", geo="Wallis et Futuna, Q1", category="1 – Alimentation et boissons non alcoolisées", value=17043900),
        find(amounts, table="7-3", geo="Wallis et Futuna, Personne seule", category="Montant estimé mensuels des loyers imputés", value=14223000),
        find(amounts, table="T6", geo="Wallis et Futuna, Futuna", category="118. Sucre, confiture, miel, chocolat et produits sucrés", value=1252700),
    ]
    for index, hit in enumerate(checks):
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)}")
    broken = find(amounts, table="2-3", category="3 – Habillement, chaussures")
    if broken:
        raise SystemExit("wrote a broken clothing row")
    kava = [row for row in amounts if "Kava" in row["category"]]
    if kava:
        raise SystemExit("wrote broken kava row")
    for row in amounts:
        low = fold(row["category"])
        if any(word in low for word in ("revenu", "transfert", "impot", "investissement", "profit")):
            raise SystemExit(row)
        if row["table"] == "T6" and row["category"].startswith("111") and row["value"] < 1000:
            raise SystemExit(row)
    if not shares:
        raise SystemExit("no shares")
    food_share = find(shares, geo="Wallis et Futuna, Q1", category="1 – Alimentation et boissons non alcoolisées", value=29.0)
    if len(food_share) != 1:
        raise SystemExit(food_share)

    def dump(path, rows, prefix):
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for number, row in enumerate(rows, start=1):
                body = {
                    "id": f"WF-EBF-2020-{prefix}-{number}",
                    "geo": row["geo"],
                    "year": YEAR,
                    "category": row["category"],
                    "value": row["value"],
                    "unit": row["unit"],
                    "statistic": row["statistic"],
                    "source": "stsee-ebf",
                    "table": row["table"],
                    "source_url": row["source_url"],
                    "page": PAGE,
                    "authority": "STSEE",
                    "text_language": "fr",
                }
                handle.write(json.dumps(body, ensure_ascii=False) + "\n")
        print(path.name, len(rows), flush=True)

    dump(ROOT / "wf_ebf2020.jsonl", amounts, "A")
    dump(ROOT / "wf_ebf2020_share.jsonl", shares, "S")
    print("tables", sorted({row["table"] for row in amounts}), "share", len(shares), flush=True)


if __name__ == "__main__":
    main()
