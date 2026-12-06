import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\il_t01.pdf")
VAL = re.compile(r"^(~|\d{1,3}(?:,\d{3})*(?:\.\d+)?)(.*)$")
QUINTILES = ["5", "4", "3", "2", "1", "Total"]
started = False
kept = 0
skipped = []
for page_no, page in enumerate(reader.pages, start=1):
    for line in page.extract_text().splitlines():
        if "~" in line and "half" in line.lower() or "symbol" in line.lower() or line.strip().startswith("~"):
            print("NOTE", page_no, line[:180])
        parts = line.split()
        hebrew = []
        while parts and VAL.match(parts[-1]) is None:
            hebrew.append(parts.pop())
            if len(hebrew) > 12:
                break
        hebrew.reverse()
        values = []
        while parts and len(values) < 6 and VAL.match(parts[-1]):
            values.append(VAL.match(parts[-1]).group(1))
            parts.pop()
        values.reverse()
        name = " ".join(parts).strip(" -")
        if len(values) != 6 or not name or not name[0].isalpha():
            if any(ch.isdigit() for ch in line) and "TABLE" not in line and "2021" != line.strip():
                if len(skipped) < 15:
                    skipped.append((page_no, line[:160]))
            continue
        if name.startswith("Consumption expenditures"):
            started = True
        if not started:
            continue
        if name.startswith(("Households", "Average persons", "Average standard", "Average earners", "Average age", "Average years")):
            continue
        kept += 1
        if name in {"Consumption expenditures - total", "Rice", "Food (excl. vegetables and fruit)"}:
            print(name, values, "".join(hebrew)[:40])
print("kept", kept)
print("--- skipped sample")
for item in skipped:
    print(item)
