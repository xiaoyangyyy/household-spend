# -*- coding: utf-8 -*-
import re
from pathlib import Path
import xlrd

html = Path(r"D:\555\household-spend\_probe\tt_hbs.html").read_text(encoding="utf-8")
start = html.find('id="wpdtSimpleTable-8"')
end = html.find("</table>", start)
chunk = html[start:end]
rows = re.findall(r"<tr[\s\S]*?</tr>", chunk)
print("html rows", len(rows), flush=True)
for row in rows:
    cells = re.findall(r">([^<]*)</td>", row)
    cells = [re.sub(r"\s+", " ", cell).strip() for cell in cells if cell.strip()]
    if cells:
        print(cells, flush=True)

root = Path(r"D:\555\household-spend\_probe")
for path in sorted(root.glob("tt_5_1[5-9]*.xls"))[:3]:
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_index(0)
    print("FILE", path.name, sheet.nrows, sheet.ncols, flush=True)
    print(" title", repr(sheet.cell_value(1, 0))[:140], flush=True)
    for r in range(3, 8):
        vals = []
        for c in range(min(sheet.ncols, 8)):
            value = sheet.cell_value(r, c)
            if value != "":
                vals.append(str(value)[:28])
        print(" ", r, vals, flush=True)
