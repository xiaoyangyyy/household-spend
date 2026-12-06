# -*- coding: utf-8 -*-
"""Annexes of ONS Collections statistiques n° 183."""
import json
import re
from pathlib import Path

import importlib.util

spec = importlib.util.spec_from_file_location("dz", r"D:\555\household-spend\_write_dz2011.py")
dz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dz)

TEXT = Path(r"D:\555\household-spend\_probe\dz_consfinal_p23.txt").read_text(encoding="utf-8")
OUT = Path(r"D:\555\household-spend\dz_cons2011.jsonl")
URL = "https://www.ons.dz/IMG/pdf/consfinal.pdf"
PARENT = "Algérie"
DIGIT = re.compile(r"\d+")

DISP = [
    "Urbain supérieur", "Urbain", "Semi-urbain", "Suburbain", "Semi-rural",
    "Rural aggloméré", "Rural épars", "Total",
]
STRATE = ["Littoral", "Plaine", "Montagne", "Steppe", "Haut-Plateau", "Sahara", "Total"]
CONST = [
    "Immeuble d'habitation", "Villa ou étage de villa", "Maison traditionnelle (Haouch)",
    "Construction précaire", "Autre", "Total",
]
STATUS = [
    "Propriétaire ou copropriétaire", "Accession à la propriété", "Location chez le privé",
    "Location chez le public", "Logé gratuitement", "Indu-occupant", "Total",
]
SIZE = [
    "1 à 2 personnes", "3 à 4 personnes", "5 à 6 personnes", "7 à 8 personnes",
    "9 personnes et plus", "Total",
]
WORK = ["0 occupé", "1 occupé", "2 occupés", "3 occupés et +", "Total"]
GROUPS = [
    "Alimentation et boissons",
    "Habillement et chaussures",
    "Logements et charges",
    "Meubles et articles ménagers",
    "Santé et hygiène corporelle",
    "Transport et communications",
    "Education, culture et loisirs",
    "Produits divers et autres dépenses",
]


def tidy(line):
    return re.sub(r"[ \t]+", " ", line).strip()


def lines_of(chunk):
    found = []
    for raw in chunk.splitlines():
        line = tidy(raw)
        if line and not line.startswith("=====") and not re.fullmatch(r"\d+", line):
            found.append(line)
    return found


def place_of(label):
    if label in {"Total", "National"}:
        return PARENT
    return f"{PARENT}, {label}"


def take_place(line, names):
    for name in sorted(names, key=len, reverse=True):
        if line.startswith(name):
            return name, line[len(name):].strip()
    return None


def annex1(rows, chunk, names, columns, table, statistic):
    for line in lines_of(chunk):
        hit = take_place(line, names)
        if not hit:
            continue
        label, rest = hit
        if not dz.atoms(rest):
            continue
        values = dz.cells(rest, len(columns))
        for column, value in zip(columns, values):
            dz.add(rows, table, place_of(label), "2011", column, value, "DA", statistic)


def valid_chunk(chunk):
    if not chunk or len(chunk) > 5:
        return False
    if not 1 <= len(chunk[0]) <= 3:
        return False
    return all(len(item) == 3 for item in chunk[1:])


def partitions(tokens, count):
    ways = []

    def walk(start, acc):
        if len(acc) == count and start == len(tokens):
            ways.append([int("".join(part)) for part in acc])
            return
        if len(acc) >= count or start >= len(tokens):
            return
        for size in range(1, 6):
            if start + size > len(tokens):
                break
            piece = tokens[start:start + size]
            if not valid_chunk(piece):
                continue
            acc.append(piece)
            walk(start + size, acc)
            acc.pop()

    walk(0, [])
    return ways


def choose(text, count, tolerance):
    tokens = DIGIT.findall(text)
    ways = partitions(tokens, count)
    if not ways:
        return None

    def gap(way):
        return abs(way[-1] - sum(way[:-1]))

    close = [way for way in ways if gap(way) <= tolerance]
    pool = close or ways
    best = min(gap(way) for way in pool)
    pool = [way for way in pool if gap(way) == best]
    if len(pool) != 1:
        return None
    return pool[0]


def annex_products(rows, chunk, count, unit, table, tolerance):
    pending = ""
    group = ""
    for line in lines_of(chunk):
        if line in GROUPS or line.startswith("Annexe"):
            group = line
            pending = ""
            continue
        if line.startswith(("Unité", "Sous-groupe", "Dispersion", "Quintile", "Urbain Rural")) or line == "1 2 3 4 5 Total":
            continue
        if not DIGIT.findall(line):
            pending = f"{pending} {line}".strip()
            continue
        whole = f"{pending} {line}".strip() if pending else line
        pending = ""
        match = DIGIT.search(whole)
        label = whole[:match.start()].strip(" -")
        values = choose(whole[match.start():], count, tolerance)
        if values is None:
            raise SystemExit((table, whole))
        if count == 3:
            geos = [place_of(name) for name in ("Urbain", "Rural", "National")]
        else:
            geos = [f"{PARENT}, Quintile {i}" for i in range(1, 6)] + [PARENT]
        statistic = f"{table} {group}; Unité = {unit}"
        for geo, value in zip(geos, values):
            dz.add(rows, table, geo, "2011", label, value, unit, statistic)


def main():
    ann1 = TEXT.split("Annexe 1", 1)[1].split("Annexe 2", 1)[0]
    ann2 = TEXT.split("Annexe 2", 1)[1].split("Annexe 3", 1)[0]
    ann3 = TEXT.split("Annexe 3", 1)[1]
    rows = []
    blocks = ann1.split("Répartition de la dépense mensuelle moyenne des ménages")
    # 0 preamble, then construction, occupation, size, workers, strate construction, occupation, size, workers
    specs = [
        (DISP, CONST, "A1-disp-constr", "Annexe 1, dispersion détaillée, selon le type de construction"),
        (DISP, STATUS, "A1-disp-statut", "Annexe 1, dispersion détaillée, selon le statut d’occupation"),
        (DISP, SIZE, "A1-disp-taille", "Annexe 1, dispersion détaillée, selon la taille du ménage"),
        (DISP, WORK, "A1-disp-occup", "Annexe 1, dispersion détaillée, selon le nombre d’occupés"),
        (STRATE, CONST, "A1-strate-constr", "Annexe 1, strate géographique, selon le type de construction"),
        (STRATE, STATUS, "A1-strate-statut", "Annexe 1, strate géographique, selon le statut d’occupation"),
        (STRATE, SIZE, "A1-strate-taille", "Annexe 1, strate géographique, selon la taille du ménage"),
        (STRATE, WORK, "A1-strate-occup", "Annexe 1, strate géographique, selon le nombre d’occupés"),
    ]
    if len(blocks) != 9:
        raise SystemExit(len(blocks))
    for block, (names, columns, table, statistic) in zip(blocks[1:], specs):
        annex1(rows, block, names, columns, table, statistic)
    annex_products(rows, ann2, 3, "DA", "A2", 2)
    annex_products(rows, ann3, 6, "milliers de DA", "A3", 20)

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="A1-disp-constr", geo=f"{PARENT}, Urbain supérieur", category="Immeuble d'habitation", value=65165),
        find(table="A1-disp-constr", geo=f"{PARENT}, Urbain", category="Construction précaire", value=None) if False else find(table="A1-disp-constr", geo=f"{PARENT}, Semi-urbain", category="Total", value=56749),
        find(table="A1-strate-constr", geo=f"{PARENT}, Steppe", category="Autre"),
        find(table="A1-disp-statut", geo=f"{PARENT}, Rural épars", category="Location chez le privé"),
        find(table="A2", geo=PARENT, category="PRODUITS CEREALIERS", value=327442202358),
        find(table="A2", geo=PARENT, category="TOTAL ALIMENTAIRE", value=1875368048137),
        find(table="A2", geo=PARENT, category="TOTAL LOYERS ET CHARGES SANS LOYERS FICTIFS", value=350128418420),
        find(table="A2", geo=PARENT, category="TOTAL LOYERS ET CHARGES AVEC LOYERS FICTIFS", value=915538020920),
        find(table="A2", geo=PARENT, category="SERVICES LIES A L'HABILLEMENT", value=3465249183),
        find(table="A3", geo=f"{PARENT}, Quintile 1", category="TOTAL ALIMENTAIRE", value=202426258),
        find(table="A3", geo=PARENT, category="TOTAL ALIMENTAIRE", value=1875368048),
        find(table="A3", geo=f"{PARENT}, Quintile 5", category="VIANDE DE MOUTON", value=63915572),
    ]
    for index, hit in enumerate(checks):
        if index in (2, 3):
            if hit:
                raise SystemExit(f"blank written {index} {hit}")
            continue
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
    existing = OUT.read_text(encoding="utf-8").splitlines()
    start = len(existing)
    with OUT.open("a", encoding="utf-8", newline="\n") as handle:
        for offset, row in enumerate(rows, start=start + 1):
            body = {
                "id": f"DZ-CONS-2011-A-{offset}",
                "geo": row["geo"],
                "year": row["year"],
                "category": row["category"],
                "value": row["value"],
                "unit": row["unit"],
                "statistic": row["statistic"],
                "source": "ons-cons",
                "table": row["table"],
                "source_url": URL,
                "page": URL,
                "authority": "Office National des Statistiques",
                "text_language": "fr",
            }
            handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    print("annex", len(rows), "file", start + len(rows), flush=True)


if __name__ == "__main__":
    main()
