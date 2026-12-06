# -*- coding: utf-8 -*-
import re
from html.parser import HTMLParser
from pathlib import Path


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_cell = False
        self.cell = []
        self.row = []
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.in_table = True
        if self.in_table and tag in ("td", "th"):
            self.in_cell = True
            self.cell = []
        if self.in_table and tag == "tr":
            self.row = []
        if self.in_cell and tag == "br":
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.in_cell:
            text = "".join(self.cell).replace("\u00ad", "")
            text = re.sub(r"\s+", " ", text).strip()
            self.row.append(text)
            self.in_cell = False
        if tag == "tr" and self.row:
            self.rows.append(self.row)
            self.row = []
        if tag == "table":
            self.in_table = False

    def handle_data(self, data):
        if self.in_cell:
            self.cell.append(data)


def show(path):
    parser = Tables()
    parser.feed(Path(path).read_text(encoding="utf-8"))
    print("====", Path(path).name, "rows", len(parser.rows))
    for row in parser.rows:
        print(" | ".join(row))


for name in ("de_evs_dezil_eur.html", "de_evs_dezil_proz.html", "de_evs_ngt.html"):
    show(Path(r"D:\555\household-spend\_probe") / name)
    print()
