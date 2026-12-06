# -*- coding: utf-8 -*-
"""Destatis EVS 2023 expenditure tables. Separate from the LWR 2024 file."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

PROBE = Path(r"D:\555\household-spend\_probe")
OUT = Path(r"D:\555\household-spend\de_evs.jsonl")
BASE = "https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Einkommen-Konsum-Lebensbedingungen/Konsumausgaben-Lebenshaltungskosten/Tabellen/"


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_cell = False
        self.cell = []
        self.row = []
        self.rows = []
        self.tables = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.in_table = True
            self.rows = []
        if self.in_table and tag in ("td", "th"):
            self.in_cell = True
            self.cell = []
        if self.in_table and tag == "tr":
            self.row = []
        if self.in_cell and tag == "br":
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.in_cell:
            text = "".join(self.cell).replace("\u00ad", "")
            text = re.sub(r"\s+", " ", text).strip()
            self.row.append(text)
            self.in_cell = False
        if tag == "tr" and self.row:
            self.rows.append(self.row)
            self.row = []
        if tag == "table" and self.in_table:
            self.tables.append(self.rows)
            self.in_table = False

    def handle_data(self, data):
        if self.in_cell:
            self.cell.append(data)


def load_tables(name):
    parser = Tables()
    parser.feed((PROBE / name).read_text(encoding="utf-8"))
    return parser.tables


def parse_value(text):
    raw = text.strip()
    if raw in {"", "/", ".", "-", "–", "—", "X", ".."}:
        return None
    mark = None
    wrapped = re.fullmatch(r"\((.+)\)", raw)
    if wrapped:
        mark = "()"
        raw = wrapped.group(1).strip()
    raw = raw.replace("\u00a0", "").replace("\u202f", "").replace(" ", "").replace(",", ".")
    if not re.fullmatch(r"\d+(?:\.\d+)?", raw):
        return None
    value = float(raw) if "." in raw else int(raw)
    return value, mark


def footnotes(text):
    head = re.split(r"\s+(?:/|\(\)|\.) =", text, maxsplit=1)[0]
    found = {}
    for match in re.finditer(r"(\d+):\s*(.*?)(?=\s+\d+:|$)", head):
        found[match.group(1)] = re.sub(r"\s+", " ", match.group(2)).strip(" .")
    return found


def header_note(label):
    match = re.fullmatch(r"(\d{4})(\d)(?: in)? (EUR|%)", label)
    if match:
        return match.group(1), match.group(3), match.group(2)
    match = re.fullmatch(r"(\d{4})(?: in)? (EUR|%)", label)
    if match:
        return match.group(1), match.group(2), None
    match = re.fullmatch(r"(.*[A-Za-z\)])(\d)", label)
    if match:
        return match.group(1).strip(), None, match.group(2)
    return label, None, None


def column_ok(records):
    totals = [row for row in records if row["category"] == "Insgesamt" or row["category"] == "Energie insgesamt"]
    parts = [row for row in records if row not in totals]
    if len(totals) != 1 or not parts:
        return True
    if any(row.get("basis") == "Haushalte mit Angaben" for row in records):
        return True
    got = sum(row["value"] for row in parts)
    target = totals[0]["value"]
    tol = 1.5 if records[0]["unit"] == "%" else 3
    return abs(got - target) <= tol


SPECS = [
    ("de_evs_dezil_eur.html", "dezil-eur", "Deutschland", "2023", "EUR", "privater-konsum-EVS-dezil-eur.html"),
    ("de_evs_dezil_proz.html", "dezil-proz", "Deutschland", "2023", "%", "privater-konsum-EVS-dezil-proz.html"),
    ("de_evs_ngt.html", "ngt-d", "Deutschland", None, None, "pk-ngt-evs_D.html"),
    ("de_evs_ngt_fbg.html", "ngt-fbg", "Früheres Bundesgebiet (ohne Berlin-West)", None, None, "pk-ngt-evs_FBG.html"),
    ("de_evs_ngt_nlb.html", "ngt-nlb", "Neue Länder (einschließlich Berlin)", None, None, "pk-ngt-evs_NLB.html"),
    ("de_evs_ngt_hhgr.html", "ngt-hhgr", "Deutschland", "2023", None, "pk-ngt-hhgr-evs.html"),
    ("de_evs_ngt_hnek.html", "ngt-hnek", "Deutschland", "2023", None, "pk-ngt-hnek-evs.html"),
    ("de_evs_ngt_hhtyp.html", "ngt-hhtyp", "Deutschland", "2023", None, "pk-ngt-hhtyp-evs.html"),
    ("de_evs_energie.html", "energie", "Deutschland", "2023", "EUR", "privater-konsum-EVS-energie-d.html"),
]


def records_from(name, code, geo, year, unit, url):
    tables = load_tables(name)
    found = []
    for table_i, table in enumerate(tables):
        headers = None
        current_unit = unit
        notes = {}
        basis = None
        for row in table:
            if len(row) == 1:
                text = row[0]
                notes.update(footnotes(text))
                if "EUR" in text or "Euro" in text:
                    current_unit = "EUR"
                elif "%" in text:
                    current_unit = "%"
                continue
            if headers is None:
                headers = row
                if code == "energie":
                    basis = "Haushalte mit Angaben" if "mit Angaben" in headers[1] else "Haushalte insgesamt"
                continue
            if len(row) != len(headers):
                print("width", code, len(row), len(headers), row[0][:40])
                continue
            category = row[0]
            for ci, cell in enumerate(row[1:], start=1):
                parsed = parse_value(cell)
                if parsed is None:
                    continue
                value, mark = parsed
                label, header_unit, note_no = header_note(headers[ci])
                cell_year = year
                cell_unit = current_unit
                breakdown = None
                if header_unit:
                    cell_year, cell_unit = label, header_unit
                else:
                    breakdown = label
                if cell_unit is None or cell_year is None:
                    print("no unit", code, category, headers[ci])
                    continue
                record = {
                    "id": f"DE-EVS-{code}-{table_i}-{current_unit or cell_unit}-{len(found)}-{ci}",
                    "geo": geo,
                    "year": cell_year,
                    "category": category,
                    "statistic": "Durchschnitt je Haushalt und Monat",
                    "value": value,
                    "unit": cell_unit,
                    "source": "destatis-evs",
                    "table": code,
                    "source_url": BASE + url,
                    "authority": "Statistisches Bundesamt",
                    "text_language": "de",
                }
                if breakdown:
                    record["breakdown"] = breakdown
                if basis:
                    record["basis"] = basis
                if mark:
                    record["mark"] = mark
                if note_no and note_no in notes:
                    record["note"] = notes[note_no]
                found.append(record)
    return found


def keep(records):
    groups = {}
    for row in records:
        key = (row["table"], row.get("basis", ""), row["year"], row["unit"], row.get("breakdown", ""))
        groups.setdefault(key, []).append(row)
    dropped = []
    kept = []
    for key, group in groups.items():
        if column_ok(group):
            kept.extend(group)
        else:
            dropped.append((key, sum(r["value"] for r in group if r["category"] not in {"Insgesamt", "Energie insgesamt"}), next(r["value"] for r in group if r["category"] in {"Insgesamt", "Energie insgesamt"})))
    for key, got, target in dropped:
        print("drop", key, "parts", got, "total", target)
    return kept


def main():
    rows = []
    for spec in SPECS:
        rows.extend(records_from(*spec))
    rows = keep(rows)
    ids = [row["id"] for row in rows]
    print("rows", len(rows), "unique", len(set(ids)))
    checks = [
        row for row in rows
        if row["geo"] == "Deutschland" and row["year"] == "2023" and row["category"] in {"Insgesamt", "Nahrungsmittel, Getränke und Tabakwaren", "Getreide und Getreideerzeugnisse", "Energie insgesamt", "Gas, Flüssiggas"}
        and row.get("breakdown", "Haushalte insgesamt") in {"Haushalte insgesamt", ""}
        and row.get("basis", "Haushalte insgesamt") == "Haushalte insgesamt"
    ]
    for row in checks:
        print(row["table"], row["unit"], row.get("breakdown", ""), row["value"], row["category"][:40], row.get("mark", ""), (row.get("note") or "")[:40])
    with OUT.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
