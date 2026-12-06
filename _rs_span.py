import pymupdf
doc = pymupdf.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
page = doc[16]
for block in page.get_text("dict")["blocks"]:
    for line in block.get("lines", []):
        for span in line["spans"]:
            if "maintenance" in span["text"] or "routine" in span["text"]:
                print(round(span["bbox"][0]), round(span["bbox"][1]), span["text"], span["size"])
