import csv
import io
import json
import re
import zipfile
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
PROBE = ROOT / "_probe"


def load(name):
    return json.loads((PROBE / name).read_text(encoding="utf-8"))


def positions(data):
    dims = []
    for key in data["id"]:
        cat = data["dimension"][key]["category"]
        index = cat["index"]
        labels = cat["label"]
        pos = [None] * len(index)
        for code, i in index.items():
            pos[i] = (code, labels.get(code, code))
        dims.append(pos)
    return dims


def walk(data):
    dims = positions(data)
    sizes = data["size"]
    for key, value in data["value"].items():
        if value is None:
            continue
        idx = int(key)
        coords = []
        for size, dim in zip(reversed(sizes), reversed(dims)):
            coords.append(dim[idx % size])
            idx //= size
        coords.reverse()
        yield coords, value


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(path.name, len(rows), flush=True)


def eurostat(name, table, unit_text, prefix):
    data = load(name)
    updated = (data.get("updated") or "")[:10]
    source_url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/" + table + "?format=JSON&lang=en"
    rows = []
    for coords, value in walk(data):
        got = {data["id"][i]: coords[i] for i in range(len(coords))}
        freq, coicop, unit, geo, time = (got["freq"], got["coicop"], got["unit"], got["geo"], got["time"])
        rows.append({
            "id": f"{prefix}-{geo[0]}-{coicop[0]}-{time[0]}",
            "geo": geo[0],
            "geo_name": geo[1],
            "year": time[0],
            "coicop": coicop[0],
            "category": coicop[1],
            "value": value,
            "unit": unit[1],
            "frequency": freq[1],
            "source": "eurostat-hbs",
            "table": table,
            "source_url": source_url,
            "authority": "Eurostat",
            "updated": updated,
            "text_language": "en",
        })
    rows.sort(key=lambda r: (r["geo"], r["coicop"], r["year"]))
    check = next(r for r in rows if r["geo"] == "FR" and r["coicop"] == "CP01" and r["year"] == "2020")
    print("check", table, check["category"], check["value"], check["unit"], flush=True)
    if unit_text not in check["unit"]:
        raise SystemExit("unexpected unit " + check["unit"])
    return rows


share = eurostat("hbs_str.json", "hbs_str_t211", "Per mille", "EU-HBS-PM")
if not any(r["geo"] == "FR" and r["coicop"] == "CP01" and r["year"] == "2020" and r["value"] == 143 for r in share):
    raise SystemExit("France food share is not 143")
write_jsonl(ROOT / "eu_hbs_share.jsonl", share)

pps = eurostat("hbs_exp.json", "hbs_exp_t121", "Purchasing power standard", "EU-HBS-PPS")
write_jsonl(ROOT / "eu_hbs_pps.jsonl", pps)

ca_rows = []
scalars = set()
statuses = set()
with zipfile.ZipFile(PROBE / "ca.zip").open("11100222.csv") as fh:
    for rec in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig")):
        scalars.add(rec["SCALAR_FACTOR"])
        statuses.add(rec["STATUS"])
        if rec["VALUE"] == "":
            continue
        year = rec["REF_DATE"]
        geo = rec["GEO"]
        category = rec["Household expenditures, summary-level categories"]
        vector = rec["VECTOR"]
        ca_rows.append({
            "id": f"CA-SHS-{vector}-{year}",
            "geo": geo,
            "year": year,
            "category": category,
            "value": float(rec["VALUE"]) if "." in rec["VALUE"] else int(rec["VALUE"]),
            "unit": rec["UOM"],
            "statistic": rec["Statistic"],
            "vector": vector,
            "source": "statcan-shs",
            "table": "11100222",
            "source_url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1110022201",
            "authority": "Statistics Canada",
            "text_language": "en",
        })
print("CA scalar", scalars, "status", statuses, flush=True)
ca_rows.sort(key=lambda r: (r["geo"], r["year"], r["category"]))
write_jsonl(ROOT / "ca_shs.jsonl", ca_rows)


def squeeze_ja(text):
    return re.sub(r"\s+", "", text)


def squeeze_en(text):
    return re.sub(r"\s+", " ", text).strip()


wb = openpyxl.load_workbook(PROBE / "jp_vs10.xlsx", read_only=True, data_only=True)
ws = wb[wb.sheetnames[0]]
jp_rows = []
started = False
for excel_row, row in enumerate(ws.iter_rows(values_only=True), start=1):
    name_at = None
    name = None
    for col in range(7, 16):
        if col < len(row) and isinstance(row[col], str) and row[col].strip():
            name_at = col
            name = squeeze_ja(row[col])
            break
    if name == "消費支出":
        started = True
    if not started or not name:
        continue
    en = row[31] if len(row) > 31 and isinstance(row[31], str) else ""
    groups = (("総世帯", 16), ("うち勤労者世帯", 23))
    for group, col in groups:
        value = row[col] if col < len(row) else None
        if isinstance(value, str) or value is None:
            continue
        jp_rows.append({
            "id": f"JP-FIES-2025-r{excel_row}-{col}",
            "geo": "Japan",
            "year": "2025",
            "category": name,
            "category_en": squeeze_en(en),
            "household": group,
            "indent": name_at,
            "value": value,
            "unit": "円",
            "source": "jp-fies",
            "table": "第10表",
            "source_url": "https://www.stat.go.jp/english/data/sousetai/2025n/zuhyou/vs10.xlsx",
            "authority": "Statistics Bureau, Ministry of Internal Affairs and Communications",
            "text_language": "ja",
        })
wb.close()
write_jsonl(ROOT / "jp_fies.jsonl", jp_rows)
food = next(r for r in jp_rows if r["category"] == "食料" and r["household"] == "総世帯")
print("JP food", food["value"], food["category_en"], flush=True)
