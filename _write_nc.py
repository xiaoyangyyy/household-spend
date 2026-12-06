# -*- coding: utf-8 -*-
"""New Caledonia ISEE Budget des familles 2019-2020 expenditure tables."""
import json
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
PROBE = ROOT / "_probe"
PARENT = "Nouvelle-Calédonie"
PAGE = "https://www.isee.nc/consommation-inflation"
YEAR = "2019-2020"
AUTHORITY = "ISEE"
SOURCE = "isee-bdf"

FILES = {
    "DM": PROBE / "bdf2019-depenses-monetaires.xls",
    "AG": PROBE / "bdf2019-depenses-monetaires-agregrees.xls",
    "DT": PROBE / "bdf2019-depenses-monetaires-detaillees.xls",
    "AC": PROBE / "bdf2019-autoconsommation.xls",
}
URLS = {
    "DM": "https://www.isee.nc/sites/default/files/2026-01/bdf2019-depenses-monetaires.xls",
    "AG": "https://www.isee.nc/sites/default/files/2026-01/bdf2019-depenses-monetaires-agregrees.xls",
    "DT": "https://www.isee.nc/sites/default/files/2026-01/bdf2019-depenses-monetaires-detaillees.xls",
    "AC": "https://www.isee.nc/sites/default/files/2026-01/bdf2019-autoconsommation.xls",
}
SLUGS = {
    "Age personne de référence": "age",
    "Communauté d'appartenance": "communaute",
    "CSP": "csp",
    "Statut d'occupation du logement": "statut",
    "Type de ménage": "type",
    "Taille du ménage": "taille",
    "Revenu mensuel monétaire": "revenu",
    "Quintile de niveau de vie": "quintile",
}


def clean(value):
    if isinstance(value, float) and value == int(value) and abs(value) < 1e15:
        return str(int(value))
    text = str(value).replace("\xa0", " ").replace("\r", " ").replace("\n", " ").strip()
    return text


def as_number(value):
    if value == "" or isinstance(value, str):
        return None
    number = float(value)
    if number != number:
        return None
    number = round(number, 10)
    if abs(number - round(number)) < 1e-9:
        return int(round(number))
    return number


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
        .replace("û", "u")
        .replace("ç", "c")
    )


def skip_label(label):
    low = fold(label)
    if low.startswith("nombre"):
        return True
    if low.startswith("unite") or low.startswith("*"):
        return True
    if "transfert" in low:
        return True
    if "remboursement" in low:
        return True
    if "impot" in low or "taxe" in low:
        return True
    if "gros travaux" in low:
        return True
    return False


def is_ensemble(label):
    return fold(label) in {"ensemble", "ensemble "}


class Writer:
    def __init__(self):
        self.amounts = []
        self.shares = []
        self.seen = set()

    def add(self, prefix, table, geo, category, value, unit, statistic, source_url):
        if value is None or category == "" or unit == "":
            return
        if skip_label(category):
            return
        bucket = self.shares if unit == "%" else self.amounts
        key = (table, geo, category, unit, statistic, value)
        if key in self.seen:
            return
        self.seen.add(key)
        bucket.append(
            {
                "prefix": prefix,
                "table": table,
                "geo": geo,
                "category": category,
                "value": value,
                "unit": unit,
                "statistic": statistic,
                "source_url": source_url,
            }
        )


def sheet_title(sheet):
    for row in range(min(3, sheet.nrows)):
        text = clean(sheet.cell_value(row, 0))
        if text:
            return text
    return sheet.name


def titles_above(sheet, header, columns):
    found = []
    search_cols = []
    for col in columns:
        search_cols.append(col)
        if col - 1 >= 0:
            search_cols.append(col - 1)
    for row in range(header - 1, max(-1, header - 6), -1):
        for col in search_cols:
            text = clean(sheet.cell_value(row, col))
            low = fold(text)
            if not text:
                continue
            if low.startswith("source") or "mise a jour" in low or low == "nature de la depense":
                continue
            if text not in found:
                found.append(text)
    return found


def unit_from_line(text):
    part = text.split(":", 1)[-1].strip()
    part = part.split(",")[0].strip()
    return part


def parse_nature_blocks(book_code, book, out):
    for sheet in book.sheets():
        if sheet.name == "Sommaire" or sheet.name not in SLUGS:
            continue
        slug = SLUGS[sheet.name]
        title = sheet_title(sheet)
        header_rows = []
        for row in range(sheet.nrows):
            if fold(clean(sheet.cell_value(row, 0))) == "nature de la depense":
                header_rows.append(row)
        for index, header in enumerate(header_rows):
            end = header_rows[index + 1] if index + 1 < len(header_rows) else sheet.nrows
            classes = []
            for col in range(sheet.ncols):
                text = clean(sheet.cell_value(header, col))
                if text and fold(text) != "nature de la depense":
                    classes.append((col, text))
            runs = []
            for col, name in classes:
                if not runs or col != runs[-1][-1][0] + 1:
                    runs.append([])
                runs[-1].append((col, name))
            for run_index, run in enumerate(runs):
                first_col = run[0][0]
                label_col = 0
                for look in range(header, min(end, header + 4)):
                    found = False
                    for col in range(first_col - 1, -1, -1):
                        sample = clean(sheet.cell_value(look, col))
                        if sample and fold(sample) != "nature de la depense":
                            label_col = col
                            found = True
                            break
                        if fold(clean(sheet.cell_value(header, col))) == "nature de la depense":
                            label_col = col
                            found = True
                            break
                    if found:
                        break
                columns = [label_col] + [col for col, _name in run]
                titles = titles_above(sheet, header, columns)
                unit_line = ""
                for row in range(header + 1, end):
                    for col in columns:
                        text = clean(sheet.cell_value(row, col))
                        if fold(text).startswith("unite"):
                            unit_line = text
                            break
                    if unit_line:
                        break
                joined = " ".join(titles)
                low = fold(joined)
                if "coeff" in low:
                    unit = "%"
                    kind = "coef"
                else:
                    unit = unit_from_line(unit_line) if unit_line else ""
                    if "par uc" in low:
                        kind = "uc"
                    elif "par menage" in low:
                        kind = "menage"
                    elif unit == "%":
                        kind = "coef"
                    else:
                        kind = "mensuelles"
                if not unit:
                    raise SystemExit(f"no unit {sheet.name} header {header} run {run_index}")
                labels = []
                pending = []
                for row in range(header + 1, end):
                    label = clean(sheet.cell_value(row, label_col))
                    if not label or fold(label) == "nature de la depense":
                        continue
                    if fold(label).startswith("unite") or fold(label).startswith("nombre") or label.startswith("*"):
                        continue
                    labels.append(label)
                    pending.append(row)
                drop_ensemble = any(skip_label(label) for label in labels)
                statistic = "; ".join([title] + titles)
                table = f"{book_code}-{slug}-{kind}"
                for row in pending:
                    label = clean(sheet.cell_value(row, label_col))
                    if drop_ensemble and is_ensemble(label):
                        continue
                    if skip_label(label):
                        continue
                    for col, class_name in run:
                        value = as_number(sheet.cell_value(row, col))
                        if value is None:
                            continue
                        geo = PARENT if is_ensemble(class_name) else f"{PARENT}, {class_name}"
                        out.add(book_code, table, geo, label, value, unit, statistic, URLS[book_code])


def parse_chiffres(book, out):
    sheet = book.sheet_by_name("Dépenses")
    header = clean(sheet.cell_value(6, 4))
    if "Consommation" not in header:
        raise SystemExit(header)
    title = sheet_title(sheet)
    section = ""
    for row in range(7, sheet.nrows):
        left = clean(sheet.cell_value(row, 0))
        kind = clean(sheet.cell_value(row, 1))
        if fold(left).startswith("unite"):
            break
        if left and not is_ensemble(left):
            section = left
        value = as_number(sheet.cell_value(row, 4))
        if value is None:
            continue
        if is_ensemble(left):
            geo = PARENT
            statistic = f"{title}; Ensemble; {header}"
            table = "DM-ensemble"
        elif kind:
            geo = f"{PARENT}, {kind}"
            statistic = f"{title}; {section}; {header}"
            table = "DM-" + section.split("-", 1)[0].strip()
        else:
            continue
        out.add("DM", table, geo, header, value, "milliers de F.CFP", statistic, URLS["DM"])


def parse_top(book, out):
    specs = {
        "alimentaire": "Dépense alimentaire",
        "non alimentaires": "Dépense non alimentaire",
    }
    for sheet_name, share_name in specs.items():
        sheet = book.sheet_by_name(sheet_name)
        title = sheet_title(sheet)
        for row in range(8, sheet.nrows):
            label = clean(sheet.cell_value(row, 2))
            if not label:
                left = clean(sheet.cell_value(row, 0))
                if fold(left).startswith("unite"):
                    break
                if left and fold(left) not in {"total alimentaire"} and "depense totale" in fold(left):
                    continue
                label = left
            if not label or fold(label).startswith("unite"):
                continue
            if "depense totale" in fold(label) and not clean(sheet.cell_value(row, 2)):
                continue
            if skip_label(label):
                continue
            code = clean(sheet.cell_value(row, 1))
            category = f"{code} {label}".strip() if code else label
            amount = as_number(sheet.cell_value(row, 3))
            total_share = as_number(sheet.cell_value(row, 4))
            part_share = as_number(sheet.cell_value(row, 5))
            statistic = title
            table = "TOP-" + ("alim" if sheet_name == "alimentaire" else "nonalim")
            out.add("DM", table, PARENT, category, amount, "milliers de F.CFP", statistic, URLS["DM"])
            out.add("DM", table, PARENT, f"{category}, Dépense totale", total_share, "%", statistic, URLS["DM"])
            out.add("DM", table, PARENT, f"{category}, {share_name}", part_share, "%", statistic, URLS["DM"])


def parse_lieux(book, out):
    sheet = book.sheet_by_name("lieux d'achat")
    title = sheet_title(sheet)
    for row in range(9, 19):
        store = clean(sheet.cell_value(row, 0))
        share_store = clean(sheet.cell_value(row, 6))
        amount = as_number(sheet.cell_value(row, 1))
        share = as_number(sheet.cell_value(row, 7))
        out.add("DM", "LIEU-mag", PARENT, store, amount, "milliers de F.CFP", f"{title}; Dépenses alimentaires totales réparties par type de magasin", URLS["DM"])
        out.add("DM", "LIEU-mag", PARENT, share_store, share, "%", f"{title}; Part des dépenses réparties par type de produits et de magasin; Alimentaires", URLS["DM"])
    headers = []
    for col in range(1, sheet.ncols):
        headers.append((col, clean(sheet.cell_value(24, col))))
    statistic = f"{title}; Dépenses alimentaires détaillées totales par produits et par type de magasin"
    for row in range(25, sheet.nrows):
        product = clean(sheet.cell_value(row, 0))
        if not product or fold(product).startswith("unite"):
            if fold(product).startswith("unite"):
                break
            continue
        for col, store in headers:
            if not store:
                continue
            value = as_number(sheet.cell_value(row, col))
            out.add("DM", "LIEU-detail", PARENT, f"{product}, {store}", value, "%", statistic, URLS["DM"])


def main():
    out = Writer()
    parse_chiffres(xlrd.open_workbook(FILES["DM"]), out)
    parse_top(xlrd.open_workbook(FILES["DM"]), out)
    parse_lieux(xlrd.open_workbook(FILES["DM"]), out)
    parse_nature_blocks("AG", xlrd.open_workbook(FILES["AG"]), out)
    parse_nature_blocks("DT", xlrd.open_workbook(FILES["DT"]), out)
    parse_nature_blocks("AC", xlrd.open_workbook(FILES["AC"]), out)

    def find(records, **wanted):
        hits = []
        for record in records:
            if all(record[key] == value for key, value in wanted.items()):
                hits.append(record)
        return hits

    amounts = out.amounts
    shares = out.shares
    checks = [
        find(amounts, table="DM-ensemble", category="De Consommation", value=25461603),
        find(amounts, table="DM-1", geo="Nouvelle-Calédonie, Moins de 30 ans", value=1781163),
        find(amounts, table="AG-age-mensuelles", geo="Nouvelle-Calédonie, Moins de 30 ans", category="01 - Produits alimentaires", value=293930),
        find(amounts, table="AG-age-mensuelles", geo=PARENT, category="01 - Produits alimentaires", value=5175645),
        find(amounts, table="DT-age-mensuelles", geo="Nouvelle-Calédonie, Moins de 30 ans", category="01-Pain et céréales, produits à base de céréales (yc pâtisserie, riz, pâtes)", value=67501),
        find(amounts, table="DT-communaute-mensuelles", geo="Nouvelle-Calédonie, Kanak", category="12-Dépenses divers des personnes vivant hors du domicile au moins un jour par semaine", value=0),
        find(amounts, table="AC-age-mensuelles", geo=PARENT, category="Fruits", value=149501),
        find(amounts, table="AC-age-mensuelles", geo=PARENT, category="Ensemble", value=1155845),
        find(amounts, table="AC-age-menage", geo="Nouvelle-Calédonie, Moins de 30 ans", category="Fruits", value=1100, unit="F.CFP"),
        find(amounts, table="TOP-alim", category="11111 Restaurants", value=682630),
        find(amounts, table="TOP-nonalim", value=2061234),
        find(amounts, table="LIEU-mag", category="Hypermarché (grandes surfaces)", value=1216005),
        find(amounts, table="DT-csp-mensuelles", geo="Nouvelle-Calédonie, Agriculteurs, artisans, commerçants, chefs d'ent.", value=90356.628),
        find(shares, table="LIEU-detail", category="Restaurants, snacks, Hypermarché", value=0),
        find(shares, table="AG-taille-coef", geo="Nouvelle-Calédonie, 1 personne", category="01 - Produits alimentaires", value=26.0058639748),
    ]
    for index, hit in enumerate(checks):
        if len(hit) != 1:
            sample = [record["table"] + " | " + record["category"][:60] for record in amounts if record["table"].startswith("DM")][:12]
            raise SystemExit(f"check failed {index} {len(hit)} {sample}")
    food_share = find(
        shares,
        table="AG-age-coef",
        geo="Nouvelle-Calédonie, Moins de 30 ans",
        category="01 - Produits alimentaires",
    )
    if len(food_share) != 1 or abs(food_share[0]["value"] - 14.6906384353) > 1e-9:
        raise SystemExit(food_share)
    for record in amounts + shares:
        low = fold(record["category"])
        if any(word in low for word in ("transfert", "remboursement", "impot", "taxe", "gros travaux", "nombre total")):
            raise SystemExit(record)
        if record["unit"] in {"nbre", "UC"}:
            raise SystemExit(record)
    ensemble_bad = [
        record
        for record in amounts
        if record["table"].startswith(("AG-", "DT-")) and is_ensemble(record["category"])
    ]
    if ensemble_bad:
        raise SystemExit(ensemble_bad[:2])
    rent_back = find(
        amounts,
        table="DT-statut-mensuelles",
        geo="Nouvelle-Calédonie, Remboursant",
        category="04-Loyers des locataires résidence principale",
    )
    if len(rent_back) != 1:
        raise SystemExit("housing tenure class was treated as a non-expenditure label")

    def dump(path, records, prefix):
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for number, record in enumerate(records, start=1):
                body = {
                    "id": f"NC-BDF-2019-{prefix}-{number}",
                    "geo": record["geo"],
                    "year": YEAR,
                    "category": record["category"],
                    "value": record["value"],
                    "unit": record["unit"],
                    "statistic": record["statistic"],
                    "source": SOURCE,
                    "table": record["table"],
                    "source_url": record["source_url"],
                    "page": PAGE,
                    "authority": AUTHORITY,
                    "text_language": "fr",
                }
                handle.write(json.dumps(body, ensure_ascii=False) + "\n")
        print(path.name, len(records), flush=True)

    dump(ROOT / "nc_bdf2019.jsonl", amounts, "A")
    dump(ROOT / "nc_bdf2019_share.jsonl", shares, "S")
    print("tables", sorted({record["table"] for record in amounts + shares}), flush=True)


if __name__ == "__main__":
    main()
