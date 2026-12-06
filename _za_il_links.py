import re
from pathlib import Path
from pypdf import PdfReader

html = Path(r"D:\555\household-spend\_probe\il.html").read_text(encoding="utf-8", errors="replace")
links = sorted(set(re.findall(r'href="([^"]+\.pdf)"', html, re.I)))
print("pdfs", len(links))
for link in links:
    if "t0" in link.lower() or "household" in link.lower() or "doclib" in link.lower():
        print(link[:180])
print("--- sample")
for link in links[:15]:
    print(link[:180])

reader = PdfReader(r"D:\555\household-spend\_probe\za_ies.pdf")
print("===== ZA page 15")
print(reader.pages[14].extract_text()[:2500])
