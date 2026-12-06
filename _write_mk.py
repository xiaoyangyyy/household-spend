# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from pathlib import Path
from urllib.parse import quote

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend")
BASE = "https://makstat.stat.gov.mk/PXWeb/api/v1/mk/MakStat/ZivotenStandard/AnketaZaPotrosuvackaDomakinstva/"
TABLES = (
    "150_ZivStand_mk_UPOTREBENI_ml.px",
    "275_ZivStand_mk_APDUPdo01_mk.px",
)
UA = "Mozilla/5.0"


def fetch(url, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {"User-Agent": UA}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with OPENER.open(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def query_for(meta):
    return {
        "query": [
            {"code": var["code"], "selection": {"filter": "all", "values": ["*"]}}
            for var in meta["variables"]
        ],
        "response": {"format": "json-stat2"},
    }


def labels_of(dimension):
    category = dimension["category"]
    index = category["index"]
    label = category.get("label", {})
    if isinstance(index, dict):
        codes = [None] * len(index)
        for code, pos in index.items():
            codes[int(pos)] = code
        codes = [(code, label.get(code, code)) for code in codes]
    else:
        codes = [(code, label.get(code, code)) for code in index]
    return codes


def numeric(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        text = value.strip().replace("\u00a0", "").replace(" ", "")
        if text.lower() in {"", ".", "..", "...", "…", "-", "x", "na"}:
            return None
        text = text.replace(",", ".")
        try:
            return float(text) if "." in text else int(text)
        except ValueError:
            return None
    return None


def role(code):
    low = code.casefold()
    if "година" in low:
        return "year"
    if "мерки" in low:
        return "unit"
    if "домаќинство" in low:
        return "household"
    return "category"


def walk(dataset, meta, table_id, source_url):
    order = dataset["id"]
    size = dataset["size"]
    dims = {name: labels_of(dataset["dimension"][name]) for name in order}
    values = dataset["value"]
    pairs = ((int(key), val) for key, val in values.items()) if isinstance(values, dict) else enumerate(values)
    rows = []
    for index, raw in pairs:
        value = numeric(raw)
        if value is None:
            continue
        coords = []
        cursor = index
        for length in reversed(size):
            coords.append(cursor % length)
            cursor //= length
        coords.reverse()
        picked = {name: dims[name][pos][1] for name, pos in zip(order, coords)}
        year = category = unit = household = ""
        for name in order:
            kind = role(name)
            if kind == "year":
                year = picked[name]
            elif kind == "unit":
                unit = picked[name]
            elif kind == "household":
                household = picked[name]
            else:
                category = picked[name]
        row = {
            "id": f"MK-HBS-{table_id.replace('.px', '')}-{index}",
            "geo": household,
            "year": str(year),
            "category": category,
            "indent": 0 if category.casefold().startswith("вкупн") else 1,
            "statistic": meta["title"],
            "value": value,
            "unit": unit,
            "source": "makstat-hbs",
            "table": table_id.replace(".px", ""),
            "source_url": source_url,
            "authority": "Државен завод за статистика",
            "text_language": "mk",
        }
        rows.append(row)
    return rows


def main():
    rows = []
    for name in TABLES:
        url = BASE + quote(name)
        meta = fetch(url)
        data = fetch(url, query_for(meta))
        part = walk(data, meta, name, url)
        rows.extend(part)
        print(name, len(part), meta["title"], flush=True)
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
    food = next(
        row for row in rows
        if row["table"].startswith("150") and row["year"] == "2025"
        and row["geo"] == "вкупно" and row["category"].startswith("01")
        and row["unit"].startswith("просек по домаќинство")
    )
    total = next(
        row for row in rows
        if row["table"].startswith("150") and row["year"] == "2025"
        and row["geo"] == "вкупно" and row["category"].startswith("ВКУПНИ")
        and row["unit"].startswith("просек по домаќинство")
    )
    print("2025 household total", total["value"], "food", food["value"], food["unit"], flush=True)
    path = ROOT / "mk_hbs.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
