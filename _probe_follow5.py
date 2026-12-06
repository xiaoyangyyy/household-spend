# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://inetl-ip.gov.tl/category/documents-publication/household-income-and-expenditure-surveys-documents/",
    "https://inetl-ip.gov.tl/category/documents-publication/household-income-and-expenditure-surveys-documents/household-income-and-expenditure-surveys-2011-documents/",
    "https://inetl-ip.gov.tl/household-income-and-expenditure-surveys/",
    "https://www.eso.ky/household-budget-survey-report.html",
    "https://www.eso.ky/household-budget-survey-2023.html",
    "https://www.eso.ky/surveyoflivingconditionshouseholdbudgetsurvey.html",
]
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
KEYS = (".pdf", ".xls", ".xlsx", "hies", "hbs", "expend", "income", "budget", "report", "table")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=20) as response:
        return response.status, response.geturl(), response.read(450000).decode("utf-8", "replace")


for url in URLS:
    try:
        status, final, text = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    print("PAGE", status, len(text), final, flush=True)
    seen = set()
    for href in HREF.findall(text):
        low = href.lower()
        if any(key in low for key in KEYS) and href not in seen:
            seen.add(href)
            print(" ", href[:220], flush=True)
    print("links", len(seen), flush=True)
