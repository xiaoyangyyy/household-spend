# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.ons.dz/IMG/pdf/Donnee_statistique_Avril_2013_TER3_1_.pdf"
PAGE = "https://www.ons.dz/spip.php?rubrique200"
reader = PdfReader(ROOT / "_probe" / "dz_enq2011.pdf")
NUM = re.compile(r"\d{1,3}(?: \d{3})+(?:,\d+)?|\d+,\d+|\d+")
GROUPS = (
    "Alimentation & boissons",
    "Habillement & chaussures",
    "Logements & charges",
    "Meubles & articles ménagers",
    "Santé & hygiène corporelle",
    "Transport & communications",
    "Education, culture & loisirs",
    "Produits divers & autres dépenses",
    "Prod. divers & autres dépenses",
    "Ensemble",
    "Total",
)
DECILES = tuple(f"Décile {i}" for i in range(1, 11)) + ("Ensemble",)
ROW_LABELS = tuple(f"Décile {i}" for i in range(10, 0, -1)) + ("Ensemble",)


def lines_of():
    rows = []
    for page in reader.pages:
        text = page.extract_text() or ""
        text = text.replace("\u202f", " ").replace("\u00a0", " ")
        for raw in text.splitlines():
            line = re.sub(r"\s+", " ", raw).strip()
            if line:
                rows.append(line)
    return rows


def nums(text):
    tokens = re.findall(r"\d+,\d+|\d+", text)
    values = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if "," in token:
            values.append(float(token.replace(",", ".")))
            index += 1
            continue
        if (
            token != "100"
            and index + 1 < len(tokens)
            and re.fullmatch(r"\d{3}(?:,\d+)?", tokens[index + 1])
            and len(token) <= 3
        ):
            whole, decimal = (tokens[index + 1].split(",", 1) + [""])[:2]
            joined = token + whole
            index += 2
            if decimal:
                values.append(float(f"{joined}.{decimal}"))
                continue
            if len(joined) <= 4 and index < len(tokens) and re.fullmatch(r"\d{3}", tokens[index]):
                joined += tokens[index]
                index += 1
            values.append(int(joined))
        else:
            values.append(int(token))
            index += 1
    return values


def rest(line, label):
    return nums(line.split(label, 1)[1])


means = []
shares = []


def add(bucket, table, geo, year, category, value, unit, statistic):
    bucket.append({
        "id": f"DZ-EDC-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "ons-edc",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Office National des Statistiques",
        "text_language": "fr",
    })


def add_pair(table, geo, values, unit, statistic, category="Dépense annuelle"):
    for year, amount, share in zip(("2000", "2011"), values[0::2], values[1::2]):
        add(means, table, geo, year, category, amount, unit, statistic)
        add(shares, table, geo, year, category, share, "%", statistic)


lines = lines_of()
table = ""
blocks = {key: [] for key in ("T5", "T7", "T8", "T12", "T13", "T14", "T16", "T17", "T18", "T26A", "T26B", "T26C", "T27A", "T27B", "T27C", "T28A", "T28B", "T28C")}
stat = {
    "T1": "Tab. n°1 Evolution des dépenses des ménages par dispersion entre 2000 et 2011",
    "T2": "Tab. n°2 Répartition et structure des dépenses totales annuelles des ménages selon la dispersion et les groupes de produits",
    "T3": "Tab. n°3 Evolution des dépenses annuelles totales entre 2000 et 2011 selon les groupes de produits",
    "T5": "Tab. n°5 Evolution des dépenses annuelles par décile entre 2000 et 2011",
    "T6": "Tab. n°6 Evolution des dépenses annuelles selon la catégorie de population entre 2000 et 2011",
    "T7": "Tab. n°7 Evolution des dépenses annuelles des ménages par décile entre 2000 et 2011 : URBAIN",
    "T8": "Tab. n°8 Evolution des dépenses annuelles des ménages par décile entre 2000 et 2011 : RURAL",
    "T9": "Tab. n°9 Structure en % des dépenses annuelles selon les déciles et les groupes de produits",
    "T11": "Tab. n°11 Evolution de la dépense annuelle moyenne par ménage selon la dispersion entre 2000 et 2011",
    "T12": "Tab. n°12 Evolution de la dépense annuelle moyenne par ménage selon les déciles : NATIONAL",
    "T13": "Tab. n°13 Evolution de la dépense annuelle moyenne par ménage selon les déciles : URBAIN",
    "T14": "Tab. n°14 Evolution de la dépense annuelle moyenne par ménage selon les déciles : RURAL",
    "T15": "Tab. n°15 Evolution de la dépense annuelle moyenne par tête selon la dispersion entre 2000 et 2011",
    "T16": "Tab. n°16 Evolution de la dépense annuelle moyenne par tête : NATIONAL",
    "T17": "Tab. n°17 Evolution de la dépense annuelle moyenne par tête : URBAIN",
    "T18": "Tab. n°18 Evolution de la dépense annuelle moyenne par tête : RURAL",
    "T19": "Tab. n°19 Evolution des dépenses annuelles alimentaires",
    "T20": "Tab. n°20 Part de la dépense alimentaire dans la dépense globale",
    "T26": "Tab. n°26 Répartition des dépenses globales par groupes de produits, déciles et dispersion",
    "T27": "Tab. n°27 Structure en ligne des dépenses globales par groupes de produits, déciles et dispersion",
    "T28": "Tab. n°28 Structure en colonne des dépenses globales par groupes de produits, déciles et dispersion",
}

for line in lines:
    if "26.A" in line:
        table = "T26A"
    elif "26.B" in line:
        table = "T26B"
    elif "26.C" in line:
        table = "T26C"
    elif "27.A" in line:
        table = "T27A"
    elif "27.B" in line:
        table = "T27B"
    elif "27.C" in line:
        table = "T27C"
    elif "28.A" in line:
        table = "T28A"
    elif "28.B" in line:
        table = "T28B"
    elif "28.C" in line:
        table = "T28C"
    else:
        found = re.match(r"Tab\. n° ?(\d+)", line)
        if found:
            number = found.group(1)
            if number == "7":
                table = "T7FILL"
            elif number == "12":
                table = "T12FILL"
            elif number not in {"8", "13", "14"}:
                table = f"T{number}"

    if table == "T1" and line.startswith(("Urbain ", "Rural ", "National ")):
        label = line.split(" ", 1)[0]
        values = rest(line, label)[:-1]
        add_pair("T1", label, values, "milliards de DA", stat["T1"])
    elif table == "T2" and line.startswith(GROUPS):
        label = next(name for name in GROUPS if line.startswith(name))
        values = rest(line, label)
        for geo, amount, share in zip(("Urbain", "Rural", "Ensemble"), values[0::2], values[1::2]):
            add(means, "T2", geo, "2011", label, amount, "milliards de DA", stat["T2"])
            add(shares, "T2", geo, "2011", label, share, "%", stat["T2"])
    elif table == "T3" and line.startswith(GROUPS):
        label = next(name for name in GROUPS if line.startswith(name))
        values = rest(line, label)[:2]
        for year, value in zip(("2000", "2011"), values):
            add(shares, "T3", "Ensemble", year, label, value, "%", stat["T3"])
    elif table == "T5" and line.startswith(ROW_LABELS):
        label = next(name for name in ROW_LABELS if line.startswith(name))
        values = rest(line, label)
        blocks["T5"].append((label, values))
    elif table == "T6" and (line.startswith("50%") or line.startswith("Ensemble")):
        if "moins" in line:
            label = "50% de la population la moins aisée"
        elif line.startswith("50%"):
            label = "50% de la population la plus aisée"
        else:
            label = "Ensemble"
        add_pair("T6", label, nums(line)[-4:], "milliards de DA", stat["T6"])
    elif table == "T7FILL" and line.startswith(ROW_LABELS):
        label = next(name for name in ROW_LABELS if line.startswith(name))
        key = "T7" if len(blocks["T7"]) < 11 else "T8"
        blocks[key].append((label, rest(line, label)))
    elif table == "T9" and line.startswith(GROUPS):
        label = next(name for name in GROUPS if line.startswith(name))
        for geo, value in zip(DECILES, rest(line, label)):
            add(shares, "T9", geo, "2011", label, value, "%", stat["T9"])
    elif table == "T11" and line.startswith(("Urbain ", "Rural ", "National ")):
        label = line.split(" ", 1)[0]
        amount_2000, amount_2011 = rest(line, label)[:2]
        add(means, "T11", label, "2000", "Dépense annuelle moyenne par ménage", amount_2000, "DA", stat["T11"])
        add(means, "T11", label, "2011", "Dépense annuelle moyenne par ménage", amount_2011, "DA", stat["T11"])
    elif table == "T12FILL" and line.startswith(ROW_LABELS):
        label = next(name for name in ROW_LABELS if line.startswith(name))
        key = "T12" if len(blocks["T12"]) < 11 else "T13" if len(blocks["T13"]) < 11 else "T14"
        blocks[key].append((label, rest(line, label)[:2]))
    elif table == "T15" and line.startswith(("National ", "Urbain ", "Rural ", "Rural/Urbain ")):
        label = "Rural/Urbain" if line.startswith("Rural/Urbain") else line.split(" ", 1)[0]
        values = rest(line, label)
        if label == "Rural/Urbain":
            for year, value in zip(("2000", "2011"), values):
                add(shares, "T15", label, year, "Dépense annuelle moyenne par tête", value, "%", stat["T15"])
        else:
            for year, value in zip(("2000", "2011"), values):
                add(means, "T15", label, year, "Dépense annuelle moyenne par tête", value, "DA", stat["T15"])
    elif table == "T16" and line.startswith(ROW_LABELS):
        label = next(name for name in ROW_LABELS if line.startswith(name))
        values = rest(line, label)
        if len(values) == 5:
            values = values[:4]
        key = "T16" if len(blocks["T16"]) < 11 else "T17" if len(blocks["T17"]) < 11 else "T18"
        blocks[key].append((label, values))
    elif table == "T19" and line.startswith(("Urbain ", "Rural ", "National ")):
        label = line.split(" ", 1)[0]
        add_pair("T19", label, rest(line, label), "milliards de DA", stat["T19"], "Alimentation & boissons")
    elif table == "T20" and line.startswith(("Urbain ", "Rural ", "Ensemble ")):
        label = line.split(" ", 1)[0]
        for year, value in zip(("2000", "2011"), rest(line, label)):
            add(shares, "T20", label, year, "Alimentation & boissons", value, "%", stat["T20"])
    elif table in ("T26A", "T26B", "T26C", "T27A", "T27B", "T27C", "T28A", "T28B", "T28C") and line.startswith(GROUPS):
        label = next(name for name in GROUPS if line.startswith(name))
        blocks[table].append((label, rest(line, label)))

for label, values in blocks["T5"]:
    if len(values) == 6:
        for year, amount, share, cumulative in (
            ("2000", values[0], values[1], values[2]),
            ("2011", values[3], values[4], values[5]),
        ):
            add(means, "T5", label, year, "Dépense annuelle", amount, "milliards de DA", stat["T5"])
            add(shares, "T5", label, year, "Dépense annuelle", share, "%", stat["T5"])
            add(shares, "T5", label, year, "Dépense annuelle cumulée", cumulative, "%", stat["T5"])
    else:
        add_pair("T5", label, values, "milliards de DA", stat["T5"])
for table, geo in (("T7", "Urbain"), ("T8", "Rural")):
    for label, values in blocks[table]:
        add_pair(table, f"{geo}, {label}", values, "milliards de DA", stat[table])
for table in ("T12", "T13", "T14"):
    for label, values in blocks[table]:
        for year, amount in zip(("2000", "2011"), values):
            add(means, table, label, year, "Dépense annuelle moyenne par ménage", amount, "DA", stat[table])
for table in ("T16", "T17", "T18"):
    for label, values in blocks[table]:
        for year, amount, rapport in zip(("2000", "2011"), values[0::2], values[1::2]):
            add(means, table, label, year, "Dépense annuelle moyenne par tête", amount, "DA", stat[table])
            add(shares, table, label, year, "Rapport à la moyenne", rapport, "%", stat[table])
for part, geo in (("A", "National"), ("B", "Urbain"), ("C", "Rural")):
    for label, values in blocks[f"T26{part}"]:
        for decile, amount in zip(DECILES, values):
            add(means, "T26", f"{geo}, {decile}", "2011", label, amount, "millions de DA", stat["T26"])
    for label, values in blocks[f"T27{part}"]:
        for decile, share in zip(DECILES, values):
            add(shares, "T27", f"{geo}, {decile}", "2011", label, share, "%", stat["T27"])
    for label, values in blocks[f"T28{part}"]:
        for decile, share in zip(DECILES, values):
            add(shares, "T28", f"{geo}, {decile}", "2011", label, share, "%", stat["T28"])

by_mean = {(row["table"], row["geo"], row["year"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["year"], row["category"]): row["value"] for row in shares}
assert by_mean[("T1", "National", "2011", "Dépense annuelle")] == 4489.5
assert by_mean[("T2", "Ensemble", "2011", "Alimentation & boissons")] == 1875.3
assert by_share[("T2", "Ensemble", "2011", "Alimentation & boissons")] == 41.8
assert by_share[("T3", "Ensemble", "2000", "Logements & charges")] == 13.5
assert by_mean[("T5", "Décile 10", "2011", "Dépense annuelle")] == 1167.2
assert by_mean[("T6", "Ensemble", "2000", "Dépense annuelle")] == 1351.4
assert by_mean[("T7", "Urbain, Ensemble", "2011", "Dépense annuelle")] == 3194.1
assert by_mean[("T8", "Rural, Ensemble", "2000", "Dépense annuelle")] == 535.8
assert by_share[("T9", "Ensemble", "2011", "Alimentation & boissons")] == 41.8
assert by_mean[("T11", "National", "2011", "Dépense annuelle moyenne par ménage")] == 716591
assert by_mean[("T12", "Ensemble", "2011", "Dépense annuelle moyenne par ménage")] == 716591
assert by_mean[("T13", "Ensemble", "2011", "Dépense annuelle moyenne par ménage")] == 746585
assert by_mean[("T14", "Ensemble", "2011", "Dépense annuelle moyenne par ménage")] == 652003
assert by_mean[("T15", "National", "2011", "Dépense annuelle moyenne par tête")] == 122274
assert by_share[("T15", "Rural/Urbain", "2000", "Dépense annuelle moyenne par tête")] == 75.1
assert by_mean[("T16", "Ensemble", "2011", "Dépense annuelle moyenne par tête")] == 122274
assert by_share[("T16", "Décile 1", "2011", "Rapport à la moyenne")] == 35.0
assert by_mean[("T19", "National", "2011", "Alimentation & boissons")] == 1875.4
assert by_share[("T20", "Ensemble", "2011", "Alimentation & boissons")] == 41.8
assert by_mean[("T26", "National, Ensemble", "2011", "Alimentation & boissons")] == 1875368
assert by_mean[("T26", "National, Ensemble", "2011", "Ensemble")] == 4489524
assert by_share[("T27", "National, Décile 10", "2011", "Transport & communications")] == 51.9
assert by_share[("T28", "Urbain, Ensemble", "2011", "Alimentation & boissons")] == 40.1
values = [row["value"] for row in means + shares]
assert 51988 not in values and 6265110 not in values and 6275110 not in values
assert len(blocks["T7"]) == 11 and len(blocks["T12"]) == 11 and len(blocks["T16"]) == 11
assert len(blocks["T26A"]) == 9 and len(blocks["T28C"]) == 9
for name, rows in (("dz_edc.jsonl", means), ("dz_edc_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
