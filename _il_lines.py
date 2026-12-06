from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\il_t01.pdf")
print("pages", len(reader.pages))
for i, page in enumerate(reader.pages[:3]):
    print("===== PAGE", i + 1)
    text = page.extract_text() or ""
    for line in text.splitlines():
        low = line.lower()
        if any(token in low for token in ("total", "food", "rice", "bread", "consumption", "meat")):
            print(repr(line[:220]))
