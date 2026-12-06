from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\za_ies.pdf")
text = reader.pages[14].extract_text()
for line in text.splitlines():
    if any(ch.isdigit() for ch in line) and "Table" not in line and "P0100" not in line:
        print(repr(line))
