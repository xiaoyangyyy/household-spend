# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sr_hho_2017_2019.pdf")
keys = ("uitgav", "bested", "consumpt", "voeding", "expenditure", "food", "inkomen")
for index, page in enumerate(reader.pages[12:40]):
    for line in (page.extract_text() or "").splitlines():
        low = line.lower()
        if any(key in low for key in keys):
            print(index + 13, " ".join(line.split())[:190], flush=True)
