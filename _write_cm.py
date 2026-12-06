# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://ins-cameroun.cm/"
PDF = "https://ins-cameroun.cm/wp-content/uploads/2025/07/Depliant-Ecam-5-Fr.pdf"
reader = PdfReader(ROOT / "_probe" / "cm_ecam5_fr.pdf")
TEXT = "\n".join((page.extract_text() or "") for page in reader.pages)
TEXT = TEXT.replace("\u202f", " ").replace("\u00a0", " ")
means = []
shares = []


def clean(token):
    number = Decimal(token.replace(" ", "").replace(",", "."))
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"CM-ECAM-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2022",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "ins-ecam",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Institut National de la Statistique",
        "text_language": "fr",
    })


match = re.search(r"moyenne à\s+1\s*363 FCFA par personne et par jour en 2022", TEXT)
if not match:
    raise SystemExit("welfare")
add(
    means, "BIEN", "Cameroun",
    "consommation totale du ménage par personne et par jour",
    1363, "FCFA",
    "Indicateur de bien-être",
)
education = re.search(
    r"dépense d’éducation dans\s+la dépense totale\s+4,4\s+4,5\s+4,4",
    TEXT,
)
health = re.search(
    r"dépense de santé dans la\s+dépense totale\s+5,5\s+5,5\s+5,5",
    TEXT,
)
if not education or not health:
    raise SystemExit("shares")
for geo, token in zip(("Pauvre", "Non Pauvre", "Ensemble"), ("4,4", "4,5", "4,4")):
    add(shares, "EDU", geo, "dépense d’éducation", clean(token), "%", "Part de la dépense d’éducation dans la dépense totale")
for geo in ("Pauvre", "Non Pauvre", "Ensemble"):
    add(shares, "SAN", geo, "dépense de santé", 5.5, "%", "Part de la dépense de santé dans la dépense totale")

assert all(row["value"] not in {296691, 24724, 813, 38.6, 37.7} for row in means + shares)
for path, rows in ((ROOT / "cm_ecam.jsonl", means), (ROOT / "cm_ecam_share.jsonl", shares)):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
