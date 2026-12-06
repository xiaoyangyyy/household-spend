from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\za_ies.pdf")
print("===== TOC")
for i in (4, 5):
    print("---", i + 1)
    print(reader.pages[i].extract_text()[:2200])
print("===== P16")
print(reader.pages[15].extract_text()[:2200])
