from pypdf import PdfReader

path = r"D:\555\household-spend\_probe\my_hes_file.bin"
reader = PdfReader(path)
print("pages", len(reader.pages))
for i, page in enumerate(reader.pages[:3]):
    text = page.extract_text() or ""
    print("---", i + 1, len(text))
    print(text[:700])
