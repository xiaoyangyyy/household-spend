# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.ine.st/phocadownload/userupload/Documentos/Inqu%C3%A9ritos/Inqu%C3%A9rito%20aos%20Or%C3%A7amentos%20Familiares%20-IOF/Inquerito%20aos%20orcamentos%20familiares%202017.pdf"
PAGE = "https://www.ine.st/index.php/publicacao/documentos/category/63-inquerito-aos-orcamentos-familiares-iof"
GEO = "São Tomé e Príncipe"
means = []
shares = []


def clean(text):
    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


def thousands(token):
    return int(token.replace(".", ""))


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": "",
        "geo": geo,
        "year": "2017",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "ine-iof",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Instituto Nacional de Estatística",
        "text_language": "pt",
    })


reader = PdfReader(str(ROOT / "_probe" / "st_iof2017.pdf"))
lines = []
for index in (15, 52, 53, 54, 55):
    for line in (reader.pages[index].extract_text() or "").splitlines():
        line = clean(line)
        if line:
            lines.append(line)

mode = None
pending = ""
seen = set()
title = {
    "T9": "Tabela 9. Intervalo de confiança do consumo anual per capita pelo nível educacional do chefe da família",
    "T26": "Tabela 26. Produtos alimentícios consumidos com frequência",
    "T27": "Tabela 27. Divisão dos gastos em grandes grupos",
    "T28": "Tabela 28. Proporção dos gastos por item de consumo",
}
for line in lines:
    if line.startswith("Tabela 9."):
        mode = "T9"
        pending = ""
        continue
    if line.startswith("Tabela 26."):
        mode = "T26"
        pending = ""
        continue
    if line.startswith("Tabela 27."):
        mode = "T27"
        pending = ""
        continue
    if line.startswith("Tabela 28."):
        mode = "T28"
        pending = ""
        continue
    if line.startswith("Tabela ") or line.startswith("Figura ") or line.startswith("Fonte"):
        mode = None
        pending = ""
        continue
    if mode == "T9":
        match = re.match(
            r"(.+?)\s+(\d{1,3}(?:\.\d{3})+)\s+\d{1,3}(?:\.\d{3})+\s+\d{1,3}(?:\.\d{3})+\s+\d{1,3}(?:\.\d{3})+$",
            line,
        )
        if match:
            add(means, "T9", match.group(1), "Consumo anual per capita", thousands(match.group(2)), "STD", title["T9"])
        continue
    if mode == "T26":
        if re.fullmatch(r"\d{8}", line):
            pending = line
            continue
        if pending:
            line = pending + " " + line
            pending = ""
        if not re.search(r"\d+%", line):
            if line[:1].isdigit():
                pending = line
            continue
        match = re.match(r"(\d{8})\s+(.+?)\s+(\d+)%\s+(\d+)%$", line)
        if not match:
            continue
        category = match.group(1) + " " + match.group(2)
        add(shares, "T26", GEO, category, int(match.group(3)), "%", title["T26"])
        add(shares, "T26A", GEO, category, int(match.group(4)), "%", title["T26"] + " Gasto acumulado")
        continue
    if mode == "T27":
        match = re.match(r"(.+?)\s+(\d+)%$", line)
        if match and match.group(1) not in {"Proporção do gasto", "alimentar Gasto acumulado"}:
            add(shares, "T27", GEO, match.group(1), int(match.group(2)), "%", title["T27"])
        continue
    if mode == "T28":
        match = re.match(r"(.+?)\s+(\d+)%\s+(\d+%|-)$", line)
        if not match:
            continue
        category = match.group(1)
        if ("T28", category) in seen:
            continue
        seen.add(("T28", category))
        add(shares, "T28", GEO, category, int(match.group(2)), "%", title["T28"])
        if match.group(3) != "-":
            add(shares, "T28X", GEO, category, int(match.group(3).rstrip("%")), "%", title["T28"] + " (exclui aluguel imputado)")

by_mean = {(row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["category"]): row["value"] for row in shares}
assert by_mean[("Até 6º ano (primário)", "Consumo anual per capita")] == 23920
assert by_mean[("Do 7ºao 12º anos (secundário)", "Consumo anual per capita")] == 35310
assert by_mean[("Ensino Superior", "Consumo anual per capita")] == 89760
assert by_share[("T26", "01111101 Arroz grão longo")] == 7
assert by_share[("T26", "01112101 Pão de 2 dobras")] == 6
assert by_share[("T26A", "01111101 Arroz grão longo")] == 7
assert by_share[("T26A", "01131103 Carapau, peixe de tamanho médio")] == 90
assert by_share[("T27", "Alimento")] == 51
assert by_share[("T27", "Moradia e Saúde")] == 28
assert by_share[("T27", "Outro")] == 21
assert by_share[("T27", "Percentual")] == 100
assert by_share[("T28", "Aluguer-fictício")] == 71
assert by_share[("T28", "Electricidade - conta")] == 14
assert by_share[("T28X", "Electricidade - conta")] == 48
assert by_share[("T28X", "Check-up 12-meses")] == 0
assert ("T28X", "Aluguer-fictício") not in by_share
assert sum(1 for row in shares if row["category"] == "Consulta 3-meses") == 2
values = {row["value"] for row in means + shares}
assert 66.7 not in values
assert 1.152 not in values
assert 3.5 not in values
assert 23.92 not in values

for bucket in (means, shares):
    for index, row in enumerate(bucket, start=1):
        row["id"] = f"ST-IOF-{row['table']}-{index}"

for name, rows in (("st_iof.jsonl", means), ("st_iof_share.jsonl", shares)):
    path = ROOT / name
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(name, len(rows), flush=True)
