from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\au.html").read_text(encoding="utf-8", errors="replace")
pos = text.lower().find("65300do001")
print(text[max(0, pos - 400):pos + 200])
print("---")
pos = text.lower().find("65300do011")
print(text[max(0, pos - 400):pos + 200])
