# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.stat-guinee.org/images/Documents/Publications/INS/rapports_enquetes/INS_Rapport_Final_EHCVM%20GUINEE_01_03_2021.pdf"
PAGE = "https://www.stat-guinee.org/index.php/publications-ins/rapports-d-enquetes"
reader = PdfReader(ROOT / "_probe" / "gn_ehcvm.pdf")
TEXT = "\n".join((reader.pages[index].extract_text() or "") for index in (341, 342))
TEXT = TEXT.replace("\u202f", " ").replace("\u00a0", " ")
NUM = re.compile(r"\d{1,3}(?: \d{3}){1,2}(?! \d)")
means = []


def clean(token):
    return int(Decimal(token.replace(" ", "")))


def add(table, geo, category, value, statistic):
    means.append({
        "id": f"GN-EHCVM-{table}-{len(means) + 1}" if False else None,
        "geo": geo,
        "year": "2018/2019",
        "category": category,
        "value": value,
        "unit": "GNF",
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
    j = TEXT.find(end, i + len(start))
    if i < 0 or j < 0:
        raise SystemExit((start, end))
    return TEXT[i:j]


def take(chunk, count, table, categories, statistic):
    for raw in chunk.splitlines():
        line = raw.strip()
        nums = NUM.findall(line)
        if len(nums) != count:
            continue
        label = line[:line.find(nums[0])].strip()
        if not label:
            continue
        for category, token in zip(categories, nums):
            row_index = 1 + sum(1 for row in means if row["table"] == table)
            means.append({
                "id": f"GN-EHCVM-{table}-{row_index}",
                "geo": label,
                "year": "2018/2019",
                "category": category,
                "value": clean(token),
                "unit": "GNF",
                "statistic": statistic,
                "source": "ins-ehcvm",
                "table": table,
                "source_url": PDF,
                "page": PAGE,
                "authority": "Institut National de la Statistique",
                "text_language": "fr",
            })


take(
    block("Transport habillement", "Tableau 11.44"),
    4, "T1144",
    ["Transport", "habillement", "communication", "Énergie"],
    "Tableau 11.44 : Dépense annuelle moyenne des ménages en transport, habillement/chaussures, communication et énergie",
)
take(
    block("Entretien logement bien durable", "Tableau 11.45"),
    5, "T1145",
    ["Entretien logement", "bien durable", "Entretien du corps", "Bijoux", "Autres dépenses"],
    "Tableau 11.45 : Dépense annuelle moyenne des ménages en entretien du corps, entretien de logement, bijoux et autres dépenses",
)


def one(table, geo, category):
    found = [row for row in means if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if len(found) != 1:
        raise SystemExit((table, geo, category, len(found)))
    return found[0]["value"]


assert one("T1144", "Ensemble", "Transport") == 2559927
assert one("T1144", "Ensemble", "Énergie") == 1213476
assert one("T1144", "Ensemble", "communication") == 1473583
assert one("T1144", "Labé", "communication") == 907330
assert one("T1144", "Labé", "Énergie") == 816749
assert one("T1144", "Capital", "Transport") == 3650689
assert one("T1144", "Rural", "habillement") == 1747939
assert one("T1145", "Ensemble", "Entretien logement") == 302598
assert one("T1145", "Ensemble", "bien durable") == 1358007
assert one("T1145", "N'Nzérékoré", "bien durable") == 835640
assert one("T1145", "Conakry", "Bijoux") == 68992
assert len([row for row in means if row["table"] == "T1144"]) == 48
assert len([row for row in means if row["table"] == "T1145"]) == 60

path = ROOT / "gn_ehcvm.jsonl"
with path.open("a", encoding="utf-8", newline="\n") as handle:
    for row in means:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("added", len(means), flush=True)
