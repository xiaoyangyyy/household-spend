# -*- coding: utf-8 -*-
import re
text = open(r"D:\555\household-spend\_probe\at_main.xml", encoding="utf-8").read()
hits = re.findall(r">\(([^<]{0,20})\)<", text)
print("paren", len(hits))
print(hits[:20])
print("styles", set(re.findall(r'number:style:name="([^"]+)"', text)[:30]))
# data styles
for match in re.finditer(r'<number:number-style[^>]*>.*?</number:number-style>', text):
    print(match.group(0)[:240])
