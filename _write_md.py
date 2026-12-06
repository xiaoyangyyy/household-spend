# -*- coding: utf-8 -*-
import json
import ssl
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend")
API = "https://statbank.statistica.md/PxWeb/api/v1/ro/"
PAGE = "https://statistica.gov.md/en/statistic_indicator_details/3"
UA = "Mozilla/5.0"


def api_url(path):
    return API + quote(path, safe="/")


def fetch(url, body=None, tries=4):
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {"User-Agent": UA}
    if body is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with OPENER.open(req, timeout=90) as response:
                raw = response.read()
            return json.loads(raw.decode("utf-8"))
        except Exception as exc:
            print("retry", attempt, url[-80:], type(exc).__name__, flush=True)
            time.sleep(2 + attempt * 2)
    return None


def listing(path):
    print("list", path, flush=True)
    data = fetch(api_url(path))
    if not isinstance(data, list):
        print("not a folder", path, flush=True)
        return []
    print("items", len(data), flush=True)
    return data


def query_for(meta):
    return {
        "query": [
            {"code": var["code"], "selection": {"filter": "all", "values": ["*"]}}
            for var in meta["variables"]
        ],
        "response": {"format": "json-stat2"},
    }


def roles(meta):
    category = unit = geo = None
    extra = []
    for var in meta["variables"]:
        code = var["code"]
        low = code.lower()
        if var.get("time") or low == "ani":
            continue
        if low.startswith("unitatea"):
            unit = code
        elif "destinatia" in low or "cheltuielilor" in low:
            category = code
        elif low in {"medii", "regiuni", "regiunea"} or "regiun" in low or low == "medii":
            geo = code
        else:
            extra.append(code)
    return category, unit, geo, extra


def labels_of(dimension):
    category = dimension["category"]
    index = category["index"]
    label = category.get("label", {})
    if isinstance(index, dict):
        codes = [None] * len(index)
        for code, pos in index.items():
            codes[int(pos)] = code
    else:
        codes = list(index)
    return [(code, label.get(code, code)) for code in codes]


def numeric(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        text = value.strip().replace("\u00a0", "").replace(" ", "")
        if text.lower() in {"", ".", "..", "...", "…", "-", "x", "na", "nes", "nec"}:
            return None
        text = text.replace(",", ".")
        try:
            return float(text) if "." in text else int(text)
        except ValueError:
            return None
    return None


def series_slug(series):
    if "2006-2018" in series:
        return "2006"
    if "2014-2018" in series:
        return "2014"
    if "2019-2024" in series:
        return "2019"
    return "2025"


def walk(dataset, meta, table_id, table_name, series, source_url):
    category_code, unit_code, geo_code, extra_codes = roles(meta)
    id_order = dataset["id"]
    size = dataset["size"]
    dims = {dim: labels_of(dataset["dimension"][dim]) for dim in id_order}
    values = dataset["value"]
    if isinstance(values, dict):
        pairs = ((int(key), val) for key, val in values.items())
    else:
        pairs = enumerate(values)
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
        picked = {dim: dims[dim][pos] for dim, pos in zip(id_order, coords)}
        year = ""
        for var in meta["variables"]:
            if var.get("time") or var["code"].lower() == "ani":
                year = picked[var["code"]][1]
        if category_code is None or unit_code is None:
            continue
        category_code_value, category = picked[category_code]
        unit = picked[unit_code][1]
        if geo_code:
            geo = picked[geo_code][1]
        else:
            geo = "Total pe tara"
        parts = [picked[code][1] for code in extra_codes]
        row = {
            "id": f"MD-HBS-{table_id}-{series_slug(series)}-{index}",
            "geo": geo,
            "year": str(year),
            "category": category,
            "category_code": str(category_code_value),
            "indent": 0 if str(category_code_value) == "0" else 1,
            "statistic": meta["title"],
            "value": value,
            "unit": unit,
            "source": "statistica-md-hbs",
            "table": table_id,
            "table_name": table_name.strip(),
            "source_url": source_url,
            "page": PAGE,
            "authority": "Biroul Național de Statistică al Republicii Moldova",
            "text_language": "ro",
        }
        if parts:
            row["breakdown"] = ", ".join(parts)
        if series:
            row["series"] = series
        rows.append(row)
    return rows


def tables_under(path, series):
    found = []
    for item in listing(path):
        item_id = item["id"]
        if item["type"] == "t":
            found.append((path + item_id, item.get("text", item_id), series))
        elif item["type"] == "l":
            found.extend(tables_under(path + item_id + "/", item.get("text", "").strip()))
    return found


def main():
    jobs = tables_under("30 Statistica sociala/04 NIV/NIV020/", "")
    print("tables", len(jobs), flush=True)
    rows = []
    for path, name, series in jobs:
        url = api_url(path)
        meta = fetch(url)
        if not isinstance(meta, dict) or "variables" not in meta:
            print("no meta", path, flush=True)
            continue
        data = fetch(url, query_for(meta))
        if not isinstance(data, dict) or "id" not in data:
            print("no data", path, str(data)[:180] if data else "", flush=True)
            continue
        table_id = path.rsplit("/", 1)[-1].replace(".px", "")
        part = walk(data, meta, table_id, name, series, url)
        rows.extend(part)
        print(table_id, len(part), series[:40], flush=True)
        time.sleep(0.3)
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
    food = "Alimente si bauturi nealcoolice"
    total = "Cheltuieli de consum - total"
    for unit_bit in ("Lei", "Procente"):
        hit = next(
            row for row in rows
            if row["table"] == "NIV020200" and row["year"] == "2025"
            and row["geo"] == "Total pe tara" and row["category"] == (total if unit_bit == "Lei" else food)
            and row["unit"].startswith(unit_bit if unit_bit == "Lei" else "Procente")
            and (unit_bit == "Procente" or row["category"] == total)
        )
        print("check", unit_bit, hit["category"], hit["value"], hit["unit"], flush=True)
    food_lei = next(
        row for row in rows
        if row["table"] == "NIV020200" and row["year"] == "2025"
        and row["geo"] == "Total pe tara" and row["category"] == food
        and row["unit"].startswith("Lei")
    )
    print("food lei", food_lei["value"], flush=True)
    path = ROOT / "md_hbs.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
