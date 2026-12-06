from pathlib import Path
p = Path(r"D:\555\household-spend\_probe\it_flows.json")
raw = p.read_bytes()[:400]
print(raw[:200])
print("size", p.stat().st_size)
text = p.read_text(encoding="utf-8", errors="replace")
print(text[:300])
for token in ("CONSEXP", "dataflow", "spesa", "Spesa", "HOU"):
    print(token, text.lower().count(token.lower()))
