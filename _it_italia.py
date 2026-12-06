from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\it_codes.json").read_text(encoding="utf-8", errors="replace")
idx = text.find("Italia")
print("idx", idx)
print(text[max(0, idx - 180):idx + 80])
print("--- count", text.count("Italia"))
