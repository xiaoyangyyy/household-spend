from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\mx.html").read_text(encoding="utf-8", errors="replace")
print(text[:1500])
