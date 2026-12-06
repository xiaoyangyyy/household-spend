# -*- coding: utf-8 -*-
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_privater_Haushalte.ods"
PAGE = "https://www.statistik.at/statistiken/bevoelkerung-und-soziales/ausgaben-und-ausstattung-privater-haushalte/ausgaben"
NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
}
T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
X = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"


def printed(text):
    raw = text.strip().replace("\u00a0", " ").replace("\u202f", " ")
    marked = raw.startswith("(") and raw.endswith(")")
    body = raw[1:-1].strip() if marked else raw
    body = "".join(ch for ch in body if not ch.isspace())
    if body.lower() in {"", "-", ".", "..", "–", "x"}:
        return None, False
    if not re.fullmatch(r"-?\d+(,\d+)?", body):
        return None, False
    if "," in body:
        return float(body.replace(",", ".")), marked
    return int(body), marked


def row_cells(row):
    out = []
    for cell in row.findall("table:table-cell", NS):
        repeat = int(cell.get(T + "number-columns-repeated") or "1")
        texts = []
        for node in cell.findall(".//text:p", NS):
            texts.append("".join(node.itertext()))
        value = " ".join(part.strip() for part in texts if part.strip())
        if repeat > 12 and not value:
            continue
        for _ in range(min(repeat, 4)):
            out.append(value)
    return out


def paragraph_text(node):
    chunks = []
    if node.text:
        chunks.append(node.text)
    for child in list(node):
        if child.tag == X + "s":
            chunks.append(" " * int(child.get(X + "c") or "1"))
        elif child.tag == X + "span" and re.fullmatch(r"\d(?:,\s*\d+)*,?", "".join(child.itertext()).strip()):
            pass
        else:
            chunks.append(paragraph_text(child))
        if child.tail:
            chunks.append(child.tail)
    return "".join(chunks)


def cells_expanded(row):
    out = []
    for cell in row.findall("table:table-cell", NS):
        repeat = int(cell.get(T + "number-columns-repeated") or "1")
        span = int(cell.get(T + "number-columns-spanned") or "1")
        texts = []
        for node in cell.findall("text:p", NS):
            texts.append(paragraph_text(node).strip())
        value = " ".join(part for part in texts if part)
        if repeat > 30 and not value:
            break
        width = max(repeat, span)
        out.append(value)
        for _ in range(width - 1):
            out.append("")
        if len(out) > 16:
            break
    return out


def cells_19(row):
    out = []
    for cell in row.findall("table:table-cell", NS):
        repeat = int(cell.get(T + "number-columns-repeated") or "1")
        texts = []
        for node in cell.findall("text:p", NS):
            texts.append(paragraph_text(node).strip())
        value = " ".join(part for part in texts if part)
        if repeat > 12 and not value:
            continue
        for _ in range(min(repeat, 4)):
            out.append(value)
    return out


def cells_office(row):
    out = []
    children = list(row)
    index = 0
    while index < len(children):
        child = children[index]
        repeat = int(child.get(T + "number-columns-repeated") or "1")
        if child.tag == T + "covered-table-cell":
            if repeat > 30:
                break
            out.extend([""] * repeat)
            index += 1
            continue
        if child.tag != T + "table-cell":
            index += 1
            continue
        texts = []
        for node in child.findall("text:p", NS):
            texts.append(paragraph_text(node).strip())
        value = ""
        for part in texts:
            if not part:
                continue
            if value.endswith("-") and part[:1].islower():
                value = value[:-1] + part
            elif value:
                value += " " + part
            else:
                value = part
        value = value.replace("\xa0", " ").replace("\u202f", " ")
        if repeat > 30 and not value:
            break
        span = int(child.get(T + "number-columns-spanned") or "1")
        out.extend([value] * max(span, 1))
        index += 1
        pending = span - 1
        while pending > 0 and index < len(children) and children[index].tag == T + "covered-table-cell":
            pending -= int(children[index].get(T + "number-columns-repeated") or "1")
            index += 1
    return out


def add(rows, **item):
    base = {
        "geo": "Österreich",
        "year": "2024/25",
        "source": "statistik-austria-ke",
        "source_url": URL,
        "page": PAGE,
        "authority": "STATISTIK AUSTRIA",
        "text_language": "de",
    }
    base.update(item)
    rows.append(base)


def emit(rows, table, row_index, code, category, values):
    indent = max(len(code) - 2, 0)
    for col, statistic, unit, text in values:
        value, marked = printed(text)
        if value is None:
            continue
        item = {
            "id": f"AT-KE-{table}-{row_index}-{col}",
            "category_code": code,
            "category": category,
            "indent": indent,
            "statistic": statistic,
            "value": value,
            "unit": unit,
        }
        if marked:
            item["note"] = "()"
        add(rows, **item)


URL_LAND = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Bundeslaender_.ods"
URL_SIZE = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Haushaltsgroesse_.ods"
URL_GEM = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Gemeindegroessenklasse_.ods"
URL_URB = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Grad_der_Verstaedterung.ods"
URL_SL = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Stadt-Land-Typologie.ods"
URL_AGE = "https://www.statistik.at/fileadmin/pages/339/_Monatliche_Verbrauchsausgaben_Alter_Referenzperson.ods"
URL_EDU = "https://www.statistik.at/fileadmin/pages/339/_Monatliche_Verbrauchsausgaben_Schulbildung_Referenzperson.ods"
URL_SEX = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_Geschlecht_Staatsb_Geburtsland.ods"
URL_JOB = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_Erwerbsstatus_Referenzperson.ods"
URL_EH = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_Erwerbstaetigenhaushalte.ods"
URL_PN = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_Pensionistinnenhaushalte.ods"
URL_ONE = "https://www.statistik.at/fileadmin/pages/339/Monatl_Verbrauchsausg_Einpersonenhaushalt.ods"
URL_EM = "https://www.statistik.at/fileadmin/pages/339/Monatl_Verbrauchsausg_EinMehrpershaushalte.ods"
URL_EW = "https://www.statistik.at/fileadmin/pages/339/Monatl_Verbrauchsausg_EinMehr_Erwerb.ods"
URL_MP = "https://www.statistik.at/fileadmin/pages/339/Monatl_Verbrauchsausg_Mehrpershaushalte.ods"
URL_HP = "https://www.statistik.at/fileadmin/pages/339/Monatl_Verbrauchsausg_H_mit_Pers_in_Pension.ods"
URL_PCT = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Ausgabenperzentil.ods"
URL_CMP = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_2019_20_und_2024_25.ods"
URL_19A = "https://www.statistik.at/fileadmin/pages/339/hauptergebnisse_konsumerhebung_-_teil_a.ods"
URL_19B = "https://www.statistik.at/fileadmin/pages/339/hauptergebnisse_Konsumerhebung_-_teil_b.ods"
URL_14 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_2014_15_kapitel1.ods"
URL_14K2 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_2014_15_kapitel2.ods"
URL_14K3 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_2014_15_kapitel3.ods"
URL_14K4 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_2014_15_kapitel_4.ods"
URL_14MORE = "https://www.statistik.at/fileadmin/pages/339/WeitereTabellen_Konsumerhebung_2014_15.ods"
URL_09 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_2009_10.ods"
URL_04 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_2004_05.ods"
URL_99 = "https://www.statistik.at/fileadmin/pages/339/Tabellen_Konsumerhebung_1999_00.ods"
URL_19K1 = "https://www.statistik.at/fileadmin/pages/339/Verbrauchsausgaben_-_Sozialstatistische_Ergebnisse_Kapitel_1_Konsumerhebung.ods"
URL_19K2 = "https://www.statistik.at/fileadmin/pages/339/Verbrauchsausgaben_-_Sozialstatistische_Ergebnisse_Kapitel_2_Konsumerhebung.ods"
URL_19K3 = "https://www.statistik.at/fileadmin/pages/339/Verbrauchsausgaben_-_Sozialstatistische_Ergebnisse_Kapitel_3_Konsumerhebung.ods"
URL_19K4 = "https://www.statistik.at/fileadmin/pages/339/Verbrauchsausgaben_-_Sozialstatistische_Ergebnisse_Kapitel_4_Konsumerhebung.ods"
AGE10 = (
    (2, 3, "Alle Haushalte"),
    (4, 5, "< 30 Jahre"),
    (6, 7, "30 - 39 Jahre"),
    (8, 9, "40 - 49 Jahre"),
    (10, 11, "50 - 59 Jahre"),
    (12, 13, "60 - 69 Jahre"),
    (14, 15, ">= 70 Jahre"),
)
AGE5 = (
    (2, 3, "Alle Haushalte"),
    (4, 5, "< 30 Jahre"),
    (6, 7, "30 - 34 Jahre"),
    (8, 9, "35 - 39 Jahre"),
    (10, 11, "40 - 44 Jahre"),
    (12, 13, "45 - 49 Jahre"),
    (14, 15, "50 - 54 Jahre"),
    (16, 17, "55 - 59 Jahre"),
    (18, 19, "60 - 64 Jahre"),
    (20, 21, "65 - 69 Jahre"),
    (22, 23, "70 - 79 Jahre"),
    (24, 25, ">= 80 Jahre"),
)
SIZES = (
    (2, 3, "Alle Haushalte"),
    (4, 5, "1 Person"),
    (6, 7, "2 Personen"),
    (8, 9, "3 Personen"),
    (10, 11, "4 oder mehr Personen"),
)


def emit_geo(rows, prefix, table, row_index, code, category, geo, source_url, values):
    indent = max(len(code) - 2, 0)
    for col, statistic, unit, text in values:
        value, marked = printed(text)
        if value is None:
            continue
        item = {
            "id": f"AT-KE-{prefix}-{table}-{row_index}-{col}",
            "geo": geo,
            "category_code": code,
            "category": category,
            "indent": indent,
            "statistic": statistic,
            "value": value,
            "unit": unit,
            "source_url": source_url,
        }
        if marked:
            item["note"] = "()"
        add(rows, **item)


def parse_states(rows):
    root = ET.parse(ROOT / "_probe" / "at_land.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not re.fullmatch(r"Tab_(?:[2-9]|10)[ab]", name):
            continue
        sheet_rows = table.findall("table:table-row", NS)
        title = ""
        for row in sheet_rows:
            got = row_cells(row)
            if got:
                title = got[0]
                break
        geo = title.split(",")[-1].strip()
        kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
        for index, row in enumerate(sheet_rows):
            cells = row_cells(row)
            if not cells or not re.fullmatch(r"\d+", cells[0]) or len(cells) < 4:
                continue
            code, category = cells[0], cells[1]
            pairs = [
                (2, f"Alle Haushalte, {kind}", "Euro"),
                (3, f"Alle Haushalte, {kind}", "%"),
                (6, f"Beitragende Haushalte, {kind}", "Euro"),
            ]
            emit_geo(rows, "BL", name, index, code, category, geo, URL_LAND, [
                (col, statistic, unit, cells[col]) for col, statistic, unit in pairs if col < len(cells)
            ])


def parse_municipalities(rows):
    root = ET.parse(ROOT / "_probe" / "at_gem.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not re.fullmatch(r"Tab_[2-6][ab]", name):
            continue
        sheet_rows = table.findall("table:table-row", NS)
        title = ""
        for row in sheet_rows:
            got = row_cells(row)
            if got:
                title = got[0]
                break
        geo = title.split(",")[-1].strip()
        kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
        for index, row in enumerate(sheet_rows):
            cells = row_cells(row)
            if not cells or not re.fullmatch(r"\d+", cells[0]) or len(cells) < 4:
                continue
            code, category = cells[0], cells[1]
            pairs = [
                (2, f"Alle Haushalte, {kind}", "Euro"),
                (3, f"Alle Haushalte, {kind}", "%"),
                (6, f"Beitragende Haushalte, {kind}", "Euro"),
            ]
            emit_geo(rows, "GK", name, index, code, category, geo, URL_GEM, [
                (col, statistic, unit, cells[col]) for col, statistic, unit in pairs if col < len(cells)
            ])


def parse_urbanization(rows):
    root = ET.parse(ROOT / "_probe" / "at_urb.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not re.fullmatch(r"Tab_[2-4][ab]", name):
            continue
        sheet_rows = table.findall("table:table-row", NS)
        title = ""
        for row in sheet_rows:
            got = row_cells(row)
            if got:
                title = got[0]
                break
        geo = title.split(",")[-1].strip()
        kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
        for index, row in enumerate(sheet_rows):
            cells = row_cells(row)
            if not cells or not re.fullmatch(r"\d+", cells[0]) or len(cells) < 4:
                continue
            code, category = cells[0], cells[1]
            pairs = [
                (2, f"Alle Haushalte, {kind}", "Euro"),
                (3, f"Alle Haushalte, {kind}", "%"),
                (6, f"Beitragende Haushalte, {kind}", "Euro"),
            ]
            emit_geo(rows, "UR", name, index, code, category, geo, URL_URB, [
                (col, statistic, unit, cells[col]) for col, statistic, unit in pairs if col < len(cells)
            ])


def parse_settlement(rows):
    root = ET.parse(ROOT / "_probe" / "at_sl.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not re.fullmatch(r"Tab_[2-4][ab]", name):
            continue
        sheet_rows = table.findall("table:table-row", NS)
        title = ""
        for row in sheet_rows:
            got = row_cells(row)
            if got:
                title = got[0]
                break
        geo = title.split(",")[-1].strip()
        kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
        for index, row in enumerate(sheet_rows):
            cells = row_cells(row)
            if not cells or not re.fullmatch(r"\d+", cells[0]) or len(cells) < 4:
                continue
            code, category = cells[0], cells[1]
            pairs = [
                (2, f"Alle Haushalte, {kind}", "Euro"),
                (3, f"Alle Haushalte, {kind}", "%"),
                (6, f"Beitragende Haushalte, {kind}", "Euro"),
            ]
            emit_geo(rows, "SL", name, index, code, category, geo, URL_SL, [
                (col, statistic, unit, cells[col]) for col, statistic, unit in pairs if col < len(cells)
            ])


def parse_sizes(rows):
    root = ET.parse(ROOT / "_probe" / "at_size.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name not in {"Tab_2a", "Tab_2b"}:
            continue
        kind = "Haushaltsausgaben" if name == "Tab_2a" else "Äquivalenzausgaben"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = row_cells(row)
            if not cells or not re.fullmatch(r"\d+", cells[0]):
                continue
            code, category = cells[0], cells[1]
            values = []
            for euro_col, share_col, geo in SIZES:
                if euro_col < len(cells):
                    values.append((euro_col, f"{geo}, {kind}", "Euro", cells[euro_col]))
                if share_col < len(cells):
                    values.append((share_col, f"{geo}, {kind}", "%", cells[share_col]))
            emit_geo(rows, "GR", name, index, code, category, "Österreich", URL_SIZE, values)


def parse_age(rows):
    root = ET.parse(ROOT / "_probe" / "at_age.xml").getroot()
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", AGE10),
        "Tab_2b": ("Äquivalenzausgaben", AGE10),
        "Tab_3a": ("Haushaltsausgaben", AGE5),
        "Tab_3b": ("Äquivalenzausgaben", AGE5),
    }
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "AG", name, index, code, category, "Österreich", URL_AGE, values)
        elif name in {"Tab_1a", "Tab_1b"}:
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or "Jahre" not in cells[0]:
                    continue
                label = cells[0]
                if len(cells) > 5:
                    emit_geo(rows, "AG", name, index, "00", "Haushaltsausgaben", "Österreich", URL_AGE, [
                        (5, f"Median, {label}", "Euro", cells[5]),
                    ])
                if len(cells) > 7:
                    emit_geo(rows, "AG", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_AGE, [
                        (7, f"Median, {label}", "Euro", cells[7]),
                    ])


def plain_label(text):
    text = text.strip()
    if len(text) > 1 and text[-1].isdigit() and text[-2].isalpha():
        return text[:-1]
    return text


def parse_education(rows):
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "(Max.) Pflichtschule"),
            (6, 7, "Lehrabschluss"),
            (8, 9, "BMS"),
            (10, 11, "Matura"),
            (12, 13, "Akad. Ausbildung"),
        )),
        "Tab_2b": ("Äquivalenzausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "(Max.) Pflichtschule"),
            (6, 7, "Lehrabschluss"),
            (8, 9, "BMS"),
            (10, 11, "Matura"),
            (12, 13, "Akad. Ausbildung"),
        )),
        "Tab_3a": ("Haushaltsausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "niedrig"),
            (6, 7, "mittel"),
            (8, 9, "höher/hoch"),
        )),
        "Tab_3b": ("Äquivalenzausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "niedrig"),
            (6, 7, "mittel"),
            (8, 9, "höher/hoch"),
        )),
        "Tab_4a": ("Haushaltsausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "Referenzperson erwerbstätig, Insgesamt"),
            (6, 7, "Referenzperson erwerbstätig, niedrig"),
            (8, 9, "Referenzperson erwerbstätig, mittel"),
            (10, 11, "Referenzperson erwerbstätig, höher/hoch"),
        )),
        "Tab_4b": ("Äquivalenzausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "Referenzperson erwerbstätig, Insgesamt"),
            (6, 7, "Referenzperson erwerbstätig, niedrig"),
            (8, 9, "Referenzperson erwerbstätig, mittel"),
            (10, 11, "Referenzperson erwerbstätig, höher/hoch"),
        )),
        "Tab_5a": ("Haushaltsausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "Referenzperson in Pension, Insgesamt"),
            (6, 7, "Referenzperson in Pension, niedrig"),
            (8, 9, "Referenzperson in Pension, mittel"),
            (10, 11, "Referenzperson in Pension, höher/hoch"),
        )),
        "Tab_5b": ("Äquivalenzausgaben", (
            (2, 3, "Alle Haushalte"),
            (4, 5, "Referenzperson in Pension, Insgesamt"),
            (6, 7, "Referenzperson in Pension, niedrig"),
            (8, 9, "Referenzperson in Pension, mittel"),
            (10, 11, "Referenzperson in Pension, höher/hoch"),
        )),
    }
    root = ET.parse(ROOT / "_probe" / "at_edu.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "ED", name, index, code, category, "Österreich", URL_EDU, values)
        elif name == "Tab_1":
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[4])[0] if len(cells) > 4 else None
                if median is None:
                    if label and label not in {"in Euro", "arithm. Mittel"} and "Merkmal" not in label:
                        section = label
                    continue
                group = "Alle Haushalte" if label == "Alle Haushalte" else label
                prefix = "" if group == "Alle Haushalte" else section
                statistic = f"Median, {prefix}, {group}" if prefix else f"Median, {group}"
                emit_geo(rows, "ED", name, index, "00", "Haushaltsausgaben", "Österreich", URL_EDU, [
                    (4, statistic, "Euro", cells[4]),
                ])
                if len(cells) > 6:
                    emit_geo(rows, "ED", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_EDU, [
                        (6, statistic, "Euro", cells[6]),
                    ])


def parse_origin(rows):
    pair = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "männlich"),
        (6, 7, "weiblich"),
    )
    citizen = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Staatsbürgerschaft, Österreich"),
        (6, 7, "Staatsbürgerschaft, Nicht-Österreich, Insgesamt"),
        (8, 9, "Staatsbürgerschaft, EU-27 & EFTA"),
        (10, 11, "Staatsbürgerschaft, Übrige Staaten"),
    )
    birth = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Geburtsland, Österreich"),
        (6, 7, "Geburtsland, Nicht-Österreich, Insgesamt"),
        (8, 9, "Geburtsland, EU-27 & EFTA"),
        (10, 11, "Geburtsland, Übrige Staaten"),
    )
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", pair),
        "Tab_2b": ("Äquivalenzausgaben", pair),
        "Tab_3a": ("Haushaltsausgaben", citizen),
        "Tab_3b": ("Äquivalenzausgaben", citizen),
        "Tab_4a": ("Haushaltsausgaben", birth),
        "Tab_4b": ("Äquivalenzausgaben", birth),
    }
    root = ET.parse(ROOT / "_probe" / "at_sex.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "SX", name, index, code, category, "Österreich", URL_SEX, values)
        elif name == "Tab_1":
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[6])[0] if len(cells) > 6 else None
                if median is None:
                    if label and label not in {"in Euro", "arithm. Mittel"} and "Merkmal" not in label:
                        section = label
                    continue
                group = label
                prefix = "" if group == "Alle Haushalte" else section
                statistic = f"Median, {prefix}, {group}" if prefix else f"Median, {group}"
                emit_geo(rows, "SX", name, index, "00", "Haushaltsausgaben", "Österreich", URL_SEX, [
                    (6, statistic, "Euro", cells[6]),
                ])
                if len(cells) > 8:
                    emit_geo(rows, "SX", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_SEX, [
                        (8, statistic, "Euro", cells[8]),
                    ])


def parse_job(rows):
    broad = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Erwerbstätig"),
        (6, 7, "Nicht erwerbstätig, Insgesamt"),
        (8, 9, "Arbeitslos"),
        (10, 11, "In Pension"),
        (12, 13, "In Ausbildung"),
        (14, 15, "Übriges"),
    )
    narrow = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Erwerbstätig"),
        (6, 7, "Nicht erwerbstätig, Insgesamt"),
        (8, 9, "Nicht erwerbstätig, darunter: In Pension"),
    )
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", broad),
        "Tab_2b": ("Äquivalenzausgaben", broad),
        "Tab_3a": ("Haushaltsausgaben", narrow),
        "Tab_3b": ("Äquivalenzausgaben", narrow),
    }
    root = ET.parse(ROOT / "_probe" / "at_job.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "JB", name, index, code, category, "Österreich", URL_JOB, values)
        elif name == "Tab_1":
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[6])[0] if len(cells) > 6 else None
                if median is None:
                    if label and label not in {"in Euro", "arithm. Mittel"} and "Merkmal" not in label and "Erwerbsstatus der Referenzperson" not in label:
                        section = label
                    continue
                statistic = f"Median, {section}, {label}" if section else f"Median, {label}"
                emit_geo(rows, "JB", name, index, "00", "Haushaltsausgaben", "Österreich", URL_JOB, [
                    (6, statistic, "Euro", cells[6]),
                ])
                if len(cells) > 8:
                    emit_geo(rows, "JB", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_JOB, [
                        (8, statistic, "Euro", cells[8]),
                    ])


def parse_employed(rows):
    status = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Erwerbstätigenhaushalte, Insgesamt"),
        (6, 7, "Unselbständige, Insgesamt"),
        (8, 9, "Unselbständige, Arbeiter:innen"),
        (10, 11, "Unselbständige, Angestellte"),
        (12, 13, "Unselbständige, VB/Beamt:innen"),
        (14, 15, "Selbständige"),
    )
    skill = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Erwerbstätigenhaushalte, Insgesamt"),
        (6, 7, "Unselbständige, Insgesamt"),
        (8, 9, "Unselbständige, Hilfstätigkeit"),
        (10, 11, "Unselbständige, Fachtätigkeit"),
        (12, 13, "Unselbständige, Mittlere Tätigkeit"),
        (14, 15, "Unselbständige, Höhere Tätigkeit"),
        (16, 17, "Unselbständige, Führende Tätigkeit"),
    )
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", status),
        "Tab_2b": ("Äquivalenzausgaben", status),
        "Tab_3a": ("Haushaltsausgaben", skill),
        "Tab_3b": ("Äquivalenzausgaben", skill),
    }
    root = ET.parse(ROOT / "_probe" / "at_eh.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "EH", name, index, code, category, "Österreich", URL_EH, values)
        elif name == "Tab_1":
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[6])[0] if len(cells) > 6 else None
                if median is None:
                    if label and label not in {"in Euro", "arithm. Mittel"} and not label.startswith("Erwerbstätigenhaushalt"):
                        section = label
                    continue
                prefix = "" if label == "Alle Haushalte" else section
                statistic = f"Median, {prefix}, {label}" if prefix else f"Median, {label}"
                emit_geo(rows, "EH", name, index, "00", "Haushaltsausgaben", "Österreich", URL_EH, [
                    (6, statistic, "Euro", cells[6]),
                ])
                if len(cells) > 8:
                    emit_geo(rows, "EH", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_EH, [
                        (8, statistic, "Euro", cells[8]),
                    ])
                write_mean = "Wirtschaftszweig" in prefix or "– Beruf" in prefix
                if write_mean and len(cells) > 5:
                    emit_geo(rows, "EH", name, index, "00", "Haushaltsausgaben", "Österreich", URL_EH, [
                        (5, f"Mittel, {prefix}, {label}", "Euro", cells[5]),
                    ])
                if write_mean and len(cells) > 7:
                    emit_geo(rows, "EH", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_EH, [
                        (7, f"Mittel, {prefix}, {label}", "Euro", cells[7]),
                    ])


def parse_pension(rows):
    groups = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Referenzperson in Pension, Insgesamt"),
        (6, 7, "Ehem. Unselbständige, Insgesamt"),
        (8, 9, "Ehem. Unselbständige, Arbeiter:innen"),
        (10, 11, "Ehem. Unselbständige, Angestellte"),
        (12, 13, "Ehem. Unselbständige, VB/Beamt:innen"),
        (14, 15, "Ehem. Selbständige"),
    )
    sheets = {
        "Tab_2a": "Haushaltsausgaben",
        "Tab_2b": "Äquivalenzausgaben",
    }
    root = ET.parse(ROOT / "_probe" / "at_pn.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "PN", name, index, code, category, "Österreich", URL_PN, values)
        elif name == "Tab_1":
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[5])[0] if len(cells) > 5 else None
                if median is None:
                    if label and label not in {"in Euro", "arithm. Mittel"}:
                        section = label
                    continue
                prefix = "" if label == "Alle Haushalte" else section
                statistic = f"Median, {prefix}, {label}" if prefix else f"Median, {label}"
                emit_geo(rows, "PN", name, index, "00", "Haushaltsausgaben", "Österreich", URL_PN, [
                    (5, statistic, "Euro", cells[5]),
                ])
                if len(cells) > 7:
                    emit_geo(rows, "PN", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_PN, [
                        (7, statistic, "Euro", cells[7]),
                    ])


def parse_one_person(rows):
    household = "Haushaltsausgaben"
    spend = "Verbrauchsausgaben"
    sheets = {
        "Tab_2": (household, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, männlich"),
            (6, 7, "Einpersonenhaushalt, weiblich"),
        )),
        "Tab_3": (household, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, <60 Jahre"),
            (6, 7, "Einpersonenhaushalt, >=60 Jahre"),
        )),
        "Tab_4": (household, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, erwerbstätig"),
            (6, 7, "Einpersonenhaushalt, nicht erwerbstätig"),
        )),
        "Tab_5": (spend, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, Männlich"),
            (6, 7, "Einpersonenhaushalt, Weiblich"),
            (8, 9, "Einpersonenhaushalt, <60 Jahre, Insgesamt"),
            (10, 11, "Einpersonenhaushalt, <60 Jahre, Männlich"),
            (12, 13, "Einpersonenhaushalt, <60 Jahre, Weiblich"),
            (14, 15, "Einpersonenhaushalt, >=60 Jahre, Insgesamt"),
            (16, 17, "Einpersonenhaushalt, >=60 Jahre, Männlich"),
            (18, 19, "Einpersonenhaushalt, >=60 Jahre, Weiblich"),
        )),
        "Tab_6": (spend, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, Männlich"),
            (6, 7, "Einpersonenhaushalt, Weiblich"),
            (8, 9, "Einpersonenhaushalt, <35 Jahre, Insgesamt"),
            (10, 11, "Einpersonenhaushalt, <35 Jahre, Männlich"),
            (12, 13, "Einpersonenhaushalt, <35 Jahre, Weiblich"),
            (14, 15, "Einpersonenhaushalt, 35 - 54 Jahre, Insgesamt"),
            (16, 17, "Einpersonenhaushalt, 35 - 54 Jahre, Männlich"),
            (18, 19, "Einpersonenhaushalt, 35 - 54 Jahre, Weiblich"),
            (20, 21, "Einpersonenhaushalt, 55 - 64 Jahre, Insgesamt"),
            (22, 23, "Einpersonenhaushalt, 55 - 64 Jahre, Männlich"),
            (24, 25, "Einpersonenhaushalt, 55 - 64 Jahre, Weiblich"),
            (26, 27, "Einpersonenhaushalt, >=65 Jahre, Insgesamt"),
            (28, 29, "Einpersonenhaushalt, >=65 Jahre, Männlich"),
            (30, 31, "Einpersonenhaushalt, >=65 Jahre, Weiblich"),
        )),
        "Tab_7": (spend, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, Erwerbstätig, Insgesamt"),
            (6, 7, "Einpersonenhaushalt, Erwerbstätig, Männlich"),
            (8, 9, "Einpersonenhaushalt, Erwerbstätig, Weiblich"),
            (10, 11, "Einpersonenhaushalt, In Pension, Insgesamt"),
            (12, 13, "Einpersonenhaushalt, In Pension, Männlich"),
            (14, 15, "Einpersonenhaushalt, In Pension, Weiblich"),
        )),
        "Tab_8": (spend, (
            (2, 3, "Einpersonenhaushalt, Insgesamt"),
            (4, 5, "Einpersonenhaushalt, Niedrig"),
            (6, 7, "Einpersonenhaushalt, Mittel"),
            (8, 9, "Einpersonenhaushalt, Höher/hoch"),
        )),
    }
    root = ET.parse(ROOT / "_probe" / "at_one.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "EP", name, index, code, category, "Österreich", URL_ONE, values)
        elif name == "Tab_1":
            section = ""
            parent = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[6])[0] if len(cells) > 6 else None
                if median is None:
                    if label.startswith("…"):
                        section = label
                        parent = ""
                    continue
                group = f"{parent}, {label}" if parent and label in {"Männlich", "Weiblich"} else label
                if label not in {"Männlich", "Weiblich"}:
                    parent = label
                prefix = f"{section}, {group}" if section else group
                statistic = f"Median, Einpersonenhaushalt, {prefix}"
                emit_geo(rows, "EP", name, index, "00", "Verbrauchsausgaben", "Österreich", URL_ONE, [
                    (6, statistic, "Euro", cells[6]),
                ])
                if "Ausbildungsniveau" in section and label in {"Männlich", "Weiblich"} and len(cells) > 5:
                    emit_geo(rows, "EP", name, index, "00", "Verbrauchsausgaben", "Österreich", URL_ONE, [
                        (5, f"Mittel, Einpersonenhaushalt, {prefix}", "Euro", cells[5]),
                    ])


def parse_composition(rows):
    pair = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Einpersonenhaushalte"),
        (6, 7, "Mehrpersonenhaushalte"),
        (8, 9, "Erwerbstätigenhaushalte, Insgesamt"),
        (10, 11, "Erwerbstätigenhaushalte, Einpersonenhaushalte"),
        (12, 13, "Erwerbstätigenhaushalte, Mehrpersonenhaushalte"),
    )
    children = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Mehrpersonenhaushalte, Insgesamt"),
        (6, 7, "Mehrpersonenhaushalte, Keine Kinder"),
        (8, 9, "Mehrpersonenhaushalte, Mit Kind/ern"),
        (10, 11, "Mehrpersonenhaushalte, 1 Kind"),
        (12, 13, "Mehrpersonenhaushalte, 2 Kinder"),
        (14, 15, "Mehrpersonenhaushalte, 3 oder mehr Kinder"),
    )
    employed = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Mehrpersonenhaushalte, Referenzperson erwerbstätig, Insgesamt"),
        (6, 7, "Mehrpersonenhaushalte, Referenzperson erwerbstätig, Keine Kinder"),
        (8, 9, "Mehrpersonenhaushalte, Referenzperson erwerbstätig, Mit Kind/ern"),
        (10, 11, "Mehrpersonenhaushalte, Referenzperson erwerbstätig, 1 Kind"),
        (12, 13, "Mehrpersonenhaushalte, Referenzperson erwerbstätig, 2 Kinder"),
        (14, 15, "Mehrpersonenhaushalte, Referenzperson erwerbstätig, 3 oder mehr Kinder"),
    )
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", pair),
        "Tab_2b": ("Äquivalenzausgaben", pair),
        "Tab_3a": ("Haushaltsausgaben", children),
        "Tab_3b": ("Äquivalenzausgaben", children),
        "Tab_4a": ("Haushaltsausgaben", employed),
        "Tab_4b": ("Äquivalenzausgaben", employed),
    }
    child_labels = {"Keine Kinder", "Mit Kind/ern", "1 Kind", "2 Kinder", "3 oder mehr Kinder"}
    root = ET.parse(ROOT / "_probe" / "at_em.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "EM", name, index, code, category, "Österreich", URL_EM, values)
        elif name == "Tab_1":
            parent = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[5])[0] if len(cells) > 5 else None
                if median is None:
                    continue
                group = f"{parent}, {label}" if parent and label in child_labels else label
                if label not in child_labels:
                    parent = label
                emit_geo(rows, "EM", name, index, "00", "Haushaltsausgaben", "Österreich", URL_EM, [
                    (5, f"Median, {group}", "Euro", cells[5]),
                ])
                if len(cells) > 7:
                    emit_geo(rows, "EM", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_EM, [
                        (7, f"Median, {group}", "Euro", cells[7]),
                    ])


def parse_workers(rows):
    status = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Einpersonenhaushalte, Insgesamt"),
        (6, 7, "Einpersonenhaushalte, Nicht erwerbstätig"),
        (8, 9, "Einpersonenhaushalte, Erwerbstätig"),
        (10, 11, "Mehrpersonenhaushalte, Insgesamt"),
        (12, 13, "Mehrpersonenhaushalte, Keine erwachsene Person im Haushalt ist erwerbstätig"),
        (14, 15, "Mehrpersonenhaushalte, Mind. 1 erwachsene Person ist erwerbstätig und mind. 1 erwachsene Person ist nicht erwerbstätig"),
        (16, 17, "Mehrpersonenhaushalte, Alle erwachsenen Personen im Haushalt sind erwerbstätig"),
    )
    count = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Mehrpersonenhaushalte, Insgesamt"),
        (6, 7, "Mehrpersonenhaushalte, 0 erwerbstätige erwachsene Personen"),
        (8, 9, "Mehrpersonenhaushalte, 1 erwerbstätige erwachsene Person"),
        (10, 11, "Mehrpersonenhaushalte, 2 erwerbstätige erwachsene Personen"),
        (12, 13, "Mehrpersonenhaushalte, 3 oder mehr erwerbstätige erwachsene Personen"),
    )
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", status),
        "Tab_2b": ("Äquivalenzausgaben", status),
        "Tab_3a": ("Haushaltsausgaben", count),
        "Tab_3b": ("Äquivalenzausgaben", count),
    }
    attached = {
        "Nicht erwerbstätig",
        "Erwerbstätig",
        "Keine erwachsene Person im Haushalt ist erwerbstätig",
        "Mind. 1 erwachsene Person ist erwerbstätig, mind. 1 Person ist nicht erwerbstätig",
        "Alle erwachsenen Personen im Haushalt sind erwerbstätig",
    }
    root = ET.parse(ROOT / "_probe" / "at_ew.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "EW", name, index, code, category, "Österreich", URL_EW, values)
        elif name == "Tab_1":
            parent = ""
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[6])[0] if len(cells) > 6 else None
                if median is None:
                    if "Anzahl der erwerbstätigen" in label:
                        section = label
                        parent = ""
                    continue
                group = f"{parent}, {label}" if parent and label in attached else label
                if label not in attached:
                    parent = label
                if section:
                    group = f"{section}, {group}"
                emit_geo(rows, "EW", name, index, "00", "Haushaltsausgaben", "Österreich", URL_EW, [
                    (6, f"Median, {group}", "Euro", cells[6]),
                ])
                if len(cells) > 8:
                    emit_geo(rows, "EW", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_EW, [
                        (8, f"Median, {group}", "Euro", cells[8]),
                    ])
                if parent.startswith("Mehrpersonenhaushalte mit Kind") and label in attached and len(cells) > 5:
                    emit_geo(rows, "EW", name, index, "00", "Haushaltsausgaben", "Österreich", URL_EW, [
                        (5, f"Mittel, {group}", "Euro", cells[5]),
                    ])
                    if len(cells) > 7:
                        emit_geo(rows, "EW", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_EW, [
                            (7, f"Mittel, {group}", "Euro", cells[7]),
                        ])


def parse_two_adults(rows):
    two = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Haushalte mit 2 erwachsenen Personen, Insgesamt"),
        (6, 7, "Haushalte mit 2 erwachsenen Personen, Keine Kinder"),
        (8, 9, "Haushalte mit 2 erwachsenen Personen, Mit Kind/ern"),
        (10, 11, "Haushalte mit 2 erwachsenen Personen, 1 Kind"),
        (12, 13, "Haushalte mit 2 erwachsenen Personen, 2 Kinder"),
        (14, 15, "Haushalte mit 2 erwachsenen Personen, 3 oder mehr Kinder"),
    )
    both = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Haushalte mit 2 erwachsenen Personen, Insgesamt"),
        (6, 7, "Haushalte mit 2 erwachsenen Personen, beide erwerbstätig, Insgesamt"),
        (8, 9, "Haushalte mit 2 erwachsenen Personen, beide erwerbstätig, Keine Kinder"),
        (10, 11, "Haushalte mit 2 erwachsenen Personen, beide erwerbstätig, Mit Kind/ern"),
        (12, 13, "Haushalte mit 2 erwachsenen Personen, beide erwerbstätig, 1 Kind"),
        (14, 15, "Haushalte mit 2 erwachsenen Personen, beide erwerbstätig, 2 oder mehr Kinder"),
    )
    one_job = (
        (2, 3, "Alle Haushalte"),
        (4, 5, "Haushalte mit 2 erwachsenen Personen, Insgesamt"),
        (6, 7, "Haushalte mit 2 erwachsenen Personen, davon 1 Person erwerbstätig, Insgesamt"),
        (8, 9, "Haushalte mit 2 erwachsenen Personen, davon 1 Person erwerbstätig, Keine Kinder"),
        (10, 11, "Haushalte mit 2 erwachsenen Personen, davon 1 Person erwerbstätig, Mit Kind/ern"),
        (12, 13, "Haushalte mit 2 erwachsenen Personen, davon 1 Person erwerbstätig, 1 Kind"),
        (14, 15, "Haushalte mit 2 erwachsenen Personen, davon 1 Person erwerbstätig, 2 oder mehr Kinder"),
    )
    single = (
        (2, 3, "Haushalte mit 1 erwachsenen Person und Kind/ern, Insgesamt"),
        (4, 5, "Haushalte mit 1 erwachsenen Person und Kind/ern, Erwerbstätige"),
    )
    sheets = {
        "Tab_2a": ("Haushaltsausgaben", two),
        "Tab_2b": ("Äquivalenzausgaben", two),
        "Tab_3a": ("Haushaltsausgaben", both),
        "Tab_3b": ("Äquivalenzausgaben", both),
        "Tab_4a": ("Haushaltsausgaben", one_job),
        "Tab_4b": ("Äquivalenzausgaben", one_job),
        "Tab_5a": ("Haushaltsausgaben", single),
        "Tab_5b": ("Äquivalenzausgaben", single),
    }
    children = {"Keine Kinder", "Mit Kind/ern", "1 Kind", "2 Kinder", "3 oder mehr Kinder", "2 oder mehr Kinder"}
    root = ET.parse(ROOT / "_probe" / "at_mp.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind, groups = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "MP", name, index, code, category, "Österreich", URL_MP, values)
        elif name == "Tab_1":
            parent = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[7])[0] if len(cells) > 7 else None
                if median is None:
                    continue
                group = f"{parent}, {label}" if parent and label in children else label
                if label not in children:
                    parent = label
                emit_geo(rows, "MP", name, index, "00", "Haushaltsausgaben", "Österreich", URL_MP, [
                    (7, f"Median, {group}", "Euro", cells[7]),
                ])
                if len(cells) > 9:
                    emit_geo(rows, "MP", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_MP, [
                        (9, f"Median, {group}", "Euro", cells[9]),
                    ])


def parse_pension_home(rows):
    groups = (
        (2, 3, "Haushalte mit mind. 1 Person in Pension, Insgesamt"),
        (4, 5, "Einpersonenhaushalte in Pension, Insgesamt"),
        (6, 7, "Einpersonenhaushalte in Pension, Männlich"),
        (8, 9, "Einpersonenhaushalte in Pension, Weiblich"),
        (10, 11, "Zweipersonenhaushalte, mind. 1 Person in Pension, Insgesamt"),
        (12, 13, "Zweipersonenhaushalte, Beide in Pension"),
        (14, 15, "Zweipersonenhaushalte, 1 Person erwerbstätig"),
        (16, 17, "Zweipersonenhaushalte, 1 Person nicht erwerbstätig"),
    )
    sheets = {"Tab_2a": "Haushaltsausgaben", "Tab_2b": "Äquivalenzausgaben"}
    root = ET.parse(ROOT / "_probe" / "at_hp.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            kind = sheets[name]
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in groups:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, {kind}", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, {kind}", "%", cells[share_col]))
                emit_geo(rows, "HP", name, index, code, category, "Österreich", URL_HP, values)
        elif name == "Tab_1":
            parent = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = plain_label(cells[0])
                median = printed(cells[6])[0] if len(cells) > 6 else None
                if median is None:
                    continue
                group = f"{parent}, {label}" if parent and label in {"Männlich", "Weiblich"} else label
                if label not in {"Männlich", "Weiblich"}:
                    parent = label
                emit_geo(rows, "HP", name, index, "00", "Haushaltsausgaben", "Österreich", URL_HP, [
                    (6, f"Median, {group}", "Euro", cells[6]),
                ])
                if len(cells) > 8:
                    emit_geo(rows, "HP", name, index, "00", "Äquivalenzausgaben", "Österreich", URL_HP, [
                        (8, f"Median, {group}", "Euro", cells[8]),
                    ])


def bands(count, name):
    return tuple((2 + index * 2, 3 + index * 2, f"{index + 1}. {name}") for index in range(count))


def parse_percentiles(rows):
    sheets = {
        "Tab_2": bands(10, "Ausgabendezil"),
        "Tab_3": bands(5, "Ausgabenquintil"),
        "Tab_4": bands(4, "Ausgabenquartil"),
        "Tab_5": ((2, 3, "unter Median"), (4, 5, "über Median")),
    }
    root = ET.parse(ROOT / "_probe" / "at_pct.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name in sheets:
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or not re.fullmatch(r"\d+", cells[0]):
                    continue
                code, category = cells[0], cells[1]
                values = []
                for euro_col, share_col, label in sheets[name]:
                    if euro_col < len(cells):
                        values.append((euro_col, f"{label}, Äquivalenzausgaben", "Euro", cells[euro_col]))
                    if share_col < len(cells):
                        values.append((share_col, f"{label}, Äquivalenzausgaben", "%", cells[share_col]))
                emit_geo(rows, "PC", name, index, code, category, "Österreich", URL_PCT, values)
        elif name == "Tab_1a":
            section = ""
            for index, row in enumerate(sheet_rows):
                cells = row_cells(row)
                if not cells or cells[0].startswith("Q:"):
                    continue
                label = cells[0].strip()
                mean = printed(cells[5])[0] if len(cells) > 5 else None
                if mean is None:
                    if label and "ausgaben" in label.casefold() and not label.startswith("Perzentile") and not label.startswith("Kennzahlen"):
                        section = label
                    continue
                bound = cells[1].strip() if len(cells) > 1 else ""
                emit_geo(rows, "PC", name, index, "00", "Haushaltsausgaben", "Österreich", URL_PCT, [
                    (5, f"Mittel, {section}, {label}, {bound}", "Euro", cells[5]),
                ])


def put_compare(rows, table, index, col, code, category, statistic, unit, text, year):
    value, marked = printed(text)
    if value is None:
        return
    item = {
        "id": f"AT-KE-CMP-{table}-{index}-{col}",
        "year": year,
        "category_code": code,
        "category": category,
        "indent": max(len(code) - 2, 0),
        "statistic": statistic,
        "value": value,
        "unit": unit,
        "source_url": URL_CMP,
    }
    if marked:
        item["note"] = "()"
    add(rows, **item)


def parse_compare(rows):
    sheets = {
        "Tab_1": (
            (2, "2019/20", "Monatsdurchschnitt, Haushaltsausgaben", "Euro"),
            (3, "2024/25", "Monatsdurchschnitt, Haushaltsausgaben", "Euro"),
            (4, "2019/20–2024/25", "Nominelle Veränderung", "%"),
        ),
        "Tab_2a": (
            (2, "2019/20", "Haushaltsausgaben", "Euro"),
            (3, "2019/20", "Haushaltsausgaben", "%"),
            (4, "2024/25", "Haushaltsausgaben", "Euro"),
            (5, "2024/25", "Haushaltsausgaben", "%"),
            (6, "2019/20–2024/25", "Nominelle Veränderung", "%"),
        ),
        "Tab_2b": (
            (2, "2019/20", "Äquivalenzausgaben", "Euro"),
            (3, "2019/20", "Äquivalenzausgaben", "%"),
            (4, "2024/25", "Äquivalenzausgaben", "Euro"),
            (5, "2024/25", "Äquivalenzausgaben", "%"),
            (6, "2019/20–2024/25", "Nominelle Veränderung", "%"),
        ),
    }
    root = ET.parse(ROOT / "_probe" / "at_cmp.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name not in sheets:
            continue
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = row_cells(row)
            if not cells or not re.fullmatch(r"\d+", cells[0]):
                continue
            code, category = cells[0], cells[1]
            for col, year, statistic, unit in sheets[name]:
                if col < len(cells):
                    put_compare(rows, name, index, col, code, category, statistic, unit, cells[col], year)


def emit19(rows, sheet, index, col, category, indent, statistic, unit, text, geo, year="2019/20", source_url=None, prefix="19A"):
    value, marked = printed(text)
    if value is None:
        return
    item = {
        "id": f"AT-KE-{prefix}-{sheet}-{index}-{col}",
        "geo": geo,
        "year": year,
        "category": category,
        "indent": indent,
        "statistic": statistic,
        "value": value,
        "unit": unit,
        "source_url": source_url or URL_19A,
    }
    if marked:
        item["note"] = "()"
    add(rows, **item)


def label_and_indent(cells):
    if cells[0].strip():
        return cells[0].strip(), 0
    if len(cells) > 1 and cells[1].strip():
        return cells[1].strip(), 1
    return "", 0


def skip_survey_label(label):
    return (not label or label.startswith("Anzahl") or "Haushaltsgröße" in label or label.startswith("Ausgewählte") or label in {"in Euro", "in %"})


def parse_2019(rows):
    places = {
        "Tabelle_4_1a": ("Haushaltsausgaben", (
            (2, 3, "Österreich", "Alle Haushalte"),
            (4, 5, "Gemeinden mit <= 10 000 Einw.", "Alle Haushalte"),
            (6, 7, "Gemeinden mit > 10 000 <= 100 000 Einw.", "Alle Haushalte"),
            (8, 9, "Gemeinden mit > 100 000 Einw. (ohne Wien)", "Alle Haushalte"),
            (10, 11, "Wien", "Alle Haushalte"),
        )),
        "Tabelle_4_1b": ("Äquivalenzausgaben", (
            (2, 3, "Österreich", "Alle Haushalte"),
            (4, 5, "Gemeinden mit <= 10 000 Einw.", "Alle Haushalte"),
            (6, 7, "Gemeinden mit > 10 000 <= 100 000 Einw.", "Alle Haushalte"),
            (8, 9, "Gemeinden mit > 100 000 Einw. (ohne Wien)", "Alle Haushalte"),
            (10, 11, "Wien", "Alle Haushalte"),
        )),
        "Tabelle_4_2a": ("Haushaltsausgaben", (
            (2, 3, "Österreich", "Alle Haushalte"),
            (4, 5, "Besiedlungsdichte hoch", "Alle Haushalte"),
            (6, 7, "Besiedlungsdichte mittel", "Alle Haushalte"),
            (8, 9, "Besiedlungsdichte gering", "Alle Haushalte"),
        )),
        "Tabelle_4_2b": ("Äquivalenzausgaben", (
            (2, 3, "Österreich", "Alle Haushalte"),
            (4, 5, "Besiedlungsdichte hoch", "Alle Haushalte"),
            (6, 7, "Besiedlungsdichte mittel", "Alle Haushalte"),
            (8, 9, "Besiedlungsdichte gering", "Alle Haushalte"),
        )),
    }
    states = ["Österreich", "Burgenland", "Kärnten", "Niederösterreich", "Oberösterreich", "Salzburg", "Steiermark", "Tirol", "Vorarlberg", "Wien"]
    root = ET.parse(ROOT / "_probe" / "at_19a.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        sheet_rows = table.findall("table:table-row", NS)
        if name == "Tabelle_1_1":
            for index, row in enumerate(sheet_rows):
                cells = cells_19(row)
                if not cells:
                    continue
                label, indent = label_and_indent(cells)
                if skip_survey_label(label):
                    continue
                for col, statistic, unit in (
                    (2, "Haushaltsausgaben", "Euro"),
                    (3, "Haushaltsausgaben", "%"),
                    (4, "Äquivalenzausgaben", "Euro"),
                    (5, "Äquivalenzausgaben", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, indent, statistic, unit, cells[col], "Österreich")
        elif name in places:
            kind, groups = places[name]
            for index, row in enumerate(sheet_rows):
                cells = cells_19(row)
                if not cells:
                    continue
                label, indent = label_and_indent(cells)
                if skip_survey_label(label):
                    continue
                for euro_col, share_col, geo, statistic in groups:
                    if euro_col < len(cells):
                        emit19(rows, name, index, euro_col, label, indent, f"{statistic}, {kind}", "Euro", cells[euro_col], geo)
                    if share_col < len(cells):
                        emit19(rows, name, index, share_col, label, indent, f"{statistic}, {kind}", "%", cells[share_col], geo)
        elif name in {"Tabelle_4_3a", "Tabelle_4_3b"}:
            kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
            unit = "Euro"
            for index, row in enumerate(sheet_rows):
                cells = cells_19(row)
                if not cells:
                    continue
                marker = " ".join(cell.strip() for cell in cells[:4])
                if marker.endswith("in Euro"):
                    unit = "Euro"
                    continue
                if marker.endswith("in %"):
                    unit = "%"
                    continue
                label, indent = label_and_indent(cells)
                if skip_survey_label(label):
                    continue
                for offset, geo in enumerate(states):
                    col = 2 + offset
                    if col < len(cells):
                        emit19(rows, name, index, col, label, indent, kind, unit, cells[col], geo)
        elif name in {"Tabelle_3_1a", "Tabelle_3_1b"}:
            kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
            for index, row in enumerate(sheet_rows):
                cells = cells_19(row)
                if not cells:
                    continue
                label, indent = label_and_indent(cells)
                if skip_survey_label(label):
                    continue
                for col, year, statistic, unit in (
                    (2, "2014/15", kind, "Euro"),
                    (3, "2014/15", kind, "%"),
                    (4, "2019/20", kind, "Euro"),
                    (5, "2019/20", kind, "%"),
                    (6, "2014/15–2019/20", "Nominelle Veränderung", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, indent, statistic, unit, cells[col], "Österreich", year)
        elif name.startswith("Tabelle_2_"):
            code = name.split("_")[2]
            kind = "Haushaltsausgaben" if code.endswith("a") else "Äquivalenzausgaben"
            groups = None
            pending = None
            for index, row in enumerate(sheet_rows):
                cells = cells_19(row)
                if not cells:
                    continue
                if groups is None:
                    if any(cell.strip().startswith("in Euro") for cell in cells):
                        groups = []
                        for cell in pending or []:
                            label = cell.replace("\xa0", " ").replace("\u202f", " ").strip()
                            if label and not label.startswith("Teil"):
                                groups.append(label)
                    else:
                        pending = cells
                    continue
                label, indent = label_and_indent(cells)
                if skip_survey_label(label):
                    continue
                for group_index, group in enumerate(groups):
                    euro_col = 2 + 2 * group_index
                    share_col = euro_col + 1
                    if euro_col < len(cells):
                        emit19(rows, name, index, euro_col, label, indent, f"{group}, {kind}", "Euro", cells[euro_col], "Österreich")
                    if share_col < len(cells):
                        emit19(rows, name, index, share_col, label, indent, f"{group}, {kind}", "%", cells[share_col], "Österreich")
        elif name in {"Tabelle_5_1", "Tabelle_5_2"}:
            period = "Covid-Zeitraum" if name.endswith("1") else "Vor-Covid-Zeitraum"
            for index, row in enumerate(sheet_rows):
                cells = cells_19(row)
                if len(cells) < 11:
                    continue
                label = ""
                indent = 0
                for col in range(6):
                    if cells[col].strip():
                        label = cells[col].strip()
                        indent = col
                if skip_survey_label(label):
                    continue
                emit19(rows, name, index, 8, label, indent, "Jahres-durchschnitt", "Euro", cells[8], "Österreich")
                emit19(rows, name, index, 9, label, indent, period, "Euro", cells[9], "Österreich")
                emit19(rows, name, index, 10, label, indent, "Abweichung vom Jahres-durchschnitt", "%", cells[10], "Österreich")


def parse_teil_b(rows):
    states = {
        "B7_1": "Burgenland",
        "B7_2": "Kärnten",
        "B7_3": "Niederösterreich",
        "B7_4": "Oberösterreich",
        "B7_5": "Salzburg",
        "B7_6": "Steiermark",
        "B7_7": "Tirol",
        "B7_8": "Vorarlberg",
        "B7_9": "Wien",
    }
    root = ET.parse(ROOT / "_probe" / "at_19b.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name.startswith("B6_"):
            geo = "Österreich"
            euro_col, share_col, contrib_col, label_until = 5, 6, 9, 5
        elif name.startswith("B7_"):
            geo = states[name[:4]]
            euro_col, share_col, contrib_col, label_until = 3, 4, 7, 3
        else:
            continue
        kind = "Haushaltsausgaben" if name.endswith("a") else "Äquivalenzausgaben"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_expanded(row)
            if len(cells) <= contrib_col:
                continue
            label = ""
            indent = 0
            for col in range(label_until):
                if cells[col].strip():
                    label = cells[col].strip()
                    indent = col
            if not label or label.startswith(("Ausgewählte", "Monatliche", "Alle Haushalte", "Beitragende")):
                continue
            emit19(rows, name, index, euro_col, label, indent, kind, "Euro", cells[euro_col], geo, source_url=URL_19B, prefix="19B")
            emit19(rows, name, index, share_col, label, indent, kind, "%", cells[share_col], geo, source_url=URL_19B, prefix="19B")
            emit19(rows, name, index, contrib_col, label, indent, f"Beitragende Haushalte, {kind}", "Euro", cells[contrib_col], geo, source_url=URL_19B, prefix="19B")


def parse_2014(rows):
    root = ET.parse(ROOT / "_probe" / "at_14k1.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells:
                continue
            label = cells[0].strip()
            if name == "Tabelle_1":
                if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                    continue
                for col, statistic, value_unit in (
                    (1, "Haushaltsausgaben", "Euro"),
                    (2, "Haushaltsausgaben", "%"),
                    (3, "Äquivalenzausgaben", "Euro"),
                    (4, "Äquivalenzausgaben", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, value_unit, cells[col], "Österreich", "2014/15", URL_14, "14K1")
                continue
            if phase == "head":
                if label.startswith("Anzahl"):
                    phase = "data"
                    continue
                if label.startswith("Tabelle"):
                    continue
                for col, cell in enumerate(cells):
                    text = cell.strip()
                    if not text or text.startswith("Ausgewählte"):
                        continue
                    while len(headers) <= col:
                        headers.append([])
                    if text not in headers[col]:
                        headers[col].append(text)
                continue
            if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                continue
            if any("in %" in cell for cell in cells):
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                if col >= len(headers) or not headers[col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2014/15", URL_14, "14K1")


def parse_2014_size(rows):
    root = ET.parse(ROOT / "_probe" / "at_14k2.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        skip = False
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells or skip:
                continue
            label = cells[0].strip()
            if phase == "head":
                if "Unterschiede" in label or any("mehr/weniger" in cell for cell in cells):
                    skip = True
                    continue
                if label.startswith("Anzahl"):
                    phase = "data"
                    continue
                if label.startswith("Tabelle"):
                    continue
                for col, cell in enumerate(cells):
                    text = cell.strip()
                    if not text or text.startswith("Ausgewählte"):
                        continue
                    while len(headers) <= col:
                        headers.append([])
                    if text not in headers[col]:
                        headers[col].append(text)
                continue
            if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                continue
            if any("in %" in cell for cell in cells):
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                if col >= len(headers) or not headers[col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2014/15", URL_14K2, "14K2")


def parse_2014_income(rows):
    root = ET.parse(ROOT / "_probe" / "at_14k3.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells:
                continue
            label = cells[0].strip()
            if phase == "head":
                if label.startswith("Anzahl"):
                    phase = "data"
                    continue
                if label.startswith("Tabelle"):
                    continue
                for col, cell in enumerate(cells):
                    text = cell.strip()
                    if not text or text.startswith("Ausgewählte"):
                        continue
                    while len(headers) <= col:
                        headers.append([])
                    if text not in headers[col]:
                        headers[col].append(text)
                continue
            if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                continue
            if any("in %" in cell for cell in cells):
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                if col >= len(headers) or not headers[col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2014/15", URL_14K3, "14K3")


def parse_2014_food(rows):
    root = ET.parse(ROOT / "_probe" / "at_14k4.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name == "Tabelle_1":
            headers = []
            phase = "head"
            unit = "Euro"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells:
                    continue
                label = cells[0].strip()
                if phase == "head":
                    if label.startswith("Anzahl"):
                        phase = "data"
                        continue
                    if label.startswith("Tabelle"):
                        continue
                    for col, cell in enumerate(cells):
                        text = cell.strip()
                        if not text or text.startswith("Ausgewählte"):
                            continue
                        while len(headers) <= col:
                            headers.append([])
                        if text not in headers[col]:
                            headers[col].append(text)
                    continue
                if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                    continue
                if any("in %" in cell for cell in cells):
                    unit = "%"
                    continue
                if not label:
                    continue
                for col in range(1, len(cells)):
                    if col >= len(headers) or not headers[col]:
                        continue
                    emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2014/15", URL_14K4, "14K4")
        elif name in {"Tabelle_2", "Tabelle_3", "Tabelle_4", "Tabelle_5"}:
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                numbers = [(col, cell) for col, cell in enumerate(cells) if printed(cell)[0] is not None]
                if len(numbers) != 3:
                    continue
                label = next((cell.strip() for cell in cells if cell.strip() and printed(cell)[0] is None), "")
                if not label or label.startswith(("Tabelle", "Ausgewählte", "Q:", "Anzahl", "in ")):
                    continue
                _count_col, euro_col, share_col = (item[0] for item in numbers)
                emit19(rows, name, index, euro_col, label, 0, "Haushaltsausgaben", "Euro", cells[euro_col], "Österreich", "2014/15", URL_14K4, "14K4")
                emit19(rows, name, index, share_col, label, 0, "Haushaltsausgaben", "%", cells[share_col], "Österreich", "2014/15", URL_14K4, "14K4")


def parse_2014_more(rows):
    states = [
        (1, 2, "Österreich"),
        (3, 4, "Burgenland"),
        (5, 6, "Kärnten"),
        (7, 8, "Niederösterreich"),
        (9, 10, "Oberösterreich"),
        (11, 12, "Salzburg"),
        (13, 14, "Steiermark"),
        (15, 16, "Tirol"),
        (17, 18, "Vorarlberg"),
        (19, 20, "Wien"),
    ]
    root = ET.parse(ROOT / "_probe" / "at_14more.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name in {"B_01_1", "B_01_2"}:
            kind = "Haushaltsausgaben" if name.endswith("1") else "Äquivalenzausgaben"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_expanded(row)
                if len(cells) <= 10:
                    continue
                label = ""
                indent = 0
                for col in range(6):
                    if cells[col].strip():
                        label = cells[col].strip()
                        indent = col
                if not label or label.startswith(("Anzahl", "Ausgewählte", "Monatliche", "Q:", "Haushaltsausgaben", "in ")):
                    continue
                emit19(rows, name, index, 6, label, indent, kind, "Euro", cells[6], "Österreich", "2014/15", URL_14MORE, "14M")
                emit19(rows, name, index, 7, label, indent, kind, "%", cells[7], "Österreich", "2014/15", URL_14MORE, "14M")
                emit19(rows, name, index, 10, label, indent, f"Beitragende Haushalte, {kind}", "Euro", cells[10], "Österreich", "2014/15", URL_14MORE, "14M")
        elif name == "Tab_1":
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Anzahl", "Vergleich", "Hauptgruppen", "Konsumerhebung", "Q:")) or "Haushaltsgröße" in label:
                    continue
                if len(cells) > 1:
                    emit19(rows, name, index, 1, label, 0, "Haushaltsausgaben", "Euro", cells[1], "Österreich", "2009/10", URL_14MORE, "14M")
                if len(cells) > 2:
                    emit19(rows, name, index, 2, label, 0, "Haushaltsausgaben", "Euro", cells[2], "Österreich", "2014/15", URL_14MORE, "14M")
                if len(cells) > 3:
                    emit19(rows, name, index, 3, label, 0, "Nominelle Veränderung", "%", cells[3], "Österreich", "2009/10–2014/15", URL_14MORE, "14M")
        elif name == "Tab_3":
            kind = "Haushaltsausgaben"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith("Äquivalenzausgaben"):
                    kind = "Äquivalenzausgaben"
                if label.startswith(("Anzahl", "Monatliche", "Ausgewählte", "Q:")) or "Haushaltsgröße" in label:
                    continue
                for euro_col, share_col, geo in states:
                    if euro_col < len(cells):
                        emit19(rows, name, index, euro_col, label, 0, kind, "Euro", cells[euro_col], geo, "2014/15", URL_14MORE, "14M")
                    if share_col < len(cells):
                        emit19(rows, name, index, share_col, label, 0, kind, "%", cells[share_col], geo, "2014/15", URL_14MORE, "14M")
        elif name == "Tab_4":
            headers = []
            phase = "head"
            unit = "Euro"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells:
                    continue
                label = cells[0].strip()
                if phase == "head":
                    if label.startswith("Anzahl"):
                        phase = "data"
                        continue
                    if label.startswith("Monatliche"):
                        continue
                    for col, cell in enumerate(cells):
                        text = cell.strip()
                        if not text or text.startswith("Ausgewählte"):
                            continue
                        while len(headers) <= col:
                            headers.append([])
                        if text not in headers[col]:
                            headers[col].append(text)
                    continue
                if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                    continue
                if any(cell.strip() == "Haushaltsausgaben in %" or cell.strip().endswith(" in %") for cell in cells):
                    unit = "%"
                    continue
                if not label:
                    continue
                for col in range(1, len(cells)):
                    if col >= len(headers) or not headers[col]:
                        continue
                    emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2014/15", URL_14MORE, "14M")
        elif name == "Tab_5":
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Lebensmittel und", "Ausgewählte", "Q:")):
                    continue
                if len(cells) > 1:
                    emit19(rows, name, index, 1, label, 0, "Ausgabenanteile", "%", cells[1], "Österreich", "1974", URL_14MORE, "14M")
                if len(cells) > 2:
                    emit19(rows, name, index, 2, label, 0, "Ausgabenanteile", "%", cells[2], "Österreich", "2014/15", URL_14MORE, "14M")


def parse_2009(rows):
    root = ET.parse(ROOT / "_probe" / "at_09.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name in {"Tabelle_1", "Tabelle_2"}:
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Anzahl", "Monatliche", "Ausgewählte", "Q:")):
                    continue
                for col, statistic, unit in (
                    (1, "Haushaltsausgaben", "Euro"),
                    (2, "Haushaltsausgaben", "%"),
                    (3, "Äquivalenzausgaben", "Euro"),
                    (4, "Äquivalenzausgaben", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, unit, cells[col], "Österreich", "2009/10", URL_09, "09")
        elif name in {"Tabelle_4", "Tabelle_5"}:
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Anzahl", "Vergleich", "Ausgewählte", "Q:")):
                    continue
                columns = (
                    (1, "2004/05", "Haushaltsausgaben" if name == "Tabelle_4" else "Äquivalenzausgaben", "Euro"),
                    (2, "2004/05", "Haushaltsausgaben" if name == "Tabelle_4" else "Äquivalenzausgaben", "%"),
                    (3, "2009/10", "Haushaltsausgaben" if name == "Tabelle_4" else "Äquivalenzausgaben", "Euro"),
                    (4, "2009/10", "Haushaltsausgaben" if name == "Tabelle_4" else "Äquivalenzausgaben", "%"),
                    (5, "2004/05–2009/10", "Nominelle Veränderung", "%"),
                )
                for col, year, statistic, unit in columns:
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, unit, cells[col], "Österreich", year, URL_09, "09")
        elif name in {"Tabelle_3", "Tabelle_7", "Tabelle_8", "Tabelle_9", "Tabelle_10", "Tabelle_11"}:
            headers = []
            phase = "head"
            unit = "Euro"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells:
                    continue
                label = cells[0].strip()
                if phase == "head":
                    if label.startswith("Anzahl"):
                        phase = "data"
                        continue
                    if label.startswith("Monatliche"):
                        continue
                    for col, cell in enumerate(cells):
                        text = cell.strip().replace("Ober-österreich", "Oberösterreich")
                        if not text or text.startswith("Ausgewählte"):
                            continue
                        while len(headers) <= col:
                            headers.append([])
                        if text not in headers[col]:
                            headers[col].append(text)
                    continue
                if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                    continue
                if any("in %" in cell for cell in cells):
                    unit = "%"
                    continue
                if not label:
                    continue
                for col in range(1, len(cells)):
                    if col >= len(headers) or not headers[col]:
                        continue
                    emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2009/10", URL_09, "09")


def parse_2004(rows):
    root = ET.parse(ROOT / "_probe" / "at_04.xml").getroot()
    groups = {"tab_1_12", "tab_1_17", "tab_2_2", "tab_2_5", "tab_2_11", "tab_3_1", "tab_3_4", "tab_3_12"}
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name == "tab_1_1":
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Monatliche", "Ausgewählte", "Anzahl", "Q:")):
                    continue
                for col, statistic, unit in (
                    (1, "Haushaltsausgaben", "Euro"),
                    (2, "Haushaltsausgaben", "%"),
                    (3, "Äquivalenzausgaben", "Euro"),
                    (4, "Äquivalenzausgaben", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, unit, cells[col], "Österreich", "2004/05", URL_04, "04")
        elif name == "tab":
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Monatliche", "Ausgewählte", "Anzahl", "Q:")):
                    continue
                columns = (
                    (1, "1999/2000", "Haushaltsausgaben", "Euro"),
                    (2, "1999/2000", "Haushaltsausgaben", "%"),
                    (3, "2004/05", "Haushaltsausgaben", "Euro"),
                    (4, "2004/05", "Haushaltsausgaben", "%"),
                    (5, "1999/2000–2004/05", "Nominelle Veränderung", "%"),
                )
                for col, year, statistic, unit in columns:
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, unit, cells[col], "Österreich", year, URL_04, "04")
        elif name in groups:
            headers = []
            phase = "head"
            unit = "Euro"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells:
                    continue
                label = cells[0].strip()
                if phase == "head":
                    if label.startswith("Anzahl"):
                        phase = "data"
                        continue
                    if label.startswith("Monatliche"):
                        continue
                    for col, cell in enumerate(cells):
                        text = cell.strip()
                        if not text or text.startswith("Ausgewählte"):
                            continue
                        while len(headers) <= col:
                            headers.append([])
                        if text not in headers[col]:
                            headers[col].append(text)
                    continue
                if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                    continue
                if any("in %" in cell for cell in cells):
                    unit = "%"
                    continue
                if not label:
                    continue
                for col in range(1, len(cells)):
                    if col >= len(headers) or not headers[col]:
                        continue
                    emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2004/05", URL_04, "04")


def parse_1999(rows):
    root = ET.parse(ROOT / "_probe" / "at_99.xml").getroot()
    states = ["Österreich", "Burgenland", "Kärnten", "Niederösterreich", "Oberösterreich", "Salzburg", "Steiermark", "Tirol", "Vorarlberg", "Wien"]
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if name == "Tabelle_1":
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Monatliche", "Ausgewählte", "Anzahl", "Q:")):
                    continue
                for col, statistic, unit in (
                    (1, "Haushaltsausgaben", "Euro"),
                    (2, "Haushaltsausgaben", "%"),
                    (3, "Äquivalenzausgaben", "Euro"),
                    (4, "Äquivalenzausgaben", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, unit, cells[col], "Österreich", "1999/2000", URL_99, "99")
        elif name == "Tabelle_3":
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells or not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Monatliche", "Ausgabengruppen", "Anzahl", "Q:")):
                    continue
                columns = (
                    (1, "1999/2000", "Haushaltsausgaben", "Euro"),
                    (2, "1999/2000", "Haushaltsausgaben", "%"),
                    (3, "1993/94", "Haushaltsausgaben", "Euro"),
                    (4, "1993/94", "Haushaltsausgaben", "%"),
                    (5, "1993/94–1999/2000", "Nominelle Veränderung", "%"),
                )
                for col, year, statistic, unit in columns:
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, unit, cells[col], "Österreich", year, URL_99, "99")
        elif name == "Tabelle_2":
            kind = "Haushaltsausgaben"
            for index, row in enumerate(table.findall("table:table-row", NS)):
                cells = cells_office(row)
                if not cells:
                    continue
                if any(cell.strip() == "Äquivalenzausgaben" for cell in cells) and all(cell.strip() in {"", "Äquivalenzausgaben"} for cell in cells):
                    kind = "Äquivalenzausgaben"
                    continue
                if not cells[0].strip():
                    continue
                label = cells[0].strip()
                if label.startswith(("Monatliche", "Ausgabengruppen", "Anzahl", "Q:")) or label == "Äquivalenzausgaben":
                    continue
                for index_state, geo in enumerate(states):
                    euro = 1 + index_state * 2
                    if euro < len(cells):
                        emit19(rows, name, index, euro, label, 0, kind, "Euro", cells[euro], geo, "1999/2000", URL_99, "99")
                    if euro + 1 < len(cells):
                        emit19(rows, name, index, euro + 1, label, 0, kind, "%", cells[euro + 1], geo, "1999/2000", URL_99, "99")


def parse_2019_social(rows):
    root = ET.parse(ROOT / "_probe" / "at_19k1.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells:
                continue
            label = cells[0].strip()
            if name == "Tabelle_1":
                if label.startswith(("Anzahl", "Tabelle", "Ausgewählte")) or "Haushaltsgröße" in label:
                    continue
                for col, statistic, value_unit in (
                    (1, "Haushaltsausgaben", "Euro"),
                    (2, "Haushaltsausgaben", "%"),
                    (3, "Äquivalenzausgaben", "Euro"),
                    (4, "Äquivalenzausgaben", "%"),
                ):
                    if col < len(cells):
                        emit19(rows, name, index, col, label, 0, statistic, value_unit, cells[col], "Österreich", "2019/20", URL_19K1, "19K1")
                continue
            if phase == "head":
                if label.startswith("Anzahl"):
                    phase = "data"
                    continue
                if label.startswith("Tabelle"):
                    continue
                for col, cell in enumerate(cells):
                    text = cell.strip()
                    if not text or text.startswith("Ausgewählte"):
                        continue
                    while len(headers) <= col:
                        headers.append([])
                    if text not in headers[col]:
                        headers[col].append(text)
                continue
            if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                continue
            if any("in %" in cell for cell in cells):
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                if col >= len(headers) or not headers[col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2019/20", URL_19K1, "19K1")


def parse_2019_size(rows):
    root = ET.parse(ROOT / "_probe" / "at_19k2.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        skip = False
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells or skip:
                continue
            joined = " ".join(cell.strip() for cell in cells)
            if "Unterschiede" in joined or "mehr/weniger" in joined:
                skip = True
                continue
            label = cells[0].strip()
            if phase == "head":
                if label.startswith("Anzahl"):
                    phase = "data"
                    continue
                if label.startswith("Tabelle"):
                    continue
                for col, cell in enumerate(cells):
                    text = cell.strip()
                    if not text or text.startswith("Ausgewählte"):
                        continue
                    while len(headers) <= col:
                        headers.append([])
                    if text not in headers[col]:
                        headers[col].append(text)
                continue
            if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                continue
            if any("in %" in cell for cell in cells) and "(=100 %)" not in label:
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                if col >= len(headers) or not headers[col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2019/20", URL_19K2, "19K2")
            if "(=100 %)" in label:
                unit = "%"


def parse_2019_income(rows):
    root = ET.parse(ROOT / "_probe" / "at_19k3.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells:
                continue
            label = cells[0].strip()
            if phase == "head":
                if label.startswith("Anzahl"):
                    phase = "data"
                    continue
                if label.startswith("Tabelle"):
                    continue
                for col, cell in enumerate(cells):
                    text = cell.strip()
                    if not text or text.startswith("Ausgewählte"):
                        continue
                    while len(headers) <= col:
                        headers.append([])
                    if text not in headers[col]:
                        headers[col].append(text)
                continue
            if label.startswith("Anzahl") or "Haushaltsgröße" in label:
                continue
            if any("in %" in cell for cell in cells) and "(=100 %)" not in label:
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                if col >= len(headers) or not headers[col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[col]), unit, cells[col], "Österreich", "2019/20", URL_19K3, "19K3")
            if "(=100 %)" in label:
                unit = "%"


def parse_2019_dwelling(rows):
    root = ET.parse(ROOT / "_probe" / "at_19k4.xml").getroot()
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        if not name or not name.startswith("Tabelle_"):
            continue
        headers = []
        phase = "head"
        unit = "Euro"
        offset = None
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = cells_office(row)
            if not cells:
                continue
            label = cells[0].strip()
            if phase == "head":
                if label.startswith("Anzahl"):
                    phase = "data"
                else:
                    if label.startswith("Tabelle"):
                        continue
                    for col, cell in enumerate(cells):
                        text = cell.strip()
                        if not text or text.startswith("Ausgewählte"):
                            continue
                        while len(headers) <= col:
                            headers.append([])
                        if text not in headers[col]:
                            headers[col].append(text)
                    continue
            if offset is None:
                header_at = next((col for col, parts in enumerate(headers) if parts), None)
                value_at = next((col for col, cell in enumerate(cells) if col and printed(cell)[0] is not None), None)
                if header_at is None or value_at is None:
                    continue
                offset = header_at - value_at
            if label.startswith("Anzahl") or "Haushaltsgröße" in label or "Wohnungsgröße" in label:
                continue
            if any("in %" in cell for cell in cells) and "(=100 %)" not in label:
                unit = "%"
                continue
            if not label:
                continue
            for col in range(1, len(cells)):
                header_col = col + offset
                if header_col < 0 or header_col >= len(headers) or not headers[header_col]:
                    continue
                emit19(rows, name, index, col, label, 0, ", ".join(headers[header_col]), unit, cells[col], "Österreich", "2019/20", URL_19K4, "19K4")
            if "(=100 %)" in label:
                unit = "%"


def main():
    root = ET.parse(ROOT / "_probe" / "at_main.xml").getroot()
    rows = []
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        section = "Haushaltsausgaben"
        for index, row in enumerate(table.findall("table:table-row", NS)):
            cells = row_cells(row)
            if not cells or cells[0].startswith("Q:"):
                continue
            if name == "Tab_1a" and len(cells) == 1 and "ausgaben" in cells[0].casefold():
                section = cells[0]
                continue
            if not re.fullmatch(r"\d+", cells[0]) or len(cells) < 3:
                continue
            code, category = cells[0], cells[1]
            if name == "Tab_1a":
                emit(rows, "1a", index, code, category, [
                    (2, f"Monatsdurchschnitt, {section}", "Euro", cells[2]),
                ])
            elif name == "Tab_1b":
                pairs = [
                    (2, "Haushaltsausgaben", "Euro"),
                    (3, "Haushaltsausgaben", "%"),
                    (4, "Äquivalenzausgaben", "Euro"),
                    (5, "Äquivalenzausgaben", "%"),
                ]
                emit(rows, "1b", index, code, category, [
                    (col, statistic, unit, cells[col]) for col, statistic, unit in pairs if col < len(cells)
                ])
            elif name in {"Tab_2a", "Tab_2b"}:
                kind = "Haushaltsausgaben" if name == "Tab_2a" else "Äquivalenzausgaben"
                pairs = [
                    (2, f"Alle Haushalte, {kind}", "Euro"),
                    (3, f"Alle Haushalte, {kind}", "%"),
                    (6, f"Beitragende Haushalte, {kind}", "Euro"),
                ]
                emit(rows, name[-2:], index, code, category, [
                    (col, statistic, unit, cells[col]) for col, statistic, unit in pairs if col < len(cells)
                ])
    parse_states(rows)
    parse_sizes(rows)
    parse_municipalities(rows)
    parse_urbanization(rows)
    parse_settlement(rows)
    parse_age(rows)
    parse_education(rows)
    parse_origin(rows)
    parse_job(rows)
    parse_employed(rows)
    parse_pension(rows)
    parse_one_person(rows)
    parse_composition(rows)
    parse_workers(rows)
    parse_two_adults(rows)
    parse_pension_home(rows)
    parse_percentiles(rows)
    parse_compare(rows)
    parse_2019(rows)
    parse_teil_b(rows)
    parse_2014(rows)
    parse_2014_size(rows)
    parse_2014_income(rows)
    parse_2014_food(rows)
    parse_2014_more(rows)
    parse_2009(rows)
    parse_2004(rows)
    parse_1999(rows)
    parse_2019_social(rows)
    parse_2019_size(rows)
    parse_2019_income(rows)
    parse_2019_dwelling(rows)
    total = next(row for row in rows if row["id"] == "AT-KE-1b-3-2")
    food = next(row for row in rows if row["category_code"] == "01" and row["id"].startswith("AT-KE-1b-") and row["unit"] == "Euro" and row["statistic"] == "Haushaltsausgaben")
    share = next(row for row in rows if row["category_code"] == "01" and row["id"].startswith("AT-KE-1b-") and row["unit"] == "%" and row["statistic"] == "Haushaltsausgaben")
    grain = next(row for row in rows if row["category"] == "Getreide" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
    land = next(row for row in rows if row["geo"] == "Burgenland" and row["category_code"] == "01" and row["unit"] == "Euro" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
    person = next(row for row in rows if row["id"].startswith("AT-KE-GR-") and row["category_code"] == "01" and row["statistic"].startswith("1 Person, Haushalts") and row["unit"] == "Euro")
    small = next(row for row in rows if row["id"].startswith("AT-KE-GK-") and "bis 2 500" in row["geo"] and row["category_code"] == "01" and row["unit"] == "Euro" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
    dense = next(row for row in rows if row["geo"] == "Dicht besiedelte Gebiete" and row["category_code"] == "01" and row["unit"] == "Euro" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
    city = next(row for row in rows if row["geo"] == "Überwiegend städtische Regionen" and row["category_code"] == "01" and row["unit"] == "Euro" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
    young = next(row for row in rows if row["id"].startswith("AT-KE-AG-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("< 30 Jahre, Haushalts") and row["unit"] == "Euro")
    median = next(row for row in rows if row["id"].startswith("AT-KE-AG-Tab_1a-") and row["category"] == "Haushaltsausgaben" and row["statistic"] == "Median, < 30 Jahre")
    oldest = next(row for row in rows if row["id"].startswith("AT-KE-AG-Tab_3a-") and row["category_code"] == "00" and row["statistic"].startswith(">= 80 Jahre, Haushalts") and row["unit"] == "Euro")
    school = next(row for row in rows if row["id"].startswith("AT-KE-ED-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("(Max.) Pflichtschule, Haushalts") and row["unit"] == "Euro")
    school_median = next(row for row in rows if row["statistic"] == "Median, Höchste abgeschlossene Schulbildung, (Max.) Pflichtschule" and row["category"] == "Haushaltsausgaben")
    degree = next(row for row in rows if row["id"].startswith("AT-KE-ED-Tab_2a-") and row["category_code"] == "00" and row["statistic"].startswith("Akad. Ausbildung, Haushalts") and row["unit"] == "Euro")
    male = next(row for row in rows if row["id"].startswith("AT-KE-SX-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("männlich, Haushalts") and row["unit"] == "Euro")
    male_median = next(row for row in rows if row["statistic"] == "Median, Geschlecht der Referenzperson, Männlich" and row["category"] == "Haushaltsausgaben")
    foreign = next(row for row in rows if row["id"].startswith("AT-KE-SX-Tab_3a-") and row["category_code"] == "00" and row["statistic"].startswith("Staatsbürgerschaft, Nicht-Österreich, Insgesamt, Haushalts") and row["unit"] == "Euro")
    employed = next(row for row in rows if row["id"].startswith("AT-KE-JB-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Erwerbstätig, Haushalts") and row["unit"] == "Euro")
    jobless = next(row for row in rows if row["id"].startswith("AT-KE-JB-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Arbeitslos, Haushalts") and row["unit"] == "Euro")
    job_median = next(row for row in rows if row["statistic"] == "Median, Erwerbstätig" and row["category"] == "Haushaltsausgaben")
    training = next(row for row in rows if row["id"].startswith("AT-KE-JB-Tab_2a-") and row["category"].startswith("Alkoholische") and row["statistic"].startswith("In Ausbildung, Haushalts") and row["unit"] == "Euro")
    worker = next(row for row in rows if row["id"].startswith("AT-KE-EH-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Unselbständige, Arbeiter:innen, Haushalts") and row["unit"] == "Euro")
    helper = next(row for row in rows if row["id"].startswith("AT-KE-EH-Tab_3a-") and row["category_code"] == "01" and row["statistic"].startswith("Unselbständige, Hilfstätigkeit, Haushalts") and row["unit"] == "Euro")
    manager = next(row for row in rows if "Führungskräfte" in row["statistic"] and row["statistic"].startswith("Mittel") and row["category"] == "Haushaltsausgaben")
    retired = next(row for row in rows if row["id"].startswith("AT-KE-PN-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Referenzperson in Pension, Insgesamt, Haushalts") and row["unit"] == "Euro")
    former = next(row for row in rows if row["id"].startswith("AT-KE-PN-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Ehem. Unselbständige, Arbeiter:innen, Haushalts") and row["unit"] == "Euro")
    former_median = next(row for row in rows if row["statistic"] == "Median, Referenzperson in Pension – frühere berufliche Stellung, Ehem. Arbeiter:innen" and row["category"] == "Haushaltsausgaben")
    one_male = next(row for row in rows if row["id"].startswith("AT-KE-EP-Tab_2-") and row["category_code"] == "01" and row["statistic"].startswith("Einpersonenhaushalt, männlich, Haushalts") and row["unit"] == "Euro")
    one_young = next(row for row in rows if row["id"].startswith("AT-KE-EP-Tab_6-") and row["category_code"] == "01" and row["statistic"].startswith("Einpersonenhaushalt, <35 Jahre, Insgesamt") and row["unit"] == "Euro")
    one_low = next(row for row in rows if "Ausbildungsniveau, Niedrig, Männlich" in row["statistic"] and row["statistic"].startswith("Mittel"))
    multi = next(row for row in rows if row["id"].startswith("AT-KE-EM-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Mehrpersonenhaushalte, Haushalts") and row["unit"] == "Euro")
    three = next(row for row in rows if row["id"].startswith("AT-KE-EM-Tab_3a-") and row["category_code"] == "01" and "3 oder mehr Kinder" in row["statistic"] and row["unit"] == "Euro")
    three_median = next(row for row in rows if row["statistic"] == "Median, Mehrpersonenhaushalte, 3 oder mehr Kinder" and row["category"] == "Haushaltsausgaben")
    all_working = next(row for row in rows if row["id"].startswith("AT-KE-EW-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Mehrpersonenhaushalte, Alle erwachsenen Personen") and row["unit"] == "Euro")
    many = next(row for row in rows if row["id"].startswith("AT-KE-EW-Tab_3a-") and row["category_code"] == "01" and "3 oder mehr erwerbstätige" in row["statistic"] and row["unit"] == "Euro")
    many_median = next(row for row in rows if "3 oder mehr Personen" in row["statistic"] and row["statistic"].startswith("Median") and row["category"] == "Haushaltsausgaben")
    adults = next(row for row in rows if row["id"].startswith("AT-KE-MP-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Haushalte mit 2 erwachsenen Personen, Insgesamt") and row["unit"] == "Euro")
    adult_three = next(row for row in rows if row["id"].startswith("AT-KE-MP-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Haushalte mit 2 erwachsenen Personen, 3 oder mehr Kinder") and row["unit"] == "Euro")
    lone = next(row for row in rows if row["id"].startswith("AT-KE-MP-Tab_5a-") and row["category_code"] == "01" and "Insgesamt" in row["statistic"] and row["unit"] == "Euro")
    pension_home = next(row for row in rows if row["id"].startswith("AT-KE-HP-Tab_2a-") and row["category_code"] == "01" and row["statistic"].startswith("Haushalte mit mind. 1 Person in Pension, Insgesamt") and row["unit"] == "Euro")
    pension_job = next(row for row in rows if row["id"].startswith("AT-KE-HP-Tab_2a-") and row["category_code"] == "01" and "1 Person erwerbstätig" in row["statistic"] and row["unit"] == "Euro")
    pension_median = next(row for row in rows if row["statistic"] == "Median, Haushalte mit mind. 1 Person in Pension, insgesamt" and row["category"] == "Haushaltsausgaben")
    decile = next(row for row in rows if row["id"].startswith("AT-KE-PC-Tab_2-") and row["category_code"] == "01" and row["statistic"].startswith("1. Ausgabendezil") and row["unit"] == "Euro")
    top = next(row for row in rows if row["id"].startswith("AT-KE-PC-Tab_2-") and row["category_code"] == "00" and row["statistic"].startswith("10. Ausgabendezil") and row["unit"] == "Euro")
    low_band = next(row for row in rows if row["id"].startswith("AT-KE-PC-Tab_1a-") and "1. Dezil" in row["statistic"])
    earlier = next(row for row in rows if row["id"].startswith("AT-KE-CMP-Tab_2a-") and row["year"] == "2019/20" and row["category_code"] == "01" and row["unit"] == "Euro")
    earlier_share = next(row for row in rows if row["id"].startswith("AT-KE-CMP-Tab_2a-") and row["year"] == "2019/20" and row["category_code"] == "01" and row["unit"] == "%")
    change = next(row for row in rows if row["id"].startswith("AT-KE-CMP-Tab_2a-") and row["category_code"] == "01" and row["statistic"] == "Nominelle Veränderung")
    old_food = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_1_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    old_state = next(row for row in rows if row["geo"] == "Burgenland" and row["year"] == "2019/20" and row["category"] == "Ernährung, alkoholfreie Getränke" and row["unit"] == "Euro")
    old_small = next(row for row in rows if row["geo"] == "Gemeinden mit <= 10 000 Einw." and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro")
    survey_food = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_3_1a-") and row["year"] == "2014/15" and row["category"] == "Ernährung, alkoholfreie Getränke" and row["unit"] == "Euro")
    survey_change = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_3_1a-") and row["year"] == "2014/15–2019/20" and row["category"] == "Ernährung, alkoholfreie Getränke")
    survey_equiv = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_3_1b-") and row["year"] == "2019/20" and row["unit"] == "Euro" and row["indent"] == 0)
    band_food = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_1a-") and row["statistic"].startswith("< 2 782 Euro") and row["category"].startswith("Ernährung,") and row["unit"] == "Euro")
    band_high = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_1a-") and row["statistic"].startswith(">= 2 782 Euro") and row["category"].startswith("Ernährung,") and row["unit"] == "Euro")
    quartile = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_2a-") and row["statistic"].startswith("1. Quartil") and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro")
    decile_food = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_4a_Teil1-") and row["statistic"].startswith("1. Dezil") and row["category"].startswith("Ernährung,") and row["unit"] == "Euro")
    decile_top = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_4a_Teil2-") and row["statistic"].startswith("10. Dezil") and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro")
    equiv_band = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_1b-") and "< 1 892 Euro" in row["statistic"] and row["category"].startswith("Ernährung,") and row["unit"] == "Euro")
    equiv_top = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_2_4b_Teil2-") and row["statistic"].startswith("10. Dezil") and "insgesamt" in row["category"] and row["unit"] == "Euro")
    covid_food = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_5_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Covid-Zeitraum")
    covid_gap = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_5_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Abweichung vom Jahres-durchschnitt")
    pre_food = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_5_2-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Vor-Covid-Zeitraum")
    pre_gap = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_5_2-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Abweichung vom Jahres-durchschnitt")
    covid_bread = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_5_1-") and row["category"] == "Brot, Gebäck" and row["statistic"] == "Covid-Zeitraum")
    detail_food = next(row for row in rows if row["id"].startswith("AT-KE-19B-B6_1a-") and row["category"] == "ERNÄHRUNG, ALKOHOLFREIE GETRÄNKE" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    detail_bread = next(row for row in rows if row["id"].startswith("AT-KE-19B-B6_1a-") and row["category"] == "Brot, Gebäck" and row["statistic"] == "Beitragende Haushalte, Haushaltsausgaben")
    detail_white = next(row for row in rows if row["id"].startswith("AT-KE-19B-B6_1a-") and row["category"] == "Weißbrot, Brösel" and row["statistic"] == "Beitragende Haushalte, Haushaltsausgaben")
    detail_garage = next(row for row in rows if row["id"].startswith("AT-KE-19B-B6_1a-") and row["category"].startswith("Miete für Garage") and row["statistic"] == "Haushaltsausgaben")
    detail_state = next(row for row in rows if row["id"].startswith("AT-KE-19B-B7_1a-") and row["category"] == "ERNÄHRUNG, ALKOHOLFREIE GETRÄNKE" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    detail_wien = next(row for row in rows if row["id"].startswith("AT-KE-19B-B7_9a-") and row["category"] == "ERNÄHRUNG, ALKOHOLFREIE GETRÄNKE" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    detail_wien_paid = next(row for row in rows if row["id"].startswith("AT-KE-19B-B7_9a-") and row["category"] == "ERNÄHRUNG, ALKOHOLFREIE GETRÄNKE" and row["statistic"].startswith("Beitragende"))
    old_main = next(row for row in rows if row["id"].startswith("AT-KE-14K1-Tabelle_1-") and row["category"] == "Ernährung, Alkoholfreie Getränke" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    male_median = next(row for row in rows if row["id"].startswith("AT-KE-14K1-Tabelle_2-") and row["category"] == "Haushaltsausgaben - Median" and "Männlich" in row["statistic"])
    young_mean = next(row for row in rows if row["id"].startswith("AT-KE-14K1-Tabelle_3-") and row["category"].startswith("Haushaltsausgaben - arithm. Mittel") and "Jünger als 30" in row["statistic"])
    young_food = next(row for row in rows if row["id"].startswith("AT-KE-14K1-Tabelle_3-") and row["category"] == "Ernährung, alkoholfreie Getränke" and "Jünger als 30" in row["statistic"])
    worker_median = next(row for row in rows if row["id"].startswith("AT-KE-14K1-Tabelle_11-") and row["category"] == "Haushaltsausgaben - Median" and row["statistic"].endswith("Arbeiter/innen"))
    self_mean = next(row for row in rows if row["id"].startswith("AT-KE-14K1-Tabelle_11-") and row["category"].startswith("Haushaltsausgaben - arithm. Mittel") and row["statistic"].endswith("Selbständige"))
    size_food = next(row for row in rows if row["id"].startswith("AT-KE-14K2-Tabelle_1-") and row["category"].startswith("Ernährung,") and row["statistic"].endswith(", 1") and row["unit"] == "%")
    size_many = next(row for row in rows if row["id"].startswith("AT-KE-14K2-Tabelle_1-") and row["category"] == "Haushaltsausgaben - Median" and row["statistic"].endswith("5 oder mehr"))
    one_male = next(row for row in rows if row["id"].startswith("AT-KE-14K2-Tabelle_2-") and row["category"].startswith("Ernährung,") and row["statistic"].endswith("Alle, Männlich"))
    multi_median = next(row for row in rows if row["id"].startswith("AT-KE-14K2-Tabelle_4-") and row["category"] == "Haushaltsausgaben - Median" and row["statistic"].endswith("Insgesamt"))
    pair_median = next(row for row in rows if row["id"].startswith("AT-KE-14K2-Tabelle_6-") and row["category"] == "Haushaltsausgaben - Median" and row["statistic"].endswith("ohne Kind"))
    pension_median = next(row for row in rows if row["id"].startswith("AT-KE-14K2-Tabelle_9-") and row["category"] == "Haushaltsausgaben - Median" and "beide in Pension" in row["statistic"])
    low_decile = next(row for row in rows if row["id"].startswith("AT-KE-14K3-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben - arithm. Mittel") and row["statistic"].endswith(", 1."))
    high_decile = next(row for row in rows if row["id"].startswith("AT-KE-14K3-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben - arithm. Mittel") and row["statistic"].endswith(", 10."))
    low_food = next(row for row in rows if row["id"].startswith("AT-KE-14K3-Tabelle_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith(", 1."))
    high_food = next(row for row in rows if row["id"].startswith("AT-KE-14K3-Tabelle_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith(", 10."))
    below = next(row for row in rows if row["id"].startswith("AT-KE-14K3-Tabelle_7-") and row["category"].startswith("Haushaltsausgaben - arithm. Mittel") and row["statistic"].endswith("unter Median"))
    above_food = next(row for row in rows if row["id"].startswith("AT-KE-14K3-Tabelle_7-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith("über Median"))
    low_share = next(row for row in rows if row["id"].startswith("AT-KE-14K4-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben - arithm. Mittel") and row["statistic"].endswith("<=5"))
    high_share = next(row for row in rows if row["id"].startswith("AT-KE-14K4-Tabelle_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith(">25"))
    bread = next(row for row in rows if row["id"].startswith("AT-KE-14K4-Tabelle_2-") and row["category"] == "Brot, Getreideprodukte" and row["unit"] == "Euro")
    coffee = next(row for row in rows if row["id"].startswith("AT-KE-14K4-Tabelle_3-") and row["category"] == "Kaffee" and row["unit"] == "Euro")
    wine = next(row for row in rows if row["id"].startswith("AT-KE-14K4-Tabelle_4-") and row["category"] == "Wein" and row["unit"] == "Euro")
    restaurant = next(row for row in rows if row["id"].startswith("AT-KE-14K4-Tabelle_5-") and row["category"] == "Restaurants" and row["unit"] == "Euro")
    more_food = next(row for row in rows if row["id"].startswith("AT-KE-14M-B_01_1-") and row["category"] == "ERNÄHRUNG, ALKOHOLFREIE GETRÄNKE" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    more_bread = next(row for row in rows if row["id"].startswith("AT-KE-14M-B_01_1-") and row["category"] == "Brot, Getreideprodukte" and row["statistic"].startswith("Beitragende"))
    more_equiv = next(row for row in rows if row["id"].startswith("AT-KE-14M-B_01_2-") and row["category"] == "ERNÄHRUNG, ALKOHOLFREIE GETRÄNKE" and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "Euro")
    earlier_food = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_1-") and row["year"] == "2009/10" and row["category"].startswith("Ernährung, Alkoholfreie"))
    earlier_change = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_1-") and row["year"] == "2009/10–2014/15" and row["category"].startswith("Ernährung, Alkoholfreie"))
    state_food = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_3-") and row["geo"] == "Burgenland" and row["category"].startswith("Ernährung, Alkoholfreie") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    wien_food = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_3-") and row["geo"] == "Wien" and row["category"].startswith("Ernährung, Alkoholfreie") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    state_equiv = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_3-") and row["geo"] == "Burgenland" and row["category"].startswith("Ernährung, Alkoholfreie") and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "Euro")
    small_town = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_4-") and row["category"].startswith("Haushaltsausgaben") and row["statistic"].endswith("bis 10 000"))
    town_food = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_4-") and row["category"].startswith("Ernährung, Alkoholfreie") and row["statistic"].endswith("bis 10 000"))
    wien_town = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_4-") and row["category"].startswith("Haushaltsausgaben") and row["statistic"] == "Wien")
    meat_old = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_5-") and row["year"] == "1974" and row["category"].startswith("Fleisch, Fleisch"))
    meat_new = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_5-") and row["year"] == "2014/15" and row["category"].startswith("Fleisch, Fleisch"))
    grain_share = next(row for row in rows if row["id"].startswith("AT-KE-14M-Tab_5-") and row["year"] == "2014/15" and row["category"].startswith("Brot, Getreide"))
    survey_food = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    survey_2014 = next(row for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_3_1a-") and row["year"] == "2014/15" and row["category"] == "Ernährung, alkoholfreie Getränke" and row["unit"] == "Euro")
    survey_share = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_1-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "%")
    survey_equiv = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_1-") and row["category"] == "Verbrauchsausgaben insgesamt" and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "Euro")
    survey_bread = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_2-") and row["category"] == "Brot, Getreideprodukte" and row["unit"] == "Euro")
    old_total = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_4-") and row["year"] == "2004/05" and row["category"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    old_food = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_4-") and row["year"] == "2004/05" and row["category"] == "Ernährung, alkoholfreie Getränke" and row["unit"] == "Euro")
    old_change = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_4-") and row["year"] == "2004/05–2009/10" and row["category"] == "Ernährung, alkoholfreie Getränke")
    wien_mean = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_3-") and row["category"].startswith("Haushaltsausgaben - arithm") and row["statistic"].endswith("Wien"))
    burg_share = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_3-") and row["category"].startswith("Ernährung, Alkoholfreie") and row["statistic"].endswith("Burgenland"))
    five = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_7-") and row["category"] == "Haushaltsausgaben" and row["statistic"].endswith(", 5"))
    five_food = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_7-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith(", 5"))
    woman = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_8-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith("Alle, weiblich"))
    pensioner = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_8-") and row["category"] == "Ernährung, alkoholfreie Getränke" and row["statistic"].endswith("Pensionistinnen, weiblich"))
    small_region = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_9-") and row["category"] == "Haushaltsausgaben" and "weniger als 10 001" in row["statistic"])
    first_band = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_10-") and row["category"] == "Äquivalenzausgaben" and "1. Quartil" in row["statistic"])
    first_band_food = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_10-") and row["category"] == "Ernährung, alkoholfreie Getränke" and "1. Quartil" in row["statistic"])
    first_decile = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_11-") and row["category"].startswith("Äquivalenzausgaben - arithm") and "1. Dezil" in row["statistic"])
    first_decile_food = next(row for row in rows if row["id"].startswith("AT-KE-09-Tabelle_11-") and row["category"] == "Ernährung, alkoholfreie Getränke" and "1. Dezil" in row["statistic"])
    survey_2004 = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_1_1-") and row["category"] == "Ernährung,  Alkoholfreie Getränke" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    survey_2004_total = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_1_1-") and row["category"] == "Verbrauchsausgaben insgesamt" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    young_2004 = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_2_2-") and row["category"] == "Haushaltsausgaben in Euro" and row["statistic"].endswith("jünger als 30"))
    university = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_2_5-") and row["category"] == "Haushaltsausgaben in Euro" and row["statistic"].endswith("Fachhoch-schule"))
    unemployed_food = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_2_11-") and row["category"].startswith("Ernährung") and row["statistic"].endswith("Arbeitslos"))
    five_2004 = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_3_1-") and row["category"] == "Haushaltsausgaben in Euro" and row["statistic"].endswith("5 oder mehr"))
    children_food = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_3_4-") and row["category"].startswith("Ernährung") and row["statistic"].endswith("mind. 3 Kinder"))
    wien_2004 = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_1_17-") and row["category"] == "Haushaltsausgaben in Euro" and row["statistic"] == "Wien")
    band_low = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_1_12-") and row["category"] == "Haushaltsausgaben in Euro" and "Weniger als 10 %" in row["statistic"])
    income_2004 = next(row for row in rows if row["id"].startswith("AT-KE-04-tab_3_12-") and row["category"] == "Äquivalenzausgaben in Euro" and "1. Dezil" in row["statistic"])
    earlier_total = next(row for row in rows if row["id"].startswith("AT-KE-04-tab-") and row["year"] == "1999/2000" and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro")
    earlier_groceries = next(row for row in rows if row["id"].startswith("AT-KE-04-tab-") and row["year"] == "1999/2000" and row["category"] == "Lebensmittel, Alkoholfreie Getränke" and row["unit"] == "Euro")
    reprint_groceries = next(row for row in rows if row["id"].startswith("AT-KE-04-tab-") and row["year"] == "2004/05" and row["category"] == "Lebensmittel, Alkoholfreie Getränke" and row["unit"] == "Euro")
    own_1999 = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_1-") and row["category"] == "Lebensmittel, alkoholfreie Getränke" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    own_equiv = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_1-") and row["category"] == "Verbrauchsausgaben insgesamt" and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "Euro")
    wien_1999 = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_2-") and row["geo"] == "Wien" and row["category"] == "Verbrauchsausgaben insgesamt" and row["statistic"] == "Haushaltsausgaben")
    wien_food = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_2-") and row["geo"] == "Wien" and row["category"].startswith("Lebensmittel, Alkoholfreie") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    wien_equiv_food = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_2-") and row["geo"] == "Wien" and row["category"].startswith("Lebensmittel, Alkoholfreie") and row["statistic"] == "Äquivalenzausgaben" and row["unit"] == "%")
    burg_1999 = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_2-") and row["geo"] == "Burgenland" and row["category"].startswith("Lebensmittel, Alkoholfreie") and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro")
    year_1993 = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_3-") and row["year"] == "1993/94" and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro")
    food_1993 = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_3-") and row["year"] == "1993/94" and row["category"].startswith("Lebensmittel, Alkoholfreie") and row["unit"] == "Euro")
    change_1993 = next(row for row in rows if row["id"].startswith("AT-KE-99-Tabelle_3-") and row["year"] == "1993/94–1999/2000" and row["category"].startswith("Lebensmittel, Alkoholfreie"))
    male_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K1-Tabelle_2-") and row["category"].startswith("Haushaltsausgaben – Median") and row["statistic"].endswith("Männlich"))
    female_food = next(row for row in rows if row["id"].startswith("AT-KE-19K1-Tabelle_2-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith("Weiblich"))
    young_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K1-Tabelle_4-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Jünger als 25"))
    young_share = next(row for row in rows if row["id"].startswith("AT-KE-19K1-Tabelle_4-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith("Jünger als 25"))
    worker_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K1-Tabelle_11-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Arbeiter/ -innen"))
    public_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K1-Tabelle_11-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Öffentlicher Dienst"))
    many_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("5 oder mehr"))
    single_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Einpersonen-haushalte"))
    single_woman = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_2-") and row["category"].startswith("Ernährung, Alkoholfreie") and row["statistic"].endswith(", Weiblich"))
    lone_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_4-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Insgesamt"))
    lone_food = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_4-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith("Insgesamt"))
    children_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_5-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("3 oder mehr Kinder"))
    both_pension = next(row for row in rows if row["id"].startswith("AT-KE-19K2-Tabelle_10-") and row["category"].startswith("Haushaltsausgaben – Median") and row["statistic"].endswith("beide in Pension"))
    low_income = next(row for row in rows if row["id"].startswith("AT-KE-19K3-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith(", 1."))
    low_income_food = next(row for row in rows if row["id"].startswith("AT-KE-19K3-Tabelle_1-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith(", 1."))
    low_equiv = next(row for row in rows if row["id"].startswith("AT-KE-19K3-Tabelle_2-") and row["category"].startswith("Äquivalenzausgaben – arithm") and row["statistic"].endswith(", 1"))
    low_equiv_food = next(row for row in rows if row["id"].startswith("AT-KE-19K3-Tabelle_2-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith(", 1"))
    below_2019 = next(row for row in rows if row["id"].startswith("AT-KE-19K3-Tabelle_7-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("unter Median"))
    above_food = next(row for row in rows if row["id"].startswith("AT-KE-19K3-Tabelle_7-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith("über Median"))
    no_car = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("ohne Pkw"))
    many_cars = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_1-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("3 oder mehr Pkw"))
    no_car_food = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_1-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith("ohne Pkw"))
    house = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_2-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Eigenheim"))
    flat = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_2-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Eigentumswohnung"))
    rented = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_3-") and row["category"].startswith("Haushaltsausgaben – arithm") and row["statistic"].endswith("Nicht-Eigentümerwohnungen, Insgesamt"))
    municipal_food = next(row for row in rows if row["id"].startswith("AT-KE-19K4-Tabelle_3-") and row["category"].startswith("Ernährung, alkoholfreie") and row["statistic"].endswith("Gemeinde-wohnung"))
    marked = sum(1 for row in rows if row.get("note") == "()")
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
    print("...", "band_food", band_food["value"], "band_high", band_high["value"], "quartile", quartile["value"], "decile_food", decile_food["value"], "decile_top", decile_top["value"], "equiv_band", equiv_band["value"], "equiv_top", equiv_top["value"], "marked", marked, flush=True)
    expected = {
        "band_food": (band_food["value"], 279),
        "band_high": (band_high["value"], 504),
        "quartile": (quartile["value"], 1320),
        "decile_food": (decile_food["value"], 185),
        "decile_top": (decile_top["value"], 7810),
        "equiv_band": (equiv_band["value"], 215),
        "equiv_top": (equiv_top["value"], 4880),
        "covid_food": (covid_food["value"], 434),
        "covid_gap": (covid_gap["value"], 10.7),
        "pre_food": (pre_food["value"], 377),
        "pre_gap": (pre_gap["value"], -3.8),
        "covid_bread": (covid_bread["value"], 32.3),
        "detail_food": (detail_food["value"], 392),
        "detail_bread": (detail_bread["value"], 33.6),
        "detail_white": (detail_white["value"], 9.1),
        "detail_garage": (detail_garage["value"], 6.9),
        "detail_state": (detail_state["value"], 380),
        "detail_wien": (detail_wien["value"], 353),
        "detail_wien_paid": (detail_wien_paid["value"], 354),
        "old_main": (old_main["value"], 353),
        "male_median": (male_median["value"], 2850),
        "young_mean": (young_mean["value"], 2440),
        "young_food": (young_food["value"], 10.4),
        "worker_median": (worker_median["value"], 2690),
        "self_mean": (self_mean["value"], 3920),
        "size_food": (size_food["value"], 10.6),
        "size_many": (size_many["value"], 3880),
        "one_male": (one_male["value"], 9.5),
        "multi_median": (multi_median["value"], 3180),
        "pair_median": (pair_median["value"], 2820),
        "pension_median": (pension_median["value"], 2830),
        "low_decile": (low_decile["value"], 1470),
        "high_decile": (high_decile["value"], 5340),
        "low_food": (low_food["value"], 14.4),
        "high_food": (high_food["value"], 10.4),
        "below": (below["value"], 2050),
        "above_food": (above_food["value"], 11.3),
        "low_share": (low_share["value"], 4220),
        "high_share": (high_share["value"], 31.1),
        "bread": (bread["value"], 62.8),
        "coffee": (coffee["value"], 12.0),
        "wine": (wine["value"], 9.3),
        "restaurant": (restaurant["value"], 110),
        "more_food": (more_food["value"], 353),
        "more_bread": (more_bread["value"], 63.4),
        "more_equiv": (more_equiv["value"], 225),
        "earlier_food": (earlier_food["value"], 346),
        "earlier_change": (earlier_change["value"], 1.9),
        "state_food": (state_food["value"], 356),
        "wien_food": (wien_food["value"], 308),
        "state_equiv": (state_equiv["value"], 232),
        "small_town": (small_town["value"], 3210),
        "town_food": (town_food["value"], 11.9),
        "wien_town": (wien_town["value"], 2660),
        "meat_old": (meat_old["value"], 36.8),
        "meat_new": (meat_new["value"], 22.8),
        "grain_share": (grain_share["value"], 19.2),
        "survey_food": (survey_food["value"], 352),
        "survey_2014": (survey_2014["value"], 353),
        "survey_share": (survey_share["value"], 12.1),
        "survey_equiv": (survey_equiv["value"], 1880),
        "survey_bread": (survey_bread["value"], 66.3),
        "old_total": (old_total["value"], 2540),
        "old_food": (old_food["value"], 331),
        "old_change": (old_change["value"], 6.4),
        "wien_mean": (wien_mean["value"], 2680),
        "burg_share": (burg_share["value"], 12.8),
        "five": (five["value"], 4110),
        "five_food": (five_food["value"], 15.6),
        "woman": (woman["value"], 11.4),
        "pensioner": (pensioner["value"], 13.4),
        "small_region": (small_region["value"], 3050),
        "first_band": (first_band["value"], 896),
        "first_band_food": (first_band_food["value"], 18.4),
        "first_decile": (first_decile["value"], 1220),
        "first_decile_food": (first_decile_food["value"], 16.6),
        "survey_2004": (survey_2004["value"], 331),
        "survey_2004_total": (survey_2004_total["value"], 2540),
        "young_2004": (young_2004["value"], 2200),
        "university": (university["value"], 3430),
        "unemployed_food": (unemployed_food["value"], 16.1),
        "five_2004": (five_2004["value"], 3790),
        "children_food": (children_food["value"], 15.3),
        "wien_2004": (wien_2004["value"], 2330),
        "band_low": (band_low["value"], 3430),
        "income_2004": (income_2004["value"], 1020),
        "earlier_total": (earlier_total["value"], 2440),
        "earlier_groceries": (earlier_groceries["value"], 323),
        "reprint_groceries": (reprint_groceries["value"], 326),
        "own_1999": (own_1999["value"], 323),
        "own_equiv": (own_equiv["value"], 1350),
        "wien_1999": (wien_1999["value"], 2460),
        "wien_food": (wien_food["value"], 279),
        "wien_equiv_food": (wien_equiv_food["value"], 10.7),
        "burg_1999": (burg_1999["value"], 328),
        "year_1993": (year_1993["value"], 2260),
        "food_1993": (food_1993["value"], 326),
        "change_1993": (change_1993["value"], -1.1),
        "male_2019": (male_2019["value"], 3000),
        "female_food": (female_food["value"], 12.5),
        "young_2019": (young_2019["value"], 2550),
        "young_share": (young_share["value"], 9.9),
        "worker_2019": (worker_2019["value"], 3150),
        "public_2019": (public_2019["value"], 3930),
        "many_2019": (many_2019["value"], 4480),
        "single_2019": (single_2019["value"], 2150),
        "single_woman": (single_woman["value"], 12.1),
        "lone_2019": (lone_2019["value"], 2900),
        "lone_food": (lone_food["value"], 12.5),
        "children_2019": (children_2019["value"], 4510),
        "both_pension": (both_pension["value"], 3020),
        "low_income": (low_income["value"], 1520),
        "low_income_food": (low_income_food["value"], 15.3),
        "low_equiv": (low_equiv["value"], 1300),
        "low_equiv_food": (low_equiv_food["value"], 16.1),
        "below_2019": (below_2019["value"], 2250),
        "above_food": (above_food["value"], 11.4),
        "no_car": (no_car["value"], 2100),
        "many_cars": (many_cars["value"], 4840),
        "no_car_food": (no_car_food["value"], 13.9),
        "house": (house["value"], 4010),
        "flat": (flat["value"], 3490),
        "rented": (rented["value"], 2630),
        "municipal_food": (municipal_food["value"], 15.4),
    }
    mismatched = {name: pair for name, pair in expected.items() if pair[0] != pair[1]}
    leaked = [row["id"] for row in rows if row["id"].startswith("AT-KE-19A-Tabelle_5_") and row["value"] == 3963.7]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-19B-") and row["value"] in {7139, 3969.3}]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-14K1-") and (row["value"] in {7162, 3804688} or "Haushaltsgröße" in row["category"])]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-14K2-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or "Unterschiede" in row["statistic"])]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-14K3-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] == 7162)]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-14K4-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["unit"] == "Kilo" or row["value"] in {7162, 3800.9})]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-14M-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] in {7162, 3804.7})]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-09-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] in {6534, 3605090, 8400})]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-04-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] == 8400)]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-99-") and (row["category"].startswith("Anzahl") or row["category"].startswith("Q:") or row["unit"] == "Kilo" or row["value"] == 3241.3)]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-19K1-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] in {7139, 3969.3})]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-19K2-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or "mehr/weniger" in row["statistic"] or row["value"] in {7139, 3969.3})]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-19K3-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or row["value"] in {7139, 3969.3})]
    leaked += [row["id"] for row in rows if row["id"].startswith("AT-KE-19K4-") and (row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or "Wohnungsgröße" in row["category"])]
    if leaked:
        mismatched["household_counts"] = leaked
    if mismatched:
        raise SystemExit(mismatched)
    path = ROOT / "at_ke.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
