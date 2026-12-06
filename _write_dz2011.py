# -*- coding: utf-8 -*-
"""ONS Collections statistiques n° 183, dépenses de consommation 2011."""
import json
import re
from pathlib import Path

TEXT = Path(r"D:\555\household-spend\_probe\dz_consfinal_p23.txt")
ROOT = Path(r"D:\555\household-spend")
URL = "https://www.ons.dz/IMG/pdf/consfinal.pdf"
PARENT = "Algérie"
ATOM = re.compile(r"\*\s*\(\d+\)|-\s*\(\d+\)|-?\d+(?:,\d+)?")
CELL = ATOM
SKIP = object()
PLACES = {
    "Urbain": f"{PARENT}, Urbain",
    "Rural": f"{PARENT}, Rural",
    "Ensemble": PARENT,
    "National": PARENT,
    "Total": PARENT,
}


def as_number(token):
    raw = token.replace(" ", "").replace(",", ".")
    value = float(raw)
    if "," in token:
        return value
    return int(value)


def atoms(text):
    return [match.group() for match in ATOM.finditer(text.replace("(*)", ""))]


def interpret(chunk):
    if len(chunk) == 1 and (chunk[0].startswith("*") or chunk[0].startswith("- ")):
        return SKIP
    if any(item.startswith("*") or item.startswith("- ") for item in chunk):
        return False
    if len(chunk) > 1:
        if any("," in item or item.startswith("-") for item in chunk[:-1]):
            return False
        if not re.fullmatch(r"\d{1,3}", chunk[0]):
            return False
        for item in chunk[1:]:
            if not re.fullmatch(r"\d{3}(?:,\d+)?", item):
                return False
        if "," in chunk[-1] and len(chunk[0]) != 1:
            return False
    elif not re.fullmatch(r"-?\d+(?:,\d+)?", chunk[0]):
        return False
    return as_number("".join(chunk))


def cells(text, count):
    parts = atoms(text)
    def walk(start, left):
        if left == 0:
            return [] if start == len(parts) else None
        if start >= len(parts):
            return None
        for size in (2, 1):
            if start + size > len(parts):
                continue
            value = interpret(parts[start:start + size])
            if value is False:
                continue
            rest = walk(start + size, left - 1)
            if rest is None:
                continue
            return [None if value is SKIP else value] + rest
        return None

    found = walk(0, count)
    if found is None:
        raise SystemExit((text, count, parts))
    return found


LEAD = (
    "1 à 2 personnes",
    "3 à 4 personnes",
    "5 à 6 personnes",
    "7 à 8 personnes",
    "9 personnes et plus",
    "0 occupé",
    "1 occupé",
    "2 occupés",
    "3 occupés et +",
    "Quintile 1",
    "Quintile 2",
    "Quintile 3",
    "Quintile 4",
    "Quintile 5",
)


def split_row(line):
    cleaned = line.replace("(*)", "")
    for prefix in sorted(LEAD, key=len, reverse=True):
        if cleaned.startswith(prefix):
            return prefix, cleaned[len(prefix):]
    match = ATOM.search(cleaned)
    return cleaned[:match.start()].strip(), cleaned[match.start():]


def try_cells(text, count):
    try:
        return cells(text, count)
    except SystemExit:
        return None


def place(label):
    return PLACES[label]


def add(rows, table, geo, year, category, value, unit, statistic):
    if value is None:
        return
    rows.append({
        "table": table,
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
    })


def spread(rows, table, year, category, values, geos, units, statistic):
    if len(values) != len(geos):
        raise SystemExit(f"{table} {category} {values}")
    for value, geo, unit in zip(values, geos, units):
        add(rows, table, geo, year, category, value, unit, statistic)


def main():
    lines = [re.sub(r"\s+", " ", line).strip() for line in TEXT.read_text(encoding="utf-8").splitlines()]
    lines = [line for line in lines if line]
    rows = []
    three = ["Urbain", "Rural", "Ensemble"]
    three_g = [place(name) for name in three]
    nat = [place(name) for name in ("Urbain", "Rural", "National")]
    quint = [f"{PARENT}, Quintile {i}" for i in range(1, 6)] + [PARENT]
    stat = {}

    def title_of(number):
        return stat[number]

    # Capture titles.
    index = 0
    while index < len(lines):
        match = re.match(r"(?:TAB|Tab)\.(\d+)\s*:\s*(.*)", lines[index])
        if match:
            number = match.group(1)
            title = match.group(2)
            index += 1
            while index < len(lines) and not re.match(r"(?:TAB|Tab)\.\d+", lines[index]) and not atoms(lines[index]):
                if lines[index].startswith(("En ", "Groupes", "Quintiles", "Dispersion", "Année", "Type", "Statut", "Taille", "Nombre", "Graphe", "A –", "B –")):
                    break
                title = f"{title} {lines[index]}"
                index += 1
            stat[number] = re.sub(r"\s+", " ", title).strip(" :")
            continue
        index += 1
    stat.setdefault("25", "Evolution des dépenses annuelles des ménages par quintile entre 2000 et 2011 : URBAIN")
    stat.setdefault("26", "Evolution des dépenses annuelles des ménages par quintile entre 2000 et 2011: RURAL")

    t = title_of("15")
    measures = (
        "Dépense annuelle totale",
        "Dépense moyenne par ménage, annuelle",
        "Dépense moyenne par ménage, mensuelle",
        "Dépense moyenne par tête, annuelle",
        "Dépense moyenne par tête, mensuelle",
    )
    units = ("10^9 de DA", "DA", "DA", "DA", "DA")
    known15 = {
        "Urbain": "Urbain 3 194,1 746 585 62 215 131 231 10 936",
        "Rural": "Rural 1 295,4 652 003 54 334 104 660 8 722",
        "National": "National 4 489,5 716 591 59 716 122 274 10 190",
    }
    for label, line in known15.items():
        values = cells(line, 5)
        for measure, value, unit in zip(measures, values, units):
            add(rows, "T15", place(label), "2011", measure, value, unit, t)

    def block_after(needle, count):
        start = lines.index(needle)
        picked = []
        for line in lines[start + 1:]:
            if line.startswith(("TAB.", "Tab.", "Graphe", "Ainsi", "Quel", "Par ", "Selon", "Les ", "En 2011", "II ", "III ", "1-", "2-", "3-", "4-", "5-", "6-", "7-", "8-", "9-", "10-")):
                break
            if line.startswith(("Part ", "dépense ", "par ", "(%)", "Ecart", "(*)", "Valeur")) or "entre 2000" in line:
                continue
            if atoms(line) and not line.startswith(("En ", "Dispersion", "Quintiles", "Groupes", "Année")):
                picked.append(line)
            if len(picked) >= count:
                break
        if len(picked) != count:
            raise SystemExit((needle, picked))
        return picked

    t = title_of("16")
    for line in block_after("TAB.16 : Répartition des dépenses annuelles en 2011 selon la dispersion", 6):
        label, rest = line.split(" ", 1) if line.startswith("Total") else (line.split(" ", 2)[0] + " " + line.split(" ", 2)[1], " ".join(line.split(" ")[2:]))
        if line.startswith("Quintile"):
            label = " ".join(line.split(" ")[:2])
            rest = " ".join(line.split(" ")[2:])
        else:
            label = "Total"
            rest = line[len("Total "):]
        spread(rows, "T16", "2011", label, cells(rest, 3), three_g, ("milliards de DA",) * 3, t)

    t = title_of("17")
    for line in block_after("TAB.17 : Structure des dépenses annuelles en 2011", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Total"
        rest = line[len(label) + 1:]
        spread(rows, "T17", "2011", label, cells(rest, 3), three_g, ("milliards de DA",) * 3, t + "; En milliards de DA")

    t = title_of("18")
    for line in block_after("TAB.18 : Structure des dépenses annuelles en 2011", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Total"
        rest = line[len(label) + 1:]
        spread(rows, "T18", "2011", label, cells(rest, 3), three_g, ("%",) * 3, t)

    def product_lines(needle, count):
        return block_after(needle, count)

    t = title_of("19")
    geos = []
    units = []
    for name in three:
        geos.extend((place(name), place(name)))
        units.extend(("milliards de DA", "%"))
    for line in product_lines("TAB.19 : Répartition et structure des dépenses totales annuelles des ménages", 9):
        label, rest = split_row(line)
        spread(rows, "T19", "2011", label, cells(rest, 6), geos, units, t)

    t = title_of("20")
    for line in product_lines("TAB.20 : Répartition des dépenses annuelles en 2011 selon les groupes de produits", 9):
        label, rest = split_row(line)
        spread(rows, "T20", "2011", label, cells(rest, 6), quint, ("milliards de DA",) * 6, t)

    t = title_of("21")
    for line in product_lines("TAB.21 : Structure des dépenses annuelles en 2011 par groupes de produits", 9):
        label, rest = split_row(line)
        spread(rows, "T21", "2011", label, cells(rest, 6), quint, ("%",) * 6, t)

    t = title_of("22")
    for line in product_lines("TAB.22 : Structure des dépenses annuelles en 2011 par quintile", 9):
        label, rest = split_row(line)
        spread(rows, "T22", "2011", label, cells(rest, 6), quint, ("%",) * 6, t)

    t = title_of("23")
    for line in ("Urbain 995,6 65,0 3 194,1 71,1 3,2", "Rural 535,8 35,0 1 295,4 28,9 2,4", "National 1 531,4 100 4 489,5 100 2,9"):
        label = line.split(" ", 1)[0]
        values = cells(line, 5)[:4]
        spread(
            rows, "T23", "2000", label, values[0:2], [place(label)] * 2, ("milliards de DA", "%"), t,
        )
        spread(
            rows, "T23", "2011", label, values[2:4], [place(label)] * 2, ("milliards de DA", "%"), t,
        )

    t = title_of("24")
    for line in block_after("TAB.24 : Evolution des dépenses annuelles par quintile entre 2000 et 2011 :", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Ensemble"
        values = try_cells(line[len(label):], 6)
        if not values:
            continue
        spread(rows, "T24", "2000", label, values[0:3], [PARENT] * 3, ("milliards de DA", "%", "%"), t + "; NATIONAL")
        spread(rows, "T24", "2011", label, values[3:6], [PARENT] * 3, ("milliards de DA", "%", "%"), t + "; NATIONAL")

    t25 = title_of("25")
    t26 = title_of("26")
    side = [
        line for line in lines
        if line.startswith("Quintile") or line.startswith("Ensemble")
    ]
    # The two side-by-side blocks appear after the titles, rural extract first.
    rural_block = [line for line in lines if line in {
        "Quintile 1 57,0 10,7 164,3 12,7",
        "Quintile 2 80,3 15 222,6 17,2",
        "Quintile 3 101,4 18,9 226,7 17,5",
        "Quintile 4 121,4 22,6 263,5 20,4",
        "Quintile 5 175,7 32,8 418,3 32,3",
        "Ensemble 535,8 100 1295,4 100",
    }]
    urban_block = [line for line in lines if line in {
        "Quintile 1 61,5 6,1 212,9 6,6",
        "Quintile 2 99,5 10,0 342,7 10,7",
        "Quintile 3 140,7 14,1 513,7 16,1",
        "Quintile 4 209,3 21,1 714,9 22,3",
        "Quintile 5 484,6 48,7 1409,9 44,1",
        "Ensemble 995,6 100 3194,1 100",
    }]
    if len(rural_block) != 6 or len(urban_block) != 6:
        raise SystemExit((rural_block, urban_block))
    for table, geo_name, block, heading in (
        ("T26", "Rural", rural_block, t26),
        ("T25", "Urbain", urban_block, t25),
    ):
        for line in block:
            label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Ensemble"
            values = cells(line[len(label):], 4)
            add(rows, table, place(geo_name), "2000", f"{label}, Valeur", values[0], "milliards de DA", heading)
            add(rows, table, place(geo_name), "2000", f"{label}, %", values[1], "%", heading)
            add(rows, table, place(geo_name), "2011", f"{label}, Valeur", values[2], "milliards de DA", heading)
            add(rows, table, place(geo_name), "2011", f"{label}, %", values[3], "%", heading)

    t = title_of("27")
    for line in product_lines("Tab.27: Evolution des dépenses annuelles totales entre 2000 et 2011", 9):
        label, rest = split_row(line)
        values = try_cells(rest, 3) or try_cells(rest, 2)
        if label == "Total" and values and len(values) == 3:
            values = values[:2]
        if not values or len(values) < 2:
            raise SystemExit(line)
        add(rows, "T27", PARENT, "2000", label, values[0], "%", t)
        add(rows, "T27", PARENT, "2011", label, values[1], "%", t)

    def value_percent(number, geos_labels, count):
        t = title_of(number)
        needle = f"TAB.{number} :" if f"TAB.{number} :" in " ".join(lines) else f"TAB.{number} :"
        # find the heading line
        heading = next(line for line in lines if line.startswith(f"TAB.{number} ") or line.startswith(f"Tab.{number}"))
        picked = block_after(heading, count)
        geos = [place(name) for name in geos_labels]
        units = []
        for _ in geos_labels:
            units.extend(("milliards de DA", "%"))
        for line in picked:
            cut = CELL.search(line)
            label = line[:cut.start()].strip()
            spread(rows, f"T{number}", "2011", label, cells(line), geos * 2 if False else [g for g in geos for _ in (0, 1)], units, t)
        return heading

    # The helper above is awkward. Do T28-T31 explicitly.
    for number, count in (("28", 6), ("29", 5), ("30", 6), ("31", 7)):
        t = title_of(number)
        heading = next(line for line in lines if line.startswith(f"TAB.{number}"))
        geos = []
        units = []
        for name in three:
            geos.append(place(name))
            geos.append(place(name))
            units.extend(("milliards de DA", "%"))
        for line in block_after(heading, count):
            label, rest = split_row(line)
            spread(rows, f"T{number}", "2011", label, cells(rest, 6), geos, units, t)

    t = title_of("32")
    for line in ("Urbain 29 613 62 215 2,1", "Rural 24 489 54 334 2,2", "National 27 593 59 716 2,2"):
        label = line.split(" ", 1)[0]
        values = cells(line, 3)
        add(rows, "T32", place(label), "2000", "Dépense mensuelle moyenne", values[0], "DA", t)
        add(rows, "T32", place(label), "2011", "Dépense mensuelle moyenne", values[1], "DA", t)

    t = title_of("33")
    geos = []
    units = []
    for name in ("Urbain", "Rural", "Total"):
        geos.extend((place(name), place(name)))
        units.extend(("DA", "%"))
    for line in block_after("TAB.33 : Répartition de la dépense mensuelle moyenne des ménages", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Total"
        spread(rows, "T33", "2011", label, cells(line[len(label):], 6), geos, units, t)

    t = title_of("34")
    for line in block_after("TAB.34 : Evolution de la dépense mensuelle moyenne des ménages", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Total"
        values = cells(line[len(label):], 3)
        add(rows, "T34", PARENT, "2000", label, values[0], "DA", t)
        add(rows, "T34", PARENT, "2011", label, values[1], "DA", t)

    simple = (
        ("35", 6, ("Urbain", "Rural", "Ensemble"), "DA"),
        ("36", 7, ("Urbain", "Rural", "Total"), "DA"),
        ("38", 5, ("Urbain", "Rural", "Total"), "DA"),
        ("39", 6, ("Urbain", "Rural", "Total"), "DA"),
        ("40", 9, ("Urbain", "Rural", "Total"), "DA"),
        ("45", 6, ("Urbain", "Rural", "Total"), "DA"),
        ("46", 7, ("Urbain", "Rural", "Total"), "DA"),
        ("47", 5, ("Urbain", "Rural", "Total"), "DA"),
        ("48", 6, ("Urbain", "Rural", "Total"), "DA"),
    )
    for number, count, names, unit in simple:
        t = title_of(number)
        heading = next(line for line in lines if line.startswith(f"TAB.{number}"))
        geos = [place(name) for name in names]
        for line in block_after(heading, count):
            label, rest = split_row(line)
            spread(rows, f"T{number}", "2011", label, cells(rest, len(geos)), geos, (unit,) * len(geos), t)

    t = title_of("37")
    heading = next(line for line in lines if line.startswith("TAB.37"))
    headers = (
        "Immeuble d'habitation",
        "Villa ou étage de villa",
        "Maison traditionnelle (Haouch)",
        "Construction précaire",
        "Autre",
        "Total",
    )
    for line in block_after(heading, 7):
        label, rest = split_row(line)
        values = cells(rest, 6)
        if len(values) != 6:
            raise SystemExit((line, values))
        for header, value in zip(headers, values):
            add(rows, "T37", f"{PARENT}, {header}" if header != "Total" else PARENT, "2011", label, value, "DA", t)

    t = title_of("41")
    sizes = ("1 à 2 p", "3 à 4 p", "5 à 6 p", "7 à 8 p", "9 p et +", "Total")
    for line in block_after("TAB.41 : Répartition de la dépense mensuelle moyenne des ménages", 9):
        label, rest = split_row(line)
        values = cells(rest, 7)
        if len(values) != 7:
            raise SystemExit((line, values))
        for size, value in zip(sizes, values[:6]):
            geo_name = PARENT if size == "Total" else f"{PARENT}, {size}"
            add(rows, "T41", geo_name, "2011", label, value, "DA", t)
        add(rows, "T41", PARENT, "2011", f"{label}, Rapport", values[6], "rapport", t)

    t = title_of("42")
    for line, label in (
        ("National 49 928 122 274 2,4", "National"),
        ("Urbain 55 718 131 231 2,3", "Urbain"),
        ("Rural 41 846 104 660 2,5", "Rural"),
    ):
        values = cells(line, 3)
        add(rows, "T42", place(label), "2000", "Dépense annuelle moyenne par tête", values[0], "DA", t)
        add(rows, "T42", place(label), "2011", "Dépense annuelle moyenne par tête", values[1], "DA", t)
    ratio = cells("Rural/Urbain 75,1% 79,8%", 2)
    add(rows, "T42", PARENT, "2000", "Rural/Urbain", ratio[0], "%", t)
    add(rows, "T42", PARENT, "2011", "Rural/Urbain", ratio[1], "%", t)

    t = title_of("43")
    for line in block_after("TAB.43 : Répartition de la dépense annuelle moyenne par tête", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Total"
        values = cells(line[len(label):], 6)
        add(rows, "T43", place("Urbain"), "2011", label, values[0], "DA", t)
        add(rows, "T43", place("Urbain"), "2011", f"{label}, Rapport", values[1], "%", t)
        add(rows, "T43", place("Rural"), "2011", label, values[2], "DA", t)
        add(rows, "T43", place("Rural"), "2011", f"{label}, Rapport", values[3], "rapport", t)
        add(rows, "T43", PARENT, "2011", label, values[4], "DA", t)
        add(rows, "T43", PARENT, "2011", f"{label}, Rapport", values[5], "rapport", t)

    t = title_of("44")
    for line in block_after("TAB.44 : Evolution de la dépense annuelle moyenne par tête par quintile", 6):
        label = " ".join(line.split(" ")[:2]) if line.startswith("Quintile") else "Total"
        values = cells(line[len(label):], 5)
        add(rows, "T44", PARENT, "2000", label, values[0], "DA", t)
        add(rows, "T44", PARENT, "2000", f"{label}, Rapport", values[1], "%", t)
        add(rows, "T44", PARENT, "2011", label, values[2], "DA", t)
        add(rows, "T44", PARENT, "2011", f"{label}, Rapport", values[3], "rapport", t)

    t = title_of("49")
    heading = next(line for line in lines if line.startswith("TAB.49"))
    for line in block_after(heading, 9):
        label, rest = split_row(line)
        values = cells(rest, 4)
        add(rows, "T49", place("Urbain"), "2011", label, values[0], "DA", t)
        add(rows, "T49", place("Rural"), "2011", label, values[1], "DA", t)
        add(rows, "T49", PARENT, "2011", label, values[2], "DA", t)
        add(rows, "T49", PARENT, "2011", f"{label}, Urbain/Rural", values[3], "rapport", t)

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="T15", geo=PARENT, category="Dépense annuelle totale", value=4489.5),
        find(table="T15", geo=PARENT, category="Dépense moyenne par ménage, mensuelle", value=59716),
        find(table="T15", geo=f"{PARENT}, Urbain", category="Dépense moyenne par tête, mensuelle", value=10936),
        find(table="T16", geo=PARENT, category="Quintile 1", value=377.3),
        find(table="T16", geo=f"{PARENT}, Urbain", category="Quintile 5", value=1409.9),
        find(table="T17", category="Quintile 1", geo=PARENT, value=8.4, unit="milliards de DA"),
        find(table="T17", geo=PARENT, category="Total", value=100),
        find(table="T18", geo=f"{PARENT}, Urbain", category="Quintile 5", value=77.1),
        find(table="T19", category="Alimentation & boissons", geo=PARENT, value=1875.3),
        find(table="T19", category="Alimentation & boissons", geo=PARENT, value=41.8, unit="%"),
        find(table="T19", category="Logements & charges", geo=PARENT, value=20.4, unit="%"),
        find(table="T20", geo=PARENT, category="Alimentation & boissons", value=1875.4),
        find(table="T20", geo=f"{PARENT}, Quintile 1", category="Alimentation & boissons", value=202.4),
        find(table="T22", geo=f"{PARENT}, Quintile 1", category="Alimentation & boissons", value=53.7),
        find(table="T22", geo=f"{PARENT}, Quintile 5", category="Transport & communications", value=19.1),
        find(table="T23", geo=PARENT, year="2000", category="National", value=1531.4),
        find(table="T24", year="2011", category="Quintile 5", value=1828.2),
        find(table="T25", geo=f"{PARENT}, Urbain", year="2011", category="Quintile 1, Valeur", value=212.9),
        find(table="T26", geo=f"{PARENT}, Rural", year="2000", category="Ensemble, Valeur", value=535.8),
        find(table="T27", year="2000", category="Logements & charges", value=13.5),
        find(table="T27", year="2011", category="Alimentation & boissons", value=41.8),
        find(table="T28", category="5 à 6 personnes", geo=PARENT, value=1731.7),
        find(table="T31", category="Propriétaire ou copropriétaire", geo=f"{PARENT}, Rural", value=1041.5),
        find(table="T32", geo=PARENT, year="2011", value=59716),
        find(table="T33", geo=f"{PARENT}, Rural", category="Quintile 2", value=41777),
        find(table="T37", geo=f"{PARENT}, Construction précaire", category="Accession à la propriété", value=None) if False else find(table="T37", category="Logé gratuitement", geo=f"{PARENT}, Construction précaire", value=69980),
        find(table="T40", category="Alimentation", geo=PARENT, value=24945),
        find(table="T40", category="Alimentation", geo=f"{PARENT}, Rural", value=24926),
        find(table="T41", category="Alimentation", geo=f"{PARENT}, 1 à 2 p", value=16345),
        find(table="T41", category="Alimentation", geo=f"{PARENT}, 9 p et +", value=33650),
        find(table="T42", category="Rural/Urbain", year="2000", value=75.1),
        find(table="T49", category="Total", geo=f"{PARENT}, Rural", value=104651),
        find(table="T49", category="Total", geo=PARENT, value=122271),
        find(table="T49", category="Santé", geo=PARENT, value=5833),
    ]
    for index, hit in enumerate(checks):
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:2]}")
    for row in rows:
        if row["value"] is None:
            raise SystemExit(row)
        low = row["category"].lower()
        if "coefficient" in low or "multiplicateur" in low:
            raise SystemExit(row)
    amounts = [row for row in rows if row["unit"] not in {"%", "rapport"}]
    shares = [row for row in rows if row["unit"] in {"%", "rapport"}]

    def dump(path, records, prefix):
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for number, row in enumerate(records, start=1):
                body = {
                    "id": f"DZ-CONS-2011-{prefix}-{number}",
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
        print(path.name, len(records), flush=True)

    dump(ROOT / "dz_cons2011.jsonl", amounts, "A")
    dump(ROOT / "dz_cons2011_share.jsonl", shares, "S")


if __name__ == "__main__":
    main()
