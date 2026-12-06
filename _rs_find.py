from pypdf import PdfReader
reader = PdfReader(r"D:\555\household-spend\_probe\rs_2025.pdf")
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "food and non" in low or "hrana i bezalkohol" in low or "coicop" in low:
        print("page", i + 1, "chars", len(text))
        print(text[:500].replace("\n", " | "))
        print("---")
