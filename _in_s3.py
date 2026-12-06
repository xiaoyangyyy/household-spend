from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\in_hces.pdf")
for i in range(82, 86):
    print("========", i + 1)
    print(reader.pages[i].extract_text())
