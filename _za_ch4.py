from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\za_ies.pdf")
text = reader.pages[5].extract_text()
print(text[:2500])
print("===== CH4")
print((reader.pages[49].extract_text() or "")[:1800])
