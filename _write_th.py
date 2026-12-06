# -*- coding: utf-8 -*-
import json
import re
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path

import openpyxl
import xlrd

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.nso.go.th/nsoweb/storage/survey_detail/2026/20250619101248_63224.zip"
PAGE = "https://www.nso.go.th/nsoweb/nso/survey_detail/qC?set_lang=th"
NOTE_BKK = "กรุงเทพมหานคร และ 3 จังหวัด ได้แก่ จังหวัดนนทบุรี ปทุมธานี และสมุทรปราการ"
NOTE_TOTAL = "ค่าใช้จ่ายทั้งสิ้น หมายถึง ค่าใช้จ่ายที่จำเป็นต้องใช้ในการยังชีพ โดยไม่รวมค่าใช้จ่ายประเภทสะสมทุน เช่น การซื้อบ้าน/ที่ดิน และเงินออม เป็นต้น"
T1 = [
    (2, "ทั่วราชอาณาจักร"),
    (5, "กรุงเทพมหานครและ 3 จังหวัด"),
    (8, "กลาง"),
    (11, "เหนือ"),
    (14, "ตะวันออกเฉียงเหนือ"),
    (17, "ใต้"),
    (20, "ในเขตเทศบาล"),
    (22, "นอกเขตเทศบาล"),
]
T2 = [
    (2, "เฉลี่ยต่อครัวเรือน"),
    (5, "1 - 2"),
    (7, "3 - 4"),
    (9, "5 - 7"),
    (11, "> 8"),
]


def number(value):
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return None
    if not isinstance(value, (int, float)):
        return None
    quantized = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if quantized == quantized.to_integral():
        return int(quantized)
    return float(quantized)


def category_text(value):
    text = value.replace("\n", " ")
    text = re.sub(r"[.\u2026]{2,}", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def indent_of(value):
    return len(value) - len(value.lstrip(" "))


def parse(sheet, geos, table, year):
    title = re.sub(r"\s+", " ", str(sheet.cell(1, 1).value)).strip()
    rows = []
    pending = None
    pending_indent = None
    for row in range(1, sheet.max_row + 1):
        raw = sheet.cell(row, 1).value
        if not isinstance(raw, str) or not raw.strip():
            continue
        stripped = raw.strip()
        if stripped.startswith("หมายเหตุ"):
            break
        if stripped.startswith(("ตาราง", "Table", "ประเภทของ")):
            pending = None
            continue
        values = [(col, geo, number(sheet.cell(row, col).value)) for col, geo in geos]
        if all(value is None for _, _, value in values):
            pending = raw
            pending_indent = indent_of(raw)
            continue
        label = raw
        if pending is not None and indent_of(raw) > pending_indent:
            label = pending.rstrip() + " " + raw.strip()
        pending = None
        category = category_text(label)
        if not category:
            continue
        for col, geo, value in values:
            if value is None:
                continue
            item = {
                "id": f"TH-SES-{year}-{table}-{row}-{col}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": indent_of(label),
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": URL,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            }
            notes = []
            if geo.startswith("กรุงเทพมหานคร"):
                notes.append(NOTE_BKK)
            if "ค่าใช้จ่ายทั้งสิ้น" in category and table == "C1":
                notes.append(NOTE_TOTAL)
            if notes:
                item["note"] = " ".join(notes)
            rows.append(item)
    return rows


T3 = [
    (7, "ค่าใช้จ่ายทั้งสิ้นต่อเดือน", ""),
    (9, "อาหาร, เครื่องดื่มและยาสูบ", ""),
    (11, "ที่อยู่อาศัย เครื่องแต่งบ้าน และเครื่องใช้ต่าง ๆ", "รวมค่าประเมินค่าเช่าบ้านที่ไม่เสียเงิน (รวมบ้านของตนเอง)"),
    (13, "เครื่องนุ่งห่มและรองเท้า", ""),
    (15, "ค่ารักษาพยาบาลและรายจ่ายส่วนบุคคล", ""),
    (17, "ค่าใช้จ่ายเกี่ยวกับการเดินทางและการสื่อสาร", ""),
    (19, "ค่าใช้จ่ายอื่น ๆ", ""),
    (21, "ค่าใช้จ่ายที่ไม่เกี่ยวกับการอุปโภค", "รวมค่าภาษี ของขวัญ เบี้ยประกันภัย ซื้อสลากกินแบ่งและอื่น ๆ"),
]
NOTE_BKK3 = "กรุงเทพมหานคร และ 3 จังหวัด ได้แก่ จังหวัดนนทบุรี ปทุมธานี และสมุทรปราการ"


def parse_t3(sheet, year):
    title = re.sub(r"\s+", " ", str(sheet.cell(2, 1).value)).strip()
    rows = []
    pending = None
    pending_indent = None
    for row in range(15, sheet.max_row + 1):
        raw = sheet.cell(row, 1).value
        if not isinstance(raw, str) or not raw.strip():
            continue
        if raw.strip().startswith("หมายเหตุ"):
            break
        values = [(col, category, note, number(sheet.cell(row, col).value)) for col, category, note in T3]
        if all(value is None for _, _, _, value in values):
            pending = raw
            pending_indent = indent_of(raw)
            continue
        label = raw
        if pending is not None and indent_of(raw) > pending_indent:
            label = pending.rstrip() + " " + raw.strip()
        pending = None
        geo = category_text(label)
        notes = []
        if geo.endswith("จังหวัด3"):
            geo = geo[:-1]
            notes.append(NOTE_BKK3)
        for col, category, note, value in values:
            if value is None:
                continue
            item = {
                "id": f"TH-SES-{year}-C3-{row}-{col}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": indent_of(label),
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": URL,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            }
            extra = list(notes)
            if note:
                extra.append(note)
            if extra:
                item["note"] = " ".join(extra)
            rows.append(item)
    return rows


URL66 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2024/20240702120458_45867.zip"
URL54 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503183342_37701.zip"
URL54K = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230725173358_14990.rar"
URL54C = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503183249_65976.rar"
URL54S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503183619_64839.rar"
URL54GB = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230725173509_82608.rar"
URL56 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503183941_82428.rar"
URL56GB = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503184226_65269.rar"
URL56N = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503184415_82935.rar"
URL56NE = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503184459_55304.rar"
URL56S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503184555_11502.rar"
URL58 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503185048_36501.rar"
URL58GB = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503185248_97276.rar"
URL58C = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503185345_64941.rar"
URL58N = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503185456_28694.rar"
URL58NE = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503185556_60621.rar"
URL58S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503185644_18831.rar"
URL60 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503190844_80518.rar"
URL60N = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503191141_33544.rar"
URL60S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192807_36281.rar"
URL60NE = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192859_65232.rar"
URL60C = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503193206_81502.rar"
URL60GB = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503193312_43628.rar"
URL62 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192622_15846.rar"
URL62B = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192801_84055.rar"
URL62C = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192856_24972.rar"
URL62N = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503193030_79469.rar"
URL62NE = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503193221_54206.rar"
URL62S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503193415_35171.rar"
URL64 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192425_61053.rar"
URL64S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503191200_70345.rar"
URL64NE = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503191349_77628.rar"
URL64N = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503191533_35367.rar"
URL64C = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503191755_47369.rar"
URL64GB = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503192014_92209.rar"
URL44 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503180944_78279.rar"
URL45 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503181401_91012.rar"
URL47 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503181514_82389.rar"
URL49 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503181620_80205.rar"
URL50 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503181722_35013.rar"
URL52 = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503182041_34756.rar"
URL52_GB = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503182206_81683.rar"
URL52_C = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503182307_39250.rar"
URL52_N = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503182354_38454.rar"
URL52_NE = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503182451_52110.rar"
URL52_S = "https://www.nso.go.th/nsoweb/storage/survey_detail/2023/20230503182544_59358.rar"
T47 = [
    (1, "ทั่วราชอาณาจักร"),
    (2, "กทม. และ 3 จังหวัด"),
    (3, "กลาง"),
    (4, "เหนือ"),
    (5, "ตะวันออกเฉียงเหนือ"),
    (6, "ใต้"),
]
T49 = [
    (4, "ทั่วราชอาณาจักร"),
    (6, "กทม. และ 3 จังหวัด1/"),
    (7, "กลาง"),
    (8, "เหนือ"),
    (9, "ตะวันออกเฉียงเหนือ"),
    (10, "ใต้"),
    (12, "ในเขตเทศบาล"),
    (13, "นอกเขตเทศบาล"),
]
T49B = [
    (4, "รวมทั้งสิ้น"),
    (6, "ผู้ถือครองทำการเกษตร ปลูกพืช / เลี้ยงสัตว์ / เพาะเลี้ยง ส่วนใหญ่เป็น เจ้าของที่ดิน"),
    (7, "ผู้ถือครองทำการเกษตร ส่วนใหญ่ เช่าที่ดิน / ทำฟรี"),
    (8, "ผู้ถือครองทำการเกษตร ประมง,ป่าไม้,ล่าสัตว์,หาของป่า,บริการทางการเกษตร"),
    (9, "ผู้ดำเนินธุรกิจ ของตนเอง ที่ไม่ใช่การเกษตร"),
    (10, "ลูกจ้าง ผู้ปฏิบัติงาน วิชาชีพ นักวิชาการ และนักบริหาร"),
    (11, "ลูกจ้าง คนงาน เกษตร"),
    (12, "ลูกจ้าง คนงาน ทั่วไป"),
    (13, "ลูกจ้าง เสมียน พนักงาน พนักงานขาย และให้บริการ"),
    (14, "ลูกจ้าง ผู้ปฏิบัติงาน ในกระบวนการผลิต"),
    (16, "ผู้ไม่ได้ ปฏิบัติงาน เชิงเศรษฐกิจ"),
]
T52R = [
    (4, "ทั่วราชอาณาจักร"),
    (7, "กทม. และ 3 จังหวัด1/"),
    (9, "กลาง"),
    (11, "เหนือ"),
    (13, "ตะวันออกเฉียงเหนือ"),
    (15, "ใต้"),
    (18, "ในเขตเทศบาล"),
    (20, "นอกเขตเทศบาล"),
]
T52B = [(column, geo) for column, (_, geo) in zip((4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25), T49B)]
T54W = [
    (4, "ทั่วราชอาณาจักร"),
    (7, "กทม. และ 3 จังหวัด1/"),
    (9, "กลาง"),
    (11, "เหนือ"),
    (13, "ตะวันออกเฉียงเหนือ"),
    (15, "ใต้"),
    (18, "ในเขตเทศบาล"),
    (20, "นอกเขตเทศบาล"),
]
T54J = [(column, geo) for column, (_, geo) in zip((4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 26), T52B)]
T58J = [
    (4, "รวมทั้งสิ้น"),
    (7, "ผู้ถือครองทำการเกษตร/เพาะเลี้ยง ปลูกพืช/เลี้ยงสัตว์/เพาะเลี้ยง ส่วนใหญ่เป็น เจ้าของที่ดิน"),
    (9, "ส่วนใหญ่ เช่าที่ดิน/ทำฟรี"),
    (11, "ประมง, ป่าไม้, ล่าสัตว์, หาของป่า, บริการทางการเกษตร"),
    (13, "ผู้ประกอบธุรกิจ ของตนเอง ที่ไม่ใช่การเกษตร"),
    (15, "ลูกจ้าง ผู้จัดการ นักวิชาการ และ ผู้ปฏิบัติงานวิชาชีพ"),
    (17, "คนงานเกษตร ป่าไม้ และ ประมง"),
    (19, "คนงาน ด้านการขนส่ง และงานพื้นฐาน"),
    (21, "เสมียน พนักงานขาย และ ให้บริการ"),
    (23, "ผู้ปฏิบัติงาน ในกระบวนการผลิต ก่อสร้างและเหมืองแร่"),
    (26, "ผู้ไม่ได้ ปฏิบัติงาน เชิงเศรษฐกิจ"),
]
C45 = [
    (3, "ค่าใช้จ่ายทั้งหมดต่อเดือน"),
    (4, "อาหาร,เครื่องดื่มและยาสูบ"),
    (5, "เครื่องนุ่งห่มและรองเท้า"),
    (6, "ที่อยู่อาศัย 1/"),
    (7, "ค่าใช้จ่ายเกี่ยวกับยานพาหนะและการสื่อสาร"),
    (8, "ค่ารักษาพยาบาลและรายจ่ายส่วนบุคคล"),
    (9, "ค่าใช้จ่ายอื่นๆ"),
    (10, "ค่าใช้จ่ายที่ไม่เกี่ยวกับการอุปโภค 2/"),
]
C47 = [
    (1, "ค่าใช้จ่ายทั้งหมดต่อเดือน"),
    (2, "อาหาร,เครื่องดื่มและยาสูบ"),
    (3, "เครื่องนุ่งห่มและรองเท้า"),
    (4, "ที่อยู่อาศัย 1/"),
    (5, "ค่าใช้จ่ายเกี่ยวกับยานพาหนะและการสื่อสาร"),
    (6, "ค่ารักษาพยาบาลและรายจ่ายส่วนบุคคล"),
    (7, "ค่าใช้จ่ายอื่นๆ"),
    (8, "ค่าใช้จ่ายที่ไม่เกี่ยวกับการอุปโภค 2/"),
]
T45B = [
    (1, "ทั่วราชอาณาจักร"),
    (2, "ผู้ถือครองทำการเกษตร เป็นเจ้าของที่ดิน"),
    (3, "ผู้ถือครองทำการเกษตร เช่าที่ดิน"),
    (4, "ผู้ดำเนินธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (5, "ลูกจ้าง ผู้ปฏิบัติงานวิชาชีพ นักวิชาการและนักบริหาร"),
    (6, "คนงานเกษตร"),
    (7, "คนงานทั่วไป"),
    (8, "เสมียน พนักงานขาย และให้บริการ"),
    (9, "ผู้ปฏิบัติงานในกระบวนการผลิต"),
    (10, "ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]
T45C = [(col, "กทม. และ 3 จังหวัด" if col == 1 else "กทม. และ 3 จังหวัด, " + label) for col, label in T45B]
T45D = [(col, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด" if col == 1 else "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, " + label) for col, label in T45B]
T45E = [(col, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด" if col == 1 else "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, " + label) for col, label in T45B]


def decile_geos(all_name, bounds):
    geos = [(1, all_name)]
    for col, label in enumerate(bounds, start=2):
        geos.append((col, label if all_name == "ครัวเรือนทั้งหมด" else all_name + ", " + label))
    return geos


T47C = decile_geos("ครัวเรือนทั้งหมด", [
    "ต่ำกว่า 1097", "1098 - 1403", "1404 - 1713", "1714 - 2054", "2055 - 2490",
    "2491 - 3030", "3031 - 3719", "3720 - 4791", "4792 - 6911", "6912 ขึ้นไป",
])


T51 = decile_geos("ครัวเรือนทั้งหมด", [
    "ต่ำกว่า 974", "975 - 1240", "1241 - 1507", "1508 - 1797", "1798 - 2153",
    "2154 - 2615", "2616 - 3232", "3233 - 4193", "4194 - 6067", "6068 ขึ้นไป",
])
T52 = decile_geos("กทม. และ 3 จังหวัด", [
    "ต่ำกว่า 2442", "2443 - 2920", "2921 - 3351", "3352 - 3926", "3927 - 4510",
    "4511 - 5145", "5146 - 6072", "6073 - 7537", "7538 - 10548", "10549 ขึ้นไป",
])
T53 = decile_geos("ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด", [
    "ต่ำกว่า 1316", "1317 - 1742", "1743 - 2112", "2113 - 2505", "2506 - 2961",
    "2962 - 3464", "3465 - 4164", "4165 - 5151", "5152 - 7081", "7082 ขึ้นไป",
])
T54D = decile_geos("นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด", [
    "ต่ำกว่า 889", "890 - 1084", "1085 - 1281", "1282 - 1486", "1487 - 1705",
    "1706 - 1963", "1964 - 2318", "2319 - 2856", "2857 - 3953", "3954 ขึ้นไป",
])
T54 = [
    (5, "เหนือ"),
    (8, "เหนือ ในเขตเทศบาล"),
    (10, "เหนือ นอกเขตเทศบาล"),
]
T54B = [
    (4, "เหนือ"),
    (7, "เหนือ, ผู้ถือครองทำการเกษตร ปลูกพืช / เลี้ยงสัตว์ / เพาะเลี้ยง ส่วนใหญ่เป็นเจ้าของที่ดิน"),
    (9, "เหนือ, ส่วนใหญ่เช่าที่ดิน / ทำฟรี"),
    (11, "เหนือ, ประมง,ป่าไม้, ล่าสัตว์, หาของป่า,บริการทางการเกษตร"),
    (13, "เหนือ, ผู้ดำเนินธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (15, "เหนือ, ลูกจ้าง ผู้ปฏิบัติงานวิชาชีพ นักวิชาการและนักบริหาร"),
    (17, "เหนือ, คนงานเกษตร"),
    (19, "เหนือ, คนงานทั่วไป"),
    (21, "เหนือ, เสมียน พนักงาน พนักงานขาย และให้บริการ"),
    (23, "เหนือ, ผู้ปฏิบัติงานในกระบวนการผลิต"),
    (26, "เหนือ, ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]
T44 = [
    (1, "ทั่วราชอาณาจักร"),
    (2, "กทม. และ 3 จังหวัด"),
    (3, "กลาง"),
    (4, "เหนือ"),
    (5, "ตะวันออกเฉียงเหนือ"),
    (6, "ใต้"),
    (8, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
    (9, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
]
T44B = [
    (1, "ทั่วราชอาณาจักร"),
    (2, "ผู้ถือครองทำการเกษตร เป็นเจ้าของที่ดิน"),
    (3, "ผู้ถือครองทำการเกษตร เช่าที่ดิน 1/"),
    (4, "ผู้ดำเนินธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (5, "ลูกจ้าง ผู้ปฏิบัติงานวิชาชีพ นักวิชาการและนักบริหาร"),
    (6, "คนงานเกษตร"),
    (7, "คนงานทั่วไป"),
    (8, "เสมียน พนักงานขาย และให้บริการ"),
    (9, "ผู้ปฏิบัติงานในกระบวนการผลิต"),
    (10, "ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]
T44C = [
    (1, "ครัวเรือนทั้งหมด"),
    (2, "ต่ำกว่า 878"),
    (3, "879 - 1110"),
    (4, "1111 - 1340"),
    (5, "1341 - 1596"),
    (6, "1597 - 1935"),
    (7, "1936 - 2365"),
    (8, "2366 - 2970"),
    (9, "2971 - 3861"),
    (10, "3862 - 5621"),
    (11, "5622 ขึ้นไป"),
]
T44D = [
    (1, "กทม. และ 3 จังหวัด"),
    (2, "กทม. และ 3 จังหวัด, ต่ำกว่า 2423"),
    (3, "กทม. และ 3 จังหวัด, 2424 - 2931"),
    (4, "กทม. และ 3 จังหวัด, 2932 - 3327"),
    (5, "กทม. และ 3 จังหวัด, 3328 - 3792"),
    (6, "กทม. และ 3 จังหวัด, 3793 - 4391"),
    (7, "กทม. และ 3 จังหวัด, 4392 - 5057"),
    (8, "กทม. และ 3 จังหวัด, 5058 - 5911"),
    (9, "กทม. และ 3 จังหวัด, 5912 - 7269"),
    (10, "กทม. และ 3 จังหวัด, 7270 - 9713"),
    (11, "กทม. และ 3 จังหวัด, 9714 ขึ้นไป"),
]
T44E = [
    (1, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
    (2, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ต่ำกว่า 1147"),
    (3, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1148 - 1525"),
    (4, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1526 - 1824"),
    (5, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1825 - 2191"),
    (6, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 2192 - 2573"),
    (7, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 2574 - 3068"),
    (8, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 3069 - 3699"),
    (9, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 3700 - 4622"),
    (10, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 4623 - 6464"),
    (11, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 6465 ขึ้นไป"),
]
T44F = [
    (1, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
    (2, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ต่ำกว่า 789"),
    (3, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 790 - 987"),
    (4, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 988 - 1158"),
    (5, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1159 - 1316"),
    (6, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1317 - 1506"),
    (7, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1507 - 1753"),
    (8, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 1754 - 2072"),
    (9, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 2073 - 2581"),
    (10, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 2582 - 3575"),
    (11, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, 3576 ขึ้นไป"),
]
T33 = [
    (1, "กทม. และ 3 จังหวัด"),
    (2, "กทม. และ 3 จังหวัด, ผู้ถือครองทำการเกษตร เป็นเจ้าของที่ดิน"),
    (3, "กทม. และ 3 จังหวัด, ผู้ถือครองทำการเกษตร เช่าที่ดิน 1/"),
    (4, "กทม. และ 3 จังหวัด, ผู้ดำเนินธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (5, "กทม. และ 3 จังหวัด, ลูกจ้าง ผู้ปฏิบัติงานวิชาชีพ นักวิชาการและนักบริหาร"),
    (6, "กทม. และ 3 จังหวัด, คนงานเกษตร"),
    (7, "กทม. และ 3 จังหวัด, คนงานทั่วไป"),
    (8, "กทม. และ 3 จังหวัด, เสมียน พนักงานขาย และให้บริการ"),
    (9, "กทม. และ 3 จังหวัด, ผู้ปฏิบัติงานในกระบวนการผลิต"),
    (10, "กทม. และ 3 จังหวัด, ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]
T34 = [
    (1, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
    (2, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ถือครองทำการเกษตร เป็นเจ้าของที่ดิน"),
    (3, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ถือครองทำการเกษตร เช่าที่ดิน"),
    (4, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ดำเนินธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (5, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ลูกจ้าง ผู้ปฏิบัติงานวิชาชีพ นักวิชาการและนักบริหาร"),
    (6, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, คนงานเกษตร"),
    (7, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, คนงานทั่วไป"),
    (8, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, เสมียน พนักงานขาย และให้บริการ"),
    (9, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ปฏิบัติงานในกระบวนการผลิต"),
    (10, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]
T35 = [
    (1, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
    (2, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ถือครองทำการเกษตร เป็นเจ้าของที่ดิน"),
    (3, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ถือครองทำการเกษตร เช่าที่ดิน"),
    (4, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ดำเนินธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (5, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ลูกจ้าง ผู้ปฏิบัติงานวิชาชีพ นักวิชาการและนักบริหาร"),
    (6, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, คนงานเกษตร"),
    (7, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, คนงานทั่วไป"),
    (8, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, เสมียน พนักงานขาย และให้บริการ"),
    (9, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ปฏิบัติงานในกระบวนการผลิต"),
    (10, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]
T44N = [
    (5, "ทั่วราชอาณาจักร"),
    (7, "กทม. และ 3 จังหวัด"),
    (8, "กลาง"),
    (9, "เหนือ"),
    (10, "ตะวันออกเฉียงเหนือ"),
    (11, "ใต้"),
    (13, "ในเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
    (14, "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด"),
]
T6 = [
    (5, "ทั่วราชอาณาจักร"),
    (8, "กทม. และ 3 จังหวัด"),
    (10, "กลาง"),
    (12, "เหนือ"),
    (14, "ตะวันออกเฉียงเหนือ"),
    (16, "ใต้"),
    (19, "ในเขตเทศบาล"),
    (21, "นอกเขตเทศบาล"),
]
T7 = [
    (5, "รวมทั้งสิ้น"),
    (8, "ผู้ถือครองทำการเกษตร/เพาะเลี้ยง ปลูกพืช/เลี้ยงสัตว์/เพาะเลี้ยง ส่วนใหญ่เป็นเจ้าของที่ดิน"),
    (10, "ส่วนใหญ่เช่าที่ดิน/ทำฟรี"),
    (12, "ประมง, ป่าไม้, ล่าสัตว์, หาของป่า, บริการทางการเกษตร"),
    (14, "ผู้ประกอบธุรกิจของตนเองที่ไม่ใช่การเกษตร"),
    (16, "ลูกจ้าง ผู้จัดการ นักวิชาการ และผู้ปฏิบัติงานวิชาชีพ"),
    (18, "คนงานเกษตร ป่าไม้ และประมง"),
    (20, "คนงานด้านการขนส่งและงานพื้นฐาน"),
    (22, "เสมียน พนักงานขาย และให้บริการ"),
    (24, "ผู้ปฏิบัติงานในกระบวนการผลิต ก่อสร้างและเหมืองแร่"),
    (27, "ผู้ไม่ได้ปฏิบัติงานเชิงเศรษฐกิจ"),
]


def find_label(sheet, row):
    for col in range(1, 4):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and value.strip():
            return col, value
    return None, None


def parse_wide(sheet, geos, table, year, url):
    title = re.sub(r"\s+", " ", str(sheet.cell(1, 1).value)).strip()
    rows = []
    pending = None
    pending_col = None
    for row in range(1, sheet.max_row + 1):
        col, raw = find_label(sheet, row)
        if raw is None:
            continue
        stripped = raw.strip()
        if stripped.startswith(("หมายเหตุ", "ตาราง", "TABLE", "ประเภท")):
            pending = None
            continue
        values = [(geo_col, geo, number(sheet.cell(row, geo_col).value)) for geo_col, geo in geos]
        if all(value is None for _, _, value in values):
            pending = raw
            pending_col = col
            continue
        label = raw
        label_col = col
        if pending is not None and col >= pending_col:
            label = pending.rstrip() + " " + raw.strip()
        pending = None
        category = category_text(label)
        if not category:
            continue
        for geo_col, geo, value in values:
            if value is None:
                continue
            rows.append({
                "id": f"TH-SES-{year}-{table}-{row}-{geo_col}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": label_col,
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": url,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            })
    return rows


def first_label(sheet, index):
    for col in range(3):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip():
            return col + 1, value.strip()
    return None, None


def parse_source(sheet, geos, table, year, url):
    title = ""
    for index in range(min(4, sheet.nrows)):
        for col in range(min(4, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง"):
                title = re.sub(r"\s+", " ", value).strip()
                break
        if title:
            break
    notes = {}
    start = None
    for index in range(sheet.nrows):
        _, raw = first_label(sheet, index)
        if not raw:
            continue
        mark = re.match(r"^(\d+/)\s*(.*)$", raw)
        if mark:
            notes[mark.group(1)] = re.sub(r"\s+", " ", mark.group(2)).strip()
        if start is None and raw.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
            start = index
    rows = []
    if start is None:
        return rows
    section = None
    index = start
    while index < sheet.nrows:
        indent, raw = first_label(sheet, index)
        if raw is None:
            index += 1
            continue
        if raw.startswith(("ที่มา", "หมายเหตุ")) or re.match(r"^\d+/", raw):
            break
        if raw.startswith(("ตาราง", "TABLE", "ประเภท")):
            index += 1
            continue
        value_index = index
        values = [(geo_col, geo, number(sheet.cell_value(index, geo_col))) for geo_col, geo in geos]
        if all(value is None for _, _, value in values):
            nxt = index + 1
            while nxt < sheet.nrows and first_label(sheet, nxt)[1] is None:
                nxt += 1
            if nxt >= sheet.nrows:
                break
            follow_indent, follow = first_label(sheet, nxt)
            if follow.startswith(("ที่มา", "หมายเหตุ")) or re.match(r"^\d+/", follow):
                break
            if follow.startswith(("ตาราง", "TABLE", "ประเภท")):
                index += 1
                continue
            raw = raw + follow
            value_index = nxt
            indent = follow_indent
            values = [(geo_col, geo, number(sheet.cell_value(nxt, geo_col))) for geo_col, geo in geos]
            index = nxt
        category = category_text(raw)
        if category.startswith(("ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "ยอดรวมของสินค้าและบริการ")):
            section = None
        elif category.startswith(("ซื้อ", "ได้รับเป็นส่วนหนึ่งของค่าแรง", "ได้รับเป็นส่วนหนึ่งของค่าจ้าง", "ครัวเรือนผลิตเอง", "สินค้าและบริการต่าง ๆ ที่ได้รับโดย")):
            section = category
        elif section:
            category = section + ", " + category
        found = re.search(r"\d+/", category)
        note = notes.get(found.group(0)) if found else None
        for geo_col, geo, value in values:
            if value is None:
                continue
            item = {
                "id": f"TH-SES-{year}-{table}-{value_index + 1}-{geo_col + 1}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": indent,
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": url,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            }
            if note:
                item["note"] = note
            rows.append(item)
        index += 1
    return rows


def parse_changwat(sheet, columns, table, year, url):
    title = ""
    notes = {}
    for index in range(min(4, sheet.nrows)):
        for col in range(min(4, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง"):
                title = re.sub(r"\s+", " ", value).strip()
                break
        if title:
            break
    for index in range(sheet.nrows):
        raw = sheet.cell_value(index, 0)
        if not isinstance(raw, str):
            continue
        mark = re.match(r"^(\d+/)\s*(.*)$", raw.strip())
        if mark:
            notes[mark.group(1)] = re.sub(r"\s+", " ", mark.group(2)).strip()
    rows = []
    for index in range(sheet.nrows):
        raw = sheet.cell_value(index, 0)
        if not isinstance(raw, str):
            continue
        geo = raw.strip()
        if not geo or geo.startswith(("ตาราง", "TABLE", "จังหวัด", "ที่มา")) or re.match(r"^\d+/", geo):
            continue
        for col, category in columns:
            value = number(sheet.cell_value(index, col))
            if value is None:
                continue
            item = {
                "id": f"TH-SES-{year}-{table}-{index + 1}-{col + 1}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": len(raw) - len(raw.lstrip(" ")),
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": url,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            }
            found = re.search(r"\d+/", category)
            if found and found.group(0) in notes:
                item["note"] = notes[found.group(0)]
            rows.append(item)
    return rows


def parse_week(sheet, geos, table, year, url):
    title = ""
    for index in range(min(3, sheet.nrows)):
        value = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if value.startswith("ตาราง"):
            title = re.sub(r"\s+", " ", value).strip()
            break
    rows = []
    pending = None
    pending_indent = None
    for index in range(sheet.nrows):
        raw = sheet.cell_value(index, 0)
        if not isinstance(raw, str) or not raw.strip():
            continue
        stripped = raw.strip()
        if stripped.startswith(("ตาราง", "TABLE", "ประเภท", "อัตราร้อยละ", "ขนาดของครัวเรือน")) or stripped in {"อาหารและเครื่องดื่ม", "ทั่วราช", "อาณาจักร"}:
            pending = None
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        values = [(geo_col, geo, number(sheet.cell_value(index, geo_col))) for geo_col, geo in geos]
        if all(value is None for _, _, value in values):
            pending = stripped
            pending_indent = indent
            continue
        label = stripped
        if pending is not None and indent > pending_indent:
            label = pending[:-1] + stripped if pending.endswith("-") else pending + " " + stripped
        pending = None
        category = category_text(label)
        if not category:
            continue
        for geo_col, geo, value in values:
            if value is None:
                continue
            rows.append({
                "id": f"TH-SES-{year}-{table}-{index + 1}-{geo_col + 1}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": indent,
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": url,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            })
    return rows


def occupation_geos(sheet, prefix):
    total_row = None
    for index in range(4, sheet.nrows):
        for col in range(3):
            if str(sheet.cell_value(index, col)).strip().startswith("ค่าใช้จ่ายทั้งสิ้น"):
                total_row = index
                break
        if total_row is not None:
            break
    geos = []
    for col in range(sheet.ncols):
        if not isinstance(sheet.cell_value(total_row, col), float):
            continue
        parts = []
        for index in range(4, total_row):
            value = " ".join(str(sheet.cell_value(index, col)).split())
            if value and not value[:1].isascii() and not value.startswith("ประเภท"):
                parts.append(value)
        name = parts[0]
        for part in parts[1:]:
            if name.endswith("-"):
                name = name[:-1] + part
            elif name.endswith(("ที่ไม่ใช่", "บริการ")):
                name += part
            else:
                name += " " + part
        geos.append((col, prefix + ", " + " ".join(name.split())))
    return geos


class SheetView:
    def __init__(self, sheet):
        self.sheet = sheet
        self.nrows = sheet.max_row
        self.ncols = sheet.max_column

    def cell_value(self, row, col):
        value = self.sheet.cell(row + 1, col + 1).value
        return "" if value is None else value


def parse_xls(sheet, geos, table, year, url):
    title = ""
    for index in range(min(4, sheet.nrows)):
        for col in range(min(4, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง"):
                title = re.sub(r"\s+", " ", value).strip()
                break
        if title:
            break
    rows = []
    pending = None
    pending_col = None
    for row in range(sheet.nrows):
        col = None
        raw = None
        for candidate in range(3):
            value = sheet.cell_value(row, candidate)
            if isinstance(value, str) and value.strip():
                col = candidate + 1
                raw = value
                break
        if raw is None:
            continue
        stripped = raw.strip()
        if stripped.startswith(("หมายเหตุ", "ตาราง", "TABLE", "ประเภท")):
            pending = None
            continue
        values = [(geo_col, geo, number(sheet.cell_value(row, geo_col))) for geo_col, geo in geos]
        texts = [sheet.cell_value(row, geo_col) for geo_col, _ in geos]
        if all(value is None for _, _, value in values):
            if texts and all(isinstance(text, str) and text != "" and not text.strip() for text in texts):
                pending = None
                continue
            pending = raw
            pending_col = col
            continue
        label = raw
        if pending is not None and col >= pending_col:
            label = pending.rstrip() + " " + raw.strip()
        pending = None
        category = category_text(label)
        if not category:
            continue
        for geo_col, geo, value in values:
            if value is None:
                continue
            rows.append({
                "id": f"TH-SES-{year}-{table}-{row + 1}-{geo_col + 1}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": col,
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": url,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            })
    return rows


def parse_nonfood(sheet, geos, table, year, url):
    title = ""
    for index in range(min(4, sheet.nrows)):
        for col in range(min(4, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง"):
                title = re.sub(r"\s+", " ", value).strip()
                break
        if title:
            break
    rows = []
    parts = []
    for row in range(sheet.nrows):
        raw = sheet.cell_value(row, 0)
        if not isinstance(raw, str) or not raw.strip():
            continue
        stripped = raw.strip()
        if stripped.startswith(("หมายเหตุ", "ตาราง", "TABLE", "ประเภท")):
            parts = []
            continue
        values = [(geo_col, geo, number(sheet.cell_value(row, geo_col))) for geo_col, geo in geos]
        texts = [sheet.cell_value(row, geo_col) for geo_col, _ in geos]
        if all(value is None for _, _, value in values):
            if any(isinstance(text, str) and text.strip() == "-" for text in texts):
                parts = []
            else:
                parts.append(stripped)
            continue
        parts.append(stripped)
        label = parts[0]
        for part in parts[1:]:
            label = label[:-1] + part if label.endswith("-") else label + " " + part
        parts = []
        category = category_text(label).replace("สินค้าและ บริการ", "สินค้าและบริการ")
        if not category or category.startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")):
            continue
        for geo_col, geo, value in values:
            if value is None:
                continue
            rows.append({
                "id": f"TH-SES-{year}-{table}-{row + 1}-{geo_col + 1}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": 1,
                "statistic": title,
                "value": value,
                "unit": "บาท",
                "source": "nso-ses",
                "source_url": url,
                "page": PAGE,
                "authority": "สำนักงานสถิติแห่งชาติ",
                "text_language": "th",
            })
    return rows


def main():
    folder = ROOT / "_probe" / "th" / "ye"
    book = openpyxl.load_workbook(folder / "Table 1_WK_67.xlsx", data_only=True)
    rows = parse(book.active, T1, "C1", "2567")
    book.close()
    book = openpyxl.load_workbook(folder / "Table 2_WK_67.xlsx", data_only=True)
    rows.extend(parse(book.active, T2, "C2", "2567"))
    book.close()
    book = openpyxl.load_workbook(folder / "Table 3_WK_67.xlsx", data_only=True)
    rows.extend(parse_t3(book.active, "2567"))
    book.close()
    folder66 = ROOT / "_probe" / "th" / "y66"
    book = openpyxl.load_workbook(next(folder66.rglob("Table 6_WK_66.xlsx")), data_only=True)
    rows.extend(parse_wide(book.active, T6, "C6", "2566", URL66))
    book.close()
    book = openpyxl.load_workbook(next(folder66.rglob("Table 7_WK_66.xlsx")), data_only=True)
    rows.extend(parse_wide(book.active, T7, "C7", "2566", URL66))
    book.close()
    book = openpyxl.load_workbook(ROOT / "_probe" / "th" / "y54n" / "table6.xlsx", data_only=True)
    rows.extend(parse_wide(book.active, T54, "N6", "2554", URL54))
    book.close()
    with zipfile.ZipFile(ROOT / "_probe" / "th" / "t8_20230503183342_37701.zip") as archive:
        raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 7_N.xls")][0])
    sheet = xlrd.open_workbook(file_contents=raw).sheet_by_index(0)
    rows.extend(parse_xls(sheet, T54B, "N7", "2554", URL54))
    older = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob("T3.1WK.xls"))).sheet_by_index(0)
    parsed = parse_xls(older, T44, "R31", "2544", URL44)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    older45 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob("T3.1WK-45*.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(older45, T44, "R31", "2545", URL45)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 138)
    provinces = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob("T7WK-45*.xls") if path.is_file())).sheet_by_index(0)
    rows.extend(parse_changwat(provinces, C45, "R7", "2545", URL45))
    occupation45 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob("T3.2WK-45*.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation45, T45B, "R32", "2545", URL45)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 126)
    for filename, geos, code, cutoff in (
        ("T3.3WK-45*.xls", T45C, "R33", 127),
        ("T3.4WK-45*.xls", T45D, "R34", 126),
        ("T3.5WK-45*.xls", T45E, "R35", 127),
    ):
        sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob(filename) if path.is_file())).sheet_by_index(0)
        parsed = parse_xls(sheet, geos, code, "2545", URL45)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < cutoff)
    for filename, geos, code, cutoff in (
        ("T5.1WK-45*.xls", T51, "R51", 123),
        ("T5.2WK-45*.xls", T52, "R52", 120),
        ("T5.3WK-45*.xls", T53, "R53", 118),
        ("T5.4WK-45*.xls", T54D, "R54", 123),
    ):
        sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob(filename) if path.is_file())).sheet_by_index(0)
        parsed = parse_xls(sheet, geos, code, "2545", URL45)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < cutoff)
    for filename, geos, code in (
        ("T3.1WK-45*.xls", T44, "R31B"),
        ("T3.2WK-45*.xls", T45B, "R32B"),
        ("T3.3WK-45*.xls", T45C, "R33B"),
        ("T3.4WK-45*.xls", T45D, "R34B"),
        ("T3.5WK-45*.xls", T45E, "R35B"),
        ("T5.1WK-45*.xls", T51, "R51B"),
        ("T5.2WK-45*.xls", T52, "R52B"),
        ("T5.3WK-45*.xls", T53, "R53B"),
        ("T5.4WK-45*.xls", T54D, "R54B"),
    ):
        sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob(filename) if path.is_file())).sheet_by_index(0)
        rows.extend(parse_source(sheet, geos, code, "2545", URL45))
    nonfood45 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob("T1 Wk- 45*.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(nonfood45, T44, "R1", "2545", URL45)
    for row in parsed:
        row["category"] = row["category"].replace("สินค้าและ บริการ", "สินค้าและบริการ")
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    week = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rj").rglob("T2 WK-45*.xls") if path.is_file())).sheet_by_index(0)
    rows.extend(parse_week(week, T44, "R2", "2545", URL45))
    older47 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob("T3.1WK_47*.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(older47, T47, "R31", "2547", URL47)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 108)
    occupation47 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob("T3.2WK_47*.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation47, T45B, "R32", "2547", URL47)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 111)
    decile47 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob("T5WK_47*.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(decile47, T47C, "R51", "2547", URL47)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 104)
    provinces47 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob("T7WK_47*.xls") if path.is_file())).sheet_by_index(0)
    rows.extend(parse_changwat(provinces47, C47, "R7", "2547", URL47))
    nonfood47 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob("T1 WK_47*.xls") if path.is_file())).sheet_by_index(0)
    rows.extend(parse_nonfood(nonfood47, T47, "R1", "2547", URL47))
    week47 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob("T2 WK_47*.xls") if path.is_file())).sheet_by_index(0)
    rows.extend(parse_week(week47, T47, "R2", "2547", URL47))
    for filename, geos, code in (
        ("T3.1WK_47*.xls", T47, "R31B"),
        ("T3.2WK_47*.xls", T45B, "R32B"),
        ("T5WK_47*.xls", T47C, "R51B"),
    ):
        sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rD").rglob(filename) if path.is_file())).sheet_by_index(0)
        rows.extend(parse_source(sheet, geos, code, "2547", URL47))
    regional49 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rJ").rglob("ตาราง 6.xls") if path.is_file() and path.name == "ตาราง 6.xls")).sheet_by_index(0)
    parsed = parse_xls(regional49, T49, "R6", "2549", URL49)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation49 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "rJ").rglob("ตาราง 7.xls") if path.is_file() and path.name == "ตาราง 7.xls")).sheet_by_index(0)
    parsed = parse_xls(occupation49, T49B, "R7", "2549", URL49)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional50 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "Mm").rglob("ตาราง 6_50.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional50, T49, "R6", "2550", URL50)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation50 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "Mm").rglob("ตาราง 7_50.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation50, T49B, "R7", "2550", URL50)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional52 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "Mp").rglob("ตาราง 6_WK.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional52, T52R, "R6", "2552", URL52)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation52 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "Mp").rglob("ตาราง 7_WK.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation52, T52B, "R7", "2552", URL52)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, code, url in (
        ("กทม. และ 3 จังหวัด", "GB", URL52_GB),
        ("กลาง", "C", URL52_C),
        ("เหนือ", "N", URL52_N),
        ("ตะวันออกเฉียงเหนือ", "NE", URL52_NE),
        ("ใต้", "S", URL52_S),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "Mp").rglob(f"ตาราง 6_{code}.xls") if path.is_file())).sheet_by_index(0)
        geos = [
            (4, area_name + ", รวม"),
            (7, area_name + ", ในเขตเทศบาล"),
            (9, area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2552", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "Mp").rglob(f"ตาราง 7_{code}.xls") if path.is_file())).sheet_by_index(0)
        jobs = [(column, area_name + ", " + geo) for column, (_, geo) in zip((4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 26), T52B)]
        parsed = parse_xls(job_sheet, jobs, "R7" + code, "2552", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional54 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "t8wk").rglob("ตาราง 6_WK.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional54, T54W, "R6", "2554", URL54K)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation54 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "t8wk").rglob("ตาราง 7_WK.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation54, T54J, "R7", "2554", URL54K)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, code, url in (
        ("กลาง", "t8c", "C", URL54C),
        ("ใต้", "t8s", "S", URL54S),
        ("กทม. และ 3 จังหวัด", "t8gb", "GB", URL54GB),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(f"ตาราง 6_{code}.xls") if path.is_file())).sheet_by_index(0)
        geos = [
            (4, area_name + ", รวม"),
            (7, area_name + ", ในเขตเทศบาล"),
            (9, area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2554", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(f"ตาราง 7_{code}.xls") if path.is_file())).sheet_by_index(0)
        if code == "GB":
            chosen = [T49B[index] for index in (0, 1, 2, 4, 5, 6, 7, 8, 9, 10)]
            columns = (4, 7, 9, 11, 13, 15, 17, 19, 21, 24)
        else:
            chosen = T54J
            columns = [column for column, _ in T54J]
        jobs = [(column, area_name + ", " + geo) for column, (_, geo) in zip(columns, chosen)]
        parsed = parse_xls(job_sheet, jobs, "R7" + code, "2554", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional56 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "uf1").rglob("Table 6.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional56, T54W, "R6", "2556", URL56)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation56 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "uf1").rglob("Table 7.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation56, T52B, "R7", "2556", URL56)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url in (
        ("กทม. และ 3 จังหวัด", "uf2", "table6.xls", "GB", URL56GB),
        ("เหนือ", "uf3", "Table 6.xls", "N", URL56N),
        ("ตะวันออกเฉียงเหนือ", "uf4", "table6.xls", "NE", URL56NE),
        ("ใต้", "uf5", "Table 6_S.xls", "S", URL56S),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        geos = [
            (4, area_name + ", รวม"),
            (7, area_name + ", ในเขตเทศบาล"),
            (9, area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2556", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
        job_name = "Table 7_S.xls" if code == "S" else ("table7.xls" if code in {"GB", "NE"} else "Table 7.xls")
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(job_name) if path.is_file())).sheet_by_index(0)
        jobs = [(column, area_name + ", " + geo) for column, (_, geo) in zip((4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 26), T52B)]
        parsed = parse_xls(job_sheet, jobs, "R7" + code, "2556", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional58 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "ug1").rglob("Table 6_WK58.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional58, T54W, "R6", "2558", URL58)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation58 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "ug1").rglob("Table 7_WK58.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation58, T58J, "R7", "2558", URL58)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url in (
        ("กทม. และ 3 จังหวัด", "ug2", "Table 6_GB.xls", "GB", URL58GB),
        ("กลาง", "ug3", "Table6.xls", "C", URL58C),
        ("เหนือ", "ug4", "Table 6_N.xls", "N", URL58N),
        ("ตะวันออกเฉียงเหนือ", "ug5", "Table 6.xls", "NE", URL58NE),
        ("ใต้", "ug6", "Table 6_S.xls", "S", URL58S),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        geos = [
            (4, area_name + ", รวม"),
            (7, area_name + ", ในเขตเทศบาล"),
            (9, area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2558", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url in (
        ("กทม. และ 3 จังหวัด", "ug2", "Table 7_GB.xls", "GB", URL58GB),
        ("กลาง", "ug3", "Table7.xls", "C", URL58C),
        ("เหนือ", "ug4", "Table 7_N.xls", "N", URL58N),
        ("ตะวันออกเฉียงเหนือ", "ug5", "Table 7.xls", "NE", URL58NE),
        ("ใต้", "ug6", "Table 7_S.xls", "S", URL58S),
    ):
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        parsed = parse_xls(job_sheet, occupation_geos(job_sheet, area_name), "R7" + code, "2558", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional60 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "k1").rglob("Table 6_WK.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional60, T54W, "R6", "2560", URL60)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation60 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "k1").rglob("Table 7_WK.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation60, T58J, "R7", "2560", URL60)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url, outside_col in (
        ("เหนือ", "k2", "Table 6.xls", "N", URL60N, 9),
        ("ใต้", "k3", "Table 6_S.xls", "S", URL60S, 9),
        ("ตะวันออกเฉียงเหนือ", "k4", "Table 6_NE.xls", "NE", URL60NE, 10),
        ("กลาง", "k5", "Table 6.xls", "C", URL60C, 9),
        ("กทม. และ 3 จังหวัด", "k6", "Table 6.xls", "GB", URL60GB, 9),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        geos = [
            (4, area_name + ", รวม"),
            (7, area_name + ", ในเขตเทศบาล"),
            (outside_col, area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2560", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url in (
        ("เหนือ", "k2", "Table 7.xls", "N", URL60N),
        ("ใต้", "k3", "Table 7_S.xls", "S", URL60S),
        ("ตะวันออกเฉียงเหนือ", "k4", "Table 7_NE.xls", "NE", URL60NE),
        ("กลาง", "k5", "Table 7.xls", "C", URL60C),
        ("กทม. และ 3 จังหวัด", "k6", "Table 7.xls", "GB", URL60GB),
    ):
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        parsed = parse_xls(job_sheet, occupation_geos(job_sheet, area_name), "R7" + code, "2560", url)
        note = ""
        for index in range(job_sheet.nrows):
            value = " ".join(str(job_sheet.cell_value(index, 0) or job_sheet.cell_value(index, 1)).split())
            if value.startswith("1/"):
                note = value[2:].strip()
        for row in parsed:
            if note and "1/" in row["geo"]:
                row["note"] = note
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional62 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "x1").rglob("Table 6_WK62.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional62, T54W, "R6", "2562", URL62)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation62 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "x1").rglob("Table 7_WK62.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation62, T58J, "R7", "2562", URL62)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url, outside_col in (
        ("กทม. และ 3 จังหวัด", "x2", "Table 6_Bkk.xls", "BKK", URL62B, 9),
        ("กลาง", "x3", "Table 6_C.xls", "C", URL62C, 9),
        ("เหนือ", "x4", "Table 6_N.xls", "N", URL62N, 9),
        ("ตะวันออกเฉียงเหนือ", "x5", "Table 6_NE.xls", "NE", URL62NE, 10),
        ("ใต้", "x6", "Table 6_S.xls", "S", URL62S, 9),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        geos = [
            (4, area_name + ", รวม"),
            (7, area_name + ", ในเขตเทศบาล"),
            (outside_col, area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2562", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url in (
        ("กทม. และ 3 จังหวัด", "x2", "Table 7_Bkk.xls", "BKK", URL62B),
        ("กลาง", "x3", "Table 7_C.xls", "C", URL62C),
        ("เหนือ", "x4", "Table 7_N.xls", "N", URL62N),
        ("ตะวันออกเฉียงเหนือ", "x5", "Table 7_NE.xls", "NE", URL62NE),
        ("ใต้", "x6", "Table 7_S.xls", "S", URL62S),
    ):
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        parsed = parse_xls(job_sheet, occupation_geos(job_sheet, area_name), "R7" + code, "2562", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    regional64 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "i7").rglob("Table 6_WK_64.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(regional64, T54W, "R6", "2564", URL64)
    for row in parsed:
        if "1/" in row["geo"]:
            row["note"] = "นนทบุรี ปทุมธานี และสมุทรปราการ"
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation64 = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / "i7").rglob("Table 7_WK_64.xls") if path.is_file())).sheet_by_index(0)
    parsed = parse_xls(occupation64, T58J, "R7", "2564", URL64)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url, columns in (
        ("ใต้", "i1", "Table 6_S_64.xls", "S", URL64S, (4, 7, 9)),
        ("ตะวันออกเฉียงเหนือ", "i2", "Table 6_NE_64.xls", "NE", URL64NE, (5, 8, 11)),
        ("เหนือ", "i3", "Table 6_N_64.xls", "N", URL64N, (4, 7, 9)),
        ("กลาง", "i4", "Table 6_C_64.xls", "C", URL64C, (4, 7, 9)),
    ):
        area_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        geos = [
            (columns[0], area_name + ", รวม"),
            (columns[1], area_name + ", ในเขตเทศบาล"),
            (columns[2], area_name + ", นอกเขตเทศบาล"),
        ]
        parsed = parse_xls(area_sheet, geos, "R6" + code, "2564", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    book = openpyxl.load_workbook(next(path for path in (ROOT / "_probe" / "th" / "i5").rglob("Table 6_GB_64.xlsx") if path.is_file()), data_only=True)
    parsed = parse_xls(SheetView(book.active), [
        (4, "กทม. และ 3 จังหวัด, รวม"),
        (7, "กทม. และ 3 จังหวัด, ในเขตเทศบาล"),
        (9, "กทม. และ 3 จังหวัด, นอกเขตเทศบาล"),
    ], "R6GB", "2564", URL64GB)
    book.close()
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for area_name, folder, filename, code, url in (
        ("ใต้", "i1", "Table 7_S_64.xls", "S", URL64S),
        ("ตะวันออกเฉียงเหนือ", "i2", "Table 7_NE_64.xls", "NE", URL64NE),
        ("เหนือ", "i3", "Table 7_N_64.xls", "N", URL64N),
        ("กลาง", "i4", "Table 7_C_64.xls", "C", URL64C),
    ):
        job_sheet = xlrd.open_workbook(next(path for path in (ROOT / "_probe" / "th" / folder).rglob(filename) if path.is_file())).sheet_by_index(0)
        parsed = parse_xls(job_sheet, occupation_geos(job_sheet, area_name), "R7" + code, "2564", url)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    book = openpyxl.load_workbook(next(path for path in (ROOT / "_probe" / "th" / "i5").rglob("Table 7_GB_64.xlsx") if path.is_file()), data_only=True)
    view = SheetView(book.active)
    parsed = parse_xls(view, occupation_geos(view, "กทม. และ 3 จังหวัด"), "R7GB", "2564", URL64GB)
    note = ""
    for index in range(view.nrows):
        value = " ".join(str(view.cell_value(index, 0) or view.cell_value(index, 1)).split())
        if value.startswith("1/"):
            note = value[2:].strip()
    for row in parsed:
        if note and "1/" in row["geo"]:
            row["note"] = note
    book.close()
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    occupation = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob("T3.2WK.xls"))).sheet_by_index(0)
    parsed = parse_xls(occupation, T44B, "R32", "2544", URL44)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 121)
    deciles = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob("T5.1WK.xls"))).sheet_by_index(0)
    parsed = parse_xls(deciles, T44C, "R51", "2544", URL44)
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < 109)
    for filename, geos, code, cutoff in (
        ("T5.2GB.xls", T44D, "R52", 114),
        ("T5.3.xls", T44E, "R53", 112),
        ("T5.4xls.xls", T44F, "R54", 113),
    ):
        sheet = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob(filename))).sheet_by_index(0)
        parsed = parse_xls(sheet, geos, code, "2544", URL44)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < cutoff)
    for filename, geos, code, cutoff in (
        ("T3.3GB.xls", T33, "R33", 120),
        ("T3.4WK.xls", T34, "R34", 121),
        ("T3.5WK.xls", T35, "R35", 120),
    ):
        sheet = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob(filename))).sheet_by_index(0)
        parsed = parse_xls(sheet, geos, code, "2544", URL44)
        rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")) and int(row["id"].split("-")[-2]) < cutoff)
    nonfood_sheet = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob("T1WK.xls"))).sheet_by_index(0)
    parsed = parse_xls(nonfood_sheet, T44N, "R1", "2544", URL44)
    for row in parsed:
        row["category"] = row["category"].replace("สินค้าและ บริการ", "สินค้าและบริการ")
    rows.extend(row for row in parsed if not row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "จำนวน")))
    for filename, geos, code in (
        ("T3.2WK.xls", T44B, "R32B"),
        ("T3.3GB.xls", T33, "R33B"),
        ("T3.4WK.xls", T34, "R34B"),
        ("T3.5WK.xls", T35, "R35B"),
    ):
        sheet = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob(filename))).sheet_by_index(0)
        rows.extend(parse_source(sheet, geos, code, "2544", URL44))
    for filename, geos, code in (
        ("T5.1WK.xls", T44C, "R51B"),
        ("T5.2GB.xls", T44D, "R52B"),
        ("T5.3.xls", T44E, "R53B"),
        ("T5.4xls.xls", T44F, "R54B"),
    ):
        sheet = xlrd.open_workbook(next((ROOT / "_probe" / "th" / "r7").rglob(filename))).sheet_by_index(0)
        rows.extend(parse_source(sheet, geos, code, "2544", URL44))
    food = next(row for row in rows if row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม"))
    total = next(row for row in rows if row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    size = next(row for row in rows if row["geo"] == "1 - 2" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
    bkk = next(row for row in rows if row["id"].startswith("TH-SES-2567-C3-") and row["geo"] == "กรุงเทพมหานคร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    old = next(row for row in rows if row["year"] == "2566" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม"))
    north = next(row for row in rows if row["year"] == "2554" and row["geo"] == "เหนือ" and row["category"].startswith("อาหาร และเครื่องดื่ม"))
    north_total = next(row for row in rows if row["year"] == "2554" and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    north_town = next(row for row in rows if row["year"] == "2554" and row["geo"] == "เหนือ ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled = next(row for row in rows if row["id"].startswith("TH-SES-2554-N7-") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น") and row["geo"].endswith("นักวิชาการและนักบริหาร"))
    skilled_food = next(row for row in rows if row["id"].startswith("TH-SES-2554-N7-") and row["category"].startswith("อาหาร และเครื่องดื่ม") and row["geo"].endswith("นักวิชาการและนักบริหาร"))
    farm_food = next(row for row in rows if row["id"].startswith("TH-SES-2554-N7-") and row["category"].startswith("อาหาร และเครื่องดื่ม") and row["geo"].endswith("เจ้าของที่ดิน"))
    year44 = next(row for row in rows if row["year"] == "2544" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    food44 = next(row for row in rows if row["year"] == "2544" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหารและเครื่องดื่ม"))
    bangkok44 = next(row for row in rows if row["year"] == "2544" and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    north44 = next(row for row in rows if row["year"] == "2544" and row["geo"] == "เหนือ" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    year45 = next(row for row in rows if row["year"] == "2545" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    food45 = next(row for row in rows if row["year"] == "2545" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหารและเครื่องดื่ม"))
    bangkok45 = next(row for row in rows if row["year"] == "2545" and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    north45 = next(row for row in rows if row["year"] == "2545" and row["geo"] == "เหนือ" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    own_land = next(row for row in rows if row["id"].startswith("TH-SES-2544-R32-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("เจ้าของที่ดิน"))
    skilled44 = next(row for row in rows if row["id"].startswith("TH-SES-2544-R32-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("นักบริหาร"))
    own_food = next(row for row in rows if row["id"].startswith("TH-SES-2544-R32-") and row["category"].startswith("อาหารและเครื่องดื่ม") and row["geo"].endswith("เจ้าของที่ดิน"))
    low_band = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"] == "ต่ำกว่า 878")
    high_band = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"] == "5622 ขึ้นไป")
    low_food = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51-") and row["category"].startswith("อาหารและเครื่องดื่ม") and row["geo"] == "ต่ำกว่า 878")
    all_band = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"] == "ครัวเรือนทั้งหมด")
    bangkok_low = next(row for row in rows if row["id"].startswith("TH-SES-2544-R52-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("ต่ำกว่า 2423"))
    municipal_high = next(row for row in rows if row["id"].startswith("TH-SES-2544-R53-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("6465 ขึ้นไป"))
    rural_low = next(row for row in rows if row["id"].startswith("TH-SES-2544-R54-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("ต่ำกว่า 789"))
    bkk_skilled = next(row for row in rows if row["id"].startswith("TH-SES-2544-R33-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("นักบริหาร"))
    town_own = next(row for row in rows if row["id"].startswith("TH-SES-2544-R34-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("เจ้าของที่ดิน"))
    rural_food = next(row for row in rows if row["id"].startswith("TH-SES-2544-R35-") and row["category"].startswith("อาหารและเครื่องดื่ม") and row["geo"].endswith("เจ้าของที่ดิน"))
    nonfood = next(row for row in rows if row["id"].startswith("TH-SES-2544-R1-") and row["category"].startswith("รวมค่าใช้จ่ายเกี่ยวกับสินค้าและบริการ") and row["geo"] == "ทั่วราชอาณาจักร")
    clothing = next(row for row in rows if row["id"].startswith("TH-SES-2544-R1-") and row["category"].startswith("ค่าเครื่องนุ่งห่ม") and row["geo"] == "ทั่วราชอาณาจักร")
    bangkok_nonfood = next(row for row in rows if row["id"].startswith("TH-SES-2544-R1-") and row["category"].startswith("รวมค่าใช้จ่ายเกี่ยวกับสินค้าและบริการ") and row["geo"] == "กทม. และ 3 จังหวัด")
    print("total", total["value"], "food", food["value"], "size12", size["value"], "bkk", bkk["value"], "y66", old["value"], "north", north["value"], "north_total", north_total["value"], "north_town", north_town["value"], flush=True)
    if (total["value"], food["value"]) != (22282.28, 7570.44):
        raise SystemExit((total["id"], total["value"], food["id"], food["value"]))
    if (north["value"], north_total["value"], north_town["value"]) != (4901, 13668, 17299):
        raise SystemExit("2554 north expenditure did not match the workbook")
    if (skilled["value"], skilled_food["value"], farm_food["value"]) != (28304, 6750, 4789):
        raise SystemExit("2554 occupation expenditure did not match the workbook")
    if (year44["value"], food44["value"], bangkok44["value"], north44["value"]) != (10024.73, 3260.79, 18850.29, 7395.05):
        raise SystemExit((year44["value"], food44["value"], bangkok44["value"], north44["value"]))
    if (year45["value"], food45["value"], bangkok45["value"], north45["value"]) != (10889, 3654.34, 21087.11, 7746.61):
        raise SystemExit((year45["value"], food45["value"], bangkok45["value"], north45["value"]))
    if not year45["statistic"].startswith("ตาราง 3.1"):
        raise SystemExit(year45["statistic"][:60])
    province_total = next(row for row in rows if row["id"].startswith("TH-SES-2545-R7-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ค่าใช้จ่ายทั้งหมดต่อเดือน")
    province_food = next(row for row in rows if row["id"].startswith("TH-SES-2545-R7-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "อาหาร,เครื่องดื่มและยาสูบ")
    nonthaburi = next(row for row in rows if row["id"].startswith("TH-SES-2545-R7-") and row["geo"] == "นนทบุรี" and row["category"] == "ค่าใช้จ่ายทั้งหมดต่อเดือน")
    phuket = next(row for row in rows if row["id"].startswith("TH-SES-2545-R7-") and row["geo"] == "ภูเก็ต" and row["category"] == "ค่าใช้จ่ายทั้งหมดต่อเดือน")
    if (province_total["value"], province_food["value"], nonthaburi["value"], phuket["value"]) != (10889, 3901, 22701.82, 18688.96):
        raise SystemExit((province_total["value"], province_food["value"], nonthaburi["value"], phuket["value"]))
    housing = next(row for row in rows if row["id"].startswith("TH-SES-2545-R7-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ที่อยู่อาศัย"))
    if housing.get("note") != "รวมค่าประเมินค่าเช่าบ้านที่ครัวเรือนเป็นเจ้าของ":
        raise SystemExit(housing.get("note"))
    if any(row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน")) for row in rows if row["id"].startswith("TH-SES-2545-R7-")):
        raise SystemExit("province table kept a household share")
    skilled45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R32-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("นักบริหาร"))
    farm45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R32-") and row["category"].startswith("อาหารและเครื่องดื่ม") and row["geo"].endswith("เจ้าของที่ดิน"))
    if (skilled45["value"], farm45["value"]) != (24901.52, 2945.15):
        raise SystemExit((skilled45["value"], farm45["value"], skilled45["geo"], farm45["geo"]))
    bkk_skilled45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R33-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("นักบริหาร"))
    town_farm45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R34-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("เจ้าของที่ดิน"))
    rural_food45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R35-") and row["category"].startswith("อาหารและเครื่องดื่ม") and row["geo"].endswith("เจ้าของที่ดิน"))
    if (bkk_skilled45["value"], town_farm45["value"], rural_food45["value"]) != (38173.52, 8467.68, 2922.21):
        raise SystemExit((bkk_skilled45["value"], town_farm45["value"], rural_food45["value"]))
    low45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R51-") and row["geo"] == "ต่ำกว่า 974" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    high_food45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R51-") and row["geo"] == "6068 ขึ้นไป" and row["category"].startswith("อาหารและเครื่องดื่ม"))
    bkk_decile45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R52-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    rural_low45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R54-") and row["geo"].endswith("ต่ำกว่า 889") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    if (low45["value"], high_food45["value"], bkk_decile45["value"], rural_low45["value"]) != (3983, 5885, 21087.13, 3738.92):
        raise SystemExit((low45["value"], high_food45["value"], bkk_decile45["value"], rural_low45["value"]))
    if not low45["statistic"].startswith("ตาราง 5.1") or not bkk_decile45["statistic"].startswith("ตาราง 5.2"):
        raise SystemExit((low45["statistic"][:40], bkk_decile45["statistic"][:40]))
    bought45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    wage45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ได้รับเป็นส่วนหนึ่งของค่าจ้าง") and "อาหาร" in row["category"])
    home45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ครัวเรือนผลิตเอง, อาหารและเครื่องดื่ม 1/")
    rent45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ครัวเรือนผลิตเอง, ค่าประเมินค่าเช่าบ้านที่ครัวเรือนเป็นเจ้าของ")
    rounded_bought = next(row for row in rows if row["id"].startswith("TH-SES-2545-R51B-") and row["geo"] == "ครัวเรือนทั้งหมด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    bangkok_bought45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R52B-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    if (bought45["value"], wage45["value"], home45["value"], rent45["value"], rounded_bought["value"], bangkok_bought45["value"]) != (3073.05, 52.13, 392.78, 1226.47, 3073, 5333.62):
        raise SystemExit((bought45["category"], bought45["value"], wage45["category"], wage45["value"], home45["value"], rent45["value"], rounded_bought["value"], bangkok_bought45["value"]))
    if "ซื้อ" in wage45["category"] or home45.get("note") != "รวมพืชผลที่ได้รับเป็นค่าเช่า":
        raise SystemExit((wage45["category"], home45.get("note")))
    goods45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R1-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("รวมค่าใช้จ่ายเกี่ยวกับสินค้าและบริการ"))
    clothing45 = next(row for row in rows if row["id"].startswith("TH-SES-2545-R1-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าเครื่องนุ่งห่ม"))
    bangkok_goods = next(row for row in rows if row["id"].startswith("TH-SES-2545-R1-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"].startswith("รวมค่าใช้จ่ายเกี่ยวกับสินค้าและบริการ"))
    if (goods45["value"], clothing45["value"], bangkok_goods["value"]) != (6988.12, 354.21, 14894.06):
        raise SystemExit((goods45["category"], goods45["value"], clothing45["value"], bangkok_goods["value"]))
    if "ไม่รวมอาหาร" not in goods45["statistic"]:
        raise SystemExit(goods45["statistic"][:80])
    week_home = next(row for row in rows if row["id"].startswith("TH-SES-2545-R2-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหารปรุงที่บ้าน"))
    week_flour = next(row for row in rows if row["id"].startswith("TH-SES-2545-R2-") and row["geo"] == "ทั่วราชอาณาจักร" and "แป้งมันสำปะหลัง" in row["category"])
    week_pork = next(row for row in rows if row["id"].startswith("TH-SES-2545-R2-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].endswith("ส่วนอื่น ๆ ของหมู"))
    if (week_home["value"], week_flour["value"], week_pork["value"]) != (547.64, 0.44, 7.5):
        raise SystemExit((week_home["value"], week_flour["category"], week_flour["value"], week_pork["category"], week_pork["value"]))
    if "7 วัน" not in week_home["statistic"]:
        raise SystemExit(week_home["statistic"][:80])
    year47 = next(row for row in rows if row["year"] == "2547" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    food47 = next(row for row in rows if row["year"] == "2547" and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหารและเครื่องดื่ม"))
    bangkok47 = next(row for row in rows if row["year"] == "2547" and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    north47 = next(row for row in rows if row["year"] == "2547" and row["geo"] == "เหนือ" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    if (year47["value"], food47["value"], bangkok47["value"], north47["value"]) != (12296.73, 3769.09, 21715.55, 9360.68):
        raise SystemExit((year47["value"], food47["value"], bangkok47["value"], north47["value"]))
    if not year47["statistic"].startswith("ตาราง 3.1"):
        raise SystemExit(year47["statistic"][:60])
    skilled47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R32-") and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด") and row["geo"].endswith("นักบริหาร"))
    farm47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R32-") and row["category"].startswith("อาหารและเครื่องดื่ม") and row["geo"].endswith("เจ้าของที่ดิน"))
    if (skilled47["value"], farm47["value"]) != (26783.01, 2963.01):
        raise SystemExit((skilled47["value"], farm47["value"], skilled47["geo"]))
    if not skilled47["statistic"].startswith("ตาราง 3.2"):
        raise SystemExit(skilled47["statistic"][:60])
    low47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R51-") and row["geo"] == "ต่ำกว่า 1097" and row["category"].startswith("รวมค่าใช้จ่ายทั้งหมด"))
    high_food47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R51-") and row["geo"] == "6912 ขึ้นไป" and row["category"].startswith("อาหารและเครื่องดื่ม"))
    if (low47["value"], high_food47["value"]) != (4273, 5903):
        raise SystemExit((low47["value"], high_food47["value"]))
    if not low47["statistic"].startswith("ตาราง 5"):
        raise SystemExit(low47["statistic"][:60])
    nonthaburi47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R7-") and row["geo"] == "นนทบุรี" and row["category"] == "ค่าใช้จ่ายทั้งหมดต่อเดือน")
    bangkok_city47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R7-") and row["geo"] == "กรุงเทพมหานคร" and row["category"] == "ค่าใช้จ่ายทั้งหมดต่อเดือน")
    tobacco47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R7-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "อาหาร,เครื่องดื่มและยาสูบ")
    if (nonthaburi47["value"], bangkok_city47["value"], tobacco47["value"]) != (20357.28, 22981.9, 4082):
        raise SystemExit((nonthaburi47["value"], bangkok_city47["value"], tobacco47["value"]))
    housing47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R7-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ที่อยู่อาศัย"))
    if housing47.get("note") != "รวมค่าประเมินค่าเช่าบ้านที่ครัวเรือนเป็นเจ้าของ":
        raise SystemExit(housing47.get("note"))
    goods47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R1-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("รวมค่าใช้จ่ายเกี่ยวกับสินค้าและบริการทั้งหมด"))
    clothing47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R1-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าเครื่องนุ่งห่มและรองเท้า"))
    goods_bkk47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R1-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"].startswith("รวมค่าใช้จ่ายเกี่ยวกับสินค้าและบริการทั้งหมด"))
    if (goods47["value"], clothing47["value"], goods_bkk47["value"]) != (8214.51, 384.91, 15449.49):
        raise SystemExit((goods47["value"], clothing47["value"], goods_bkk47["value"]))
    if "ไม่รวมอาหาร" not in goods47["statistic"]:
        raise SystemExit(goods47["statistic"][:60])
    fuel47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R1-") and row["geo"] == "ทั่วราชอาณาจักร" and "เครื่องใช้แสงสว่าง" in row["category"])
    if fuel47["value"] != 1.11 or "-" in fuel47["category"]:
        raise SystemExit((fuel47["category"], fuel47["value"]))
    if any("ทำความสะอาดรองเท้า" in row["category"] for row in rows if row["id"].startswith("TH-SES-2547-R1-")):
        raise SystemExit("dash row written")
    home47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R2-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหารปรุงที่บ้าน"))
    spice47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R2-") and row["geo"] == "ทั่วราชอาณาจักร" and "กาแฟ" in row["category"])
    tobacco_week47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R2-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ยาสูบ"))
    if (home47["value"], spice47["value"], tobacco_week47["value"]) != (541.31, 35.3, 25):
        raise SystemExit((home47["value"], spice47["value"], tobacco_week47["value"]))
    if "7 วัน" not in home47["statistic"] or not spice47["category"].startswith("เครื่องปรุงรส"):
        raise SystemExit((home47["statistic"][:40], spice47["category"]))
    bought47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    wage47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ได้รับเป็นส่วนหนึ่งของค่าจ้าง") and "อาหาร" in row["category"])
    grown47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ครัวเรือนผลิตเอง, อาหารและเครื่องดื่ม 1/")
    rent47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R31B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ครัวเรือนผลิตเอง, ค่าประเมินค่าเช่าบ้านที่ครัวเรือนเป็นเจ้าของ")
    if (bought47["value"], wage47["value"], grown47["value"], rent47["value"]) != (3161.99, 57.41, 363.94, 1285.25):
        raise SystemExit((bought47["value"], wage47["value"], grown47["value"], rent47["value"]))
    if "ซื้อ" in wage47["category"] or grown47.get("note") != "รวมพืชผลที่ได้รับเป็นค่าเช่า":
        raise SystemExit((wage47["category"], grown47.get("note")))
    bought_bkk47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R31B-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    bought_farm47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R32B-") and row["geo"] == "ผู้ถือครองทำการเกษตร เป็นเจ้าของที่ดิน" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    bought_decile47 = next(row for row in rows if row["id"].startswith("TH-SES-2547-R51B-") and row["geo"] == "ครัวเรือนทั้งหมด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    if (bought_bkk47["value"], bought_farm47["value"], bought_decile47["value"]) != (5346.64, 2219.9, 3162):
        raise SystemExit((bought_bkk47["value"], bought_farm47["value"], bought_decile47["value"]))
    total49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    north49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    municipal49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (total49["value"], food49["value"], north49["value"], municipal49["value"]) != (14311, 4221, 11185, 20248):
        raise SystemExit((total49["value"], food49["value"], north49["value"], municipal49["value"]))
    if not total49["statistic"].startswith("ตาราง 6"):
        raise SystemExit(total49["statistic"][:40])
    house49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and "เครื่องแต่งบ้าน" in row["category"] and "เครื่องใช้" in row["category"])
    owned49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and "รวมบ้านของตนเอง" in row["category"])
    if (house49["value"], owned49["value"]) != (3106, 1511):
        raise SystemExit((house49["category"], house49["value"], owned49["category"], owned49["value"]))
    bangkok49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if bangkok49["value"] != 24194 or bangkok49.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ":
        raise SystemExit((bangkok49["value"], bangkok49.get("note")))
    social49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("เงินสมทบประกันสังคม"))
    if social49["value"] != 364 or "เบี้ยประกัน" in social49["category"]:
        raise SystemExit((social49["category"], social49["value"]))
    if any("เงินฌาปนกิจศพ" in row["category"] for row in rows if row["id"].startswith("TH-SES-2549-R6-")):
        raise SystemExit("blank insurance row written")
    own49 = "ผู้ถือครองทำการเกษตร ปลูกพืช / เลี้ยงสัตว์ / เพาะเลี้ยง ส่วนใหญ่เป็น เจ้าของที่ดิน"
    skilled49 = "ลูกจ้าง ผู้ปฏิบัติงาน วิชาชีพ นักวิชาการ และนักบริหาร"
    total_job49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R7-") and row["geo"] == "รวมทั้งสิ้น" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_total49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R7-") and row["geo"] == own49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R7-") and row["geo"] == own49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled_total49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R7-") and row["geo"] == skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food49 = next(row for row in rows if row["id"].startswith("TH-SES-2549-R7-") and row["geo"] == skilled49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (total_job49["value"], own_total49["value"], own_food49["value"], skilled_total49["value"], skilled_food49["value"]) != (14311, 10132, 3305, 31267, 6504):
        raise SystemExit((total_job49["value"], own_total49["value"], own_food49["value"], skilled_total49["value"], skilled_food49["value"]))
    if not total_job49["statistic"].startswith("ตาราง 7"):
        raise SystemExit(total_job49["statistic"][:40])
    total50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    north50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    bangkok50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (total50["value"], food50["value"], north50["value"], bangkok50["value"]) != (14500, 4492, 10990, 23996):
        raise SystemExit((total50["value"], food50["value"], north50["value"], bangkok50["value"]))
    if bangkok50.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total50["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total50["statistic"][:30], bangkok50.get("note")))
    own_total50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R7-") and row["geo"] == own49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R7-") and row["geo"] == own49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled_total50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R7-") and row["geo"] == skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food50 = next(row for row in rows if row["id"].startswith("TH-SES-2550-R7-") and row["geo"] == skilled49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (own_total50["value"], own_food50["value"], skilled_total50["value"], skilled_food50["value"]) != (10469, 3722, 30241, 6643):
        raise SystemExit((own_total50["value"], own_food50["value"], skilled_total50["value"], skilled_food50["value"]))
    total52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    north52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    bangkok52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (total52["value"], food52["value"], north52["value"], bangkok52["value"]) != (16205, 5202, 12051, 27988):
        raise SystemExit((total52["value"], food52["value"], north52["value"], bangkok52["value"]))
    if bangkok52.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total52["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total52["statistic"][:30], bangkok52.get("note")))
    own_total52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R7-") and row["geo"] == own49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R7-") and row["geo"] == own49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled_total52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R7-") and row["geo"] == skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R7-") and row["geo"] == skilled49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (own_total52["value"], own_food52["value"], skilled_total52["value"], skilled_food52["value"]) != (11749, 4151, 33748, 8065):
        raise SystemExit((own_total52["value"], own_food52["value"], skilled_total52["value"], skilled_food52["value"]))
    municipal_bkk52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R6GB-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    outside_north52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R6N-") and row["geo"] == "เหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_bkk52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R7GB-") and row["geo"] == "กทม. และ 3 จังหวัด, " + skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_north52 = next(row for row in rows if row["id"].startswith("TH-SES-2552-R7N-") and row["geo"] == "เหนือ, " + own49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (municipal_bkk52["value"], outside_north52["value"], skilled_bkk52["value"], own_north52["value"]) != (29041, 11031, 44787, 9965):
        raise SystemExit((municipal_bkk52["value"], outside_north52["value"], skilled_bkk52["value"], own_north52["value"]))
    if not municipal_bkk52["statistic"].startswith("ตาราง 6") or not skilled_bkk52["statistic"].startswith("ตาราง 7"):
        raise SystemExit("area title")
    total54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    north54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    bangkok54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (total54["value"], food54["value"], north54["value"], bangkok54["value"]) != (17402.6, 5660.2, 13667.5, 27565.6):
        raise SystemExit((total54["value"], food54["value"], north54["value"], bangkok54["value"]))
    if bangkok54.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total54["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total54["statistic"][:30], bangkok54.get("note")))
    own54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7-") and row["geo"] == own49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7-") and row["geo"] == own49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7-") and row["geo"] == skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7-") and row["geo"] == skilled49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (own54["value"], own_food54["value"], skilled54["value"], skilled_food54["value"]) != (14745.1, 5516, 35425.6, 7538.2):
        raise SystemExit((own54["value"], own_food54["value"], skilled54["value"], skilled_food54["value"]))
    central_town54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6C-") and row["geo"] == "กลาง, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south_total54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6S-") and row["geo"] == "ใต้, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    bangkok_town54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R6GB-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central_skilled54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7C-") and row["geo"] == "กลาง, " + skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central_farm54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7C-") and row["geo"] == "กลาง, " + own49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    bangkok_skilled54 = next(row for row in rows if row["id"].startswith("TH-SES-2554-R7GB-") and row["geo"] == "กทม. และ 3 จังหวัด, " + skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (central_town54["value"], south_total54["value"], bangkok_town54["value"], central_skilled54["value"], central_farm54["value"], bangkok_skilled54["value"]) != (18554.8, 19686, 28435, 29739.3, 5506.8, 47892):
        raise SystemExit((central_town54["value"], south_total54["value"], bangkok_town54["value"], central_skilled54["value"], central_farm54["value"], bangkok_skilled54["value"]))
    total56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    bangkok56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    north56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R7-") and row["geo"] == own49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R7-") and row["geo"] == own49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R7-") and row["geo"] == skilled49 and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R7-") and row["geo"] == skilled49 and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (total56["value"], food56["value"], bangkok56["value"], north56["value"], own56["value"], own_food56["value"], skilled56["value"], skilled_food56["value"]) != (19061.36, 6237.86, 32425.11, 14065.93, 15458.12, 5410.51, 38971.84, 9251.71):
        raise SystemExit((total56["value"], food56["value"], bangkok56["value"], north56["value"], own56["value"], own_food56["value"], skilled56["value"], skilled_food56["value"]))
    if bangkok56.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total56["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total56["statistic"][:30], bangkok56.get("note")))
    town56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6GB-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    outside56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6N-") and row["geo"] == "เหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    northeast56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6NE-") and row["geo"] == "ตะวันออกเฉียงเหนือ, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south56 = next(row for row in rows if row["id"].startswith("TH-SES-2556-R6S-") and row["geo"] == "ใต้, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (town56["value"], outside56["value"], northeast56["value"], south56["value"]) != (32640.86, 13494.62, 15092.2, 20372):
        raise SystemExit((town56["value"], outside56["value"], northeast56["value"], south56["value"]))
    total58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    bangkok58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    north58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own58_name = "ผู้ถือครองทำการเกษตร/เพาะเลี้ยง ปลูกพืช/เลี้ยงสัตว์/เพาะเลี้ยง ส่วนใหญ่เป็น เจ้าของที่ดิน"
    skilled58_name = "ลูกจ้าง ผู้จัดการ นักวิชาการ และ ผู้ปฏิบัติงานวิชาชีพ"
    own58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7-") and row["geo"] == own58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7-") and row["geo"] == own58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7-") and row["geo"] == skilled58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7-") and row["geo"] == skilled58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (total58["value"], food58["value"], bangkok58["value"], north58["value"], own58["value"], own_food58["value"], skilled58["value"], skilled_food58["value"]) != (21157.17, 6900.21, 30882.29, 15268.21, 16648.88, 6321.96, 40623.79, 9827.01):
        raise SystemExit((total58["value"], food58["value"], bangkok58["value"], north58["value"], own58["value"], own_food58["value"], skilled58["value"], skilled_food58["value"]))
    if bangkok58.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total58["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total58["statistic"][:30], bangkok58.get("note")))
    town58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6GB-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6C-") and row["geo"] == "กลาง, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    outside58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6N-") and row["geo"] == "เหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    northeast58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6NE-") and row["geo"] == "ตะวันออกเฉียงเหนือ, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R6S-") and row["geo"] == "ใต้, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (town58["value"], central58["value"], outside58["value"], northeast58["value"], south58["value"]) != (31533.23, 21054.68, 14620.48, 17032, 21293):
        raise SystemExit((town58["value"], central58["value"], outside58["value"], northeast58["value"], south58["value"]))
    total60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    bangkok60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    north60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7-") and row["geo"] == own58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7-") and row["geo"] == own58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7-") and row["geo"] == skilled58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7-") and row["geo"] == skilled58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (total60["value"], food60["value"], bangkok60["value"], north60["value"], own60["value"], own_food60["value"], skilled60["value"], skilled_food60["value"]) != (21436.5, 7142, 33126.02, 15329.12, 16670.39, 5896, 42342.93, 11203.87):
        raise SystemExit((total60["value"], food60["value"], bangkok60["value"], north60["value"], own60["value"], own_food60["value"], skilled60["value"], skilled_food60["value"]))
    if bangkok60.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total60["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total60["statistic"][:30], bangkok60.get("note")))
    town60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6N-") and row["geo"] == "เหนือ, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6S-") and row["geo"] == "ใต้, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    outside60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6NE-") and row["geo"] == "ตะวันออกเฉียงเหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6C-") and row["geo"] == "กลาง, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    bangkok_town60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R6GB-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (town60["value"], south60["value"], outside60["value"], central60["value"], bangkok_town60["value"]) != (17270.68, 21381, 15594.48, 21119.75, 33655.16):
        raise SystemExit((town60["value"], south60["value"], outside60["value"], central60["value"], bangkok_town60["value"]))
    if not south60["statistic"].startswith("ตาราง 6"):
        raise SystemExit(south60["statistic"][:40])
    total62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    bangkok62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    north62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7-") and row["geo"] == own58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7-") and row["geo"] == own58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7-") and row["geo"] == skilled58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7-") and row["geo"] == skilled58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (total62["value"], food62["value"], bangkok62["value"], north62["value"], own62["value"], own_food62["value"], skilled62["value"], skilled_food62["value"]) != (20742.12, 6815.57, 30778.1, 15644.02, 16275.87, 6059.57, 39701.77, 9769.82):
        raise SystemExit((total62["value"], food62["value"], bangkok62["value"], north62["value"], own62["value"], own_food62["value"], skilled62["value"], skilled_food62["value"]))
    if bangkok62.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total62["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total62["statistic"][:30], bangkok62.get("note")))
    town62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6BKK-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6C-") and row["geo"] == "กลาง, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    outside62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6N-") and row["geo"] == "เหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    northeast62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6NE-") and row["geo"] == "ตะวันออกเฉียงเหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R6S-") and row["geo"] == "ใต้, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (town62["value"], central62["value"], outside62["value"], northeast62["value"], south62["value"]) != (31357.23, 20644.55, 14404.13, 15412.71, 19600):
        raise SystemExit((town62["value"], central62["value"], outside62["value"], northeast62["value"], south62["value"]))
    total64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    food64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    bangkok64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6-") and row["geo"] == "กทม. และ 3 จังหวัด1/" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    north64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6-") and row["geo"] == "เหนือ" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7-") and row["geo"] == own58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_food64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7-") and row["geo"] == own58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    skilled64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7-") and row["geo"] == skilled58_name and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_food64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7-") and row["geo"] == skilled58_name and row["category"].startswith("อาหาร และเครื่องดื่ม (ไม่มีแอลกอฮอล์)"))
    if (total64["value"], food64["value"], bangkok64["value"], north64["value"], own64["value"], own_food64["value"], skilled64["value"], skilled_food64["value"]) != (21616.35, 7281.25, 31382.26, 16440.82, 17475.74, 6151.01, 40572.56, 10829.65):
        raise SystemExit((total64["value"], food64["value"], bangkok64["value"], north64["value"], own64["value"], own_food64["value"], skilled64["value"], skilled_food64["value"]))
    if bangkok64.get("note") != "นนทบุรี ปทุมธานี และสมุทรปราการ" or not total64["statistic"].startswith("ตาราง 6"):
        raise SystemExit((total64["statistic"][:30], bangkok64.get("note")))
    south64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6S-") and row["geo"] == "ใต้, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    northeast_town64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6NE-") and row["geo"] == "ตะวันออกเฉียงเหนือ, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    outside64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6N-") and row["geo"] == "เหนือ, นอกเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6C-") and row["geo"] == "กลาง, รวม" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    bangkok_town64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R6GB-") and row["geo"] == "กทม. และ 3 จังหวัด, ในเขตเทศบาล" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (south64["value"], northeast_town64["value"], outside64["value"], central64["value"], bangkok_town64["value"]) != (20628, 18838.53, 15468.17, 22331.83, 31541.94):
        raise SystemExit((south64["value"], northeast_town64["value"], outside64["value"], central64["value"], bangkok_town64["value"]))
    skilled_gb58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7GB-") and row["geo"].endswith("ผู้ปฏิบัติงานวิชาชีพ") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_gb58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7GB-") and "ปลูกพืช / เลี้ยงสัตว์ / เพาะเลี้ยง" in row["geo"] and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    fish58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7GB-") and row["geo"].endswith("ประมง,ป่าไม้, ล่าสัตว์, หาของป่า,บริการทางการเกษตร") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_n58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7N-") and "ปลูกพืช/เลี้ยงสัตว์/เพาะเลี้ยง" in row["geo"] and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south_job58 = next(row for row in rows if row["id"].startswith("TH-SES-2558-R7S-") and row["geo"].endswith("รวมทั้งสิ้น") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    fish60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7N-") and row["geo"].endswith("ประมง,ป่าไม้, ล่าสัตว์, หาของป่า, บริการทางการเกษตร") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    central_job60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7C-") and row["geo"].endswith("รวมทั้งสิ้น") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    business60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7C-") and row["geo"].endswith("ที่ไม่ใช่การเกษตร") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_gb60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7GB-") and row["geo"].endswith("ผู้ปฏิบัติงานวิชาชีพ") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    rent60 = next(row for row in rows if row["id"].startswith("TH-SES-2560-R7GB-") and row["geo"].endswith("เช่าที่ดิน/ทำฟรี 1/") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (skilled_gb58["value"], own_gb58["value"], fish58["value"], own_n58["value"], south_job58["value"], fish60["value"], central_job60["value"], business60["value"], skilled_gb60["value"], rent60["value"]) != (49427.38, 30845.85, 16694.4, 14794.84, 21293, 9127.94, 21119.75, 23587.92, 54771, 37535):
        raise SystemExit((skilled_gb58["value"], own_gb58["value"], fish58["value"], own_n58["value"], south_job58["value"], fish60["value"], central_job60["value"], business60["value"], skilled_gb60["value"], rent60["value"]))
    if rent60.get("note") != "รวมประมง ป่าไม้ ล่าสัตว์ หาของป่า และบริการทางการเกษตร" or not skilled_gb58["statistic"].startswith("ตาราง 7"):
        raise SystemExit((skilled_gb58["statistic"][:24], rent60.get("note")))
    skilled_bkk62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7BKK-") and row["geo"].endswith("ผู้ปฏิบัติงานวิชาชีพ") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    own_bkk62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7BKK-") and "ทำการเกษตร / เพาะเลี้ยง" in row["geo"] and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    fish_c62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7C-") and row["geo"].endswith("ประมง, ป่าไม้, ล่าสัตว์, หาของป่า, บริการทางการเกษตร") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    mine_bkk62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7BKK-") and row["geo"].endswith("ก่อสร้างและ เหมืองแร่") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    northeast_job62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7NE-") and row["geo"].endswith("รวมทั้งสิ้น") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_s62 = next(row for row in rows if row["id"].startswith("TH-SES-2562-R7S-") and row["geo"].endswith("ผู้ปฏิบัติงานวิชาชีพ") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    south_job64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7S-") and row["geo"].endswith("รวมทั้งสิ้น") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_ne64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7NE-") and row["geo"].endswith("ผู้ปฏิบัติงานวิชาชีพ") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    fish_n64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7N-") and row["geo"].endswith("ประมง,ป่าไม้, ล่าสัตว์, หาของป่า, บริการทางการเกษตร") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    mine_c64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7C-") and row["geo"].endswith("ผู้ปฏิบัติงาน ในกระบวนการผลิต ก่อสร้างและเหมืองแร่") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    skilled_gb64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7GB-") and row["geo"].endswith("ผู้ปฏิบัติงานวิชาชีพ") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    rent64 = next(row for row in rows if row["id"].startswith("TH-SES-2564-R7GB-") and row["geo"].endswith("เช่าที่ดิน/ทำฟรี1/") and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
    if (skilled_bkk62["value"], own_bkk62["value"], fish_c62["value"], mine_bkk62["value"], northeast_job62["value"], skilled_s62["value"], south_job64["value"], skilled_ne64["value"], fish_n64["value"], mine_c64["value"], skilled_gb64["value"], rent64["value"]) != (48735.74, 18897.21, 11459.04, 23350.45, 16552.64, 33389, 20628, 32465.71, 10394.95, 22984.86, 48594.57, 30918.34):
        raise SystemExit((skilled_bkk62["value"], own_bkk62["value"], fish_c62["value"], mine_bkk62["value"], northeast_job62["value"], skilled_s62["value"], south_job64["value"], skilled_ne64["value"], fish_n64["value"], mine_c64["value"], skilled_gb64["value"], rent64["value"]))
    if rent64.get("note") != "รวมประมง ป่าไม้ ล่าสัตว์ หาของป่า และบริการทางเกษตร":
        raise SystemExit(rent64.get("note"))
    if any(row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน")) for row in rows if row["id"].startswith("TH-SES-2545-R2-")):
        raise SystemExit("seven-day table kept a household share")
    leaked = [row["id"] for row in rows if row["year"] == "2544" and row["category"].startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน"))]
    if leaked:
        raise SystemExit(leaked[:5])
    if (own_land["value"], skilled44["value"], own_food["value"]) != (6331.32, 23167.07, 2417.17):
        raise SystemExit((own_land["value"], skilled44["value"], own_food["value"]))
    if (all_band["value"], low_band["value"], high_band["value"], low_food["value"]) != (10025, 3729, 26872, 1860):
        raise SystemExit((all_band["value"], low_band["value"], high_band["value"], low_food["value"]))
    if (bangkok_low["value"], municipal_high["value"], rural_low["value"]) != (9846.95, 26490.04, 3479.02):
        raise SystemExit((bangkok_low["value"], municipal_high["value"], rural_low["value"]))
    if (bkk_skilled["value"], town_own["value"], rural_food["value"]) != (32469.76, 7062.9, 2396.63):
        raise SystemExit((bkk_skilled["value"], town_own["value"], rural_food["value"]))
    if (nonfood["value"], clothing["value"], bangkok_nonfood["value"]) != (6469.22, 317.8, 12825.5):
        raise SystemExit((nonfood["value"], clothing["value"], bangkok_nonfood["value"]))
    if not nonfood["statistic"].startswith("ตาราง 1") or "ไม่รวมอาหาร" not in nonfood["statistic"]:
        raise SystemExit(nonfood["statistic"][:80])
    if not year44["statistic"].startswith("ตาราง 3.1"):
        raise SystemExit(year44["statistic"][:80])
    if not skilled["statistic"].startswith("ตาราง 7"):
        raise SystemExit(skilled["statistic"][:80])
    bought_food = next(row for row in rows if row["id"].startswith("TH-SES-2544-R32B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    home_food = next(row for row in rows if row["id"].startswith("TH-SES-2544-R32B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ครัวเรือนผลิตเอง, อาหารและเครื่องดื่ม 1/")
    owned_rent = next(row for row in rows if row["id"].startswith("TH-SES-2544-R32B-") and row["geo"] == "ทั่วราชอาณาจักร" and row["category"] == "ครัวเรือนผลิตเอง, ค่าประเมินค่าเช่าบ้านที่ครัวเรือนเป็นเจ้าของ")
    if (bought_food["value"], home_food["value"], owned_rent["value"]) != (2693.82, 417.73, 1191.51):
        raise SystemExit((bought_food["value"], home_food["value"], owned_rent["value"]))
    if home_food.get("note") != "รวมพืชผลที่ได้รับเป็นค่าเช่า":
        raise SystemExit(home_food.get("note"))
    if "ซื้อ" in own_food["category"]:
        raise SystemExit(own_food["category"])
    bangkok_bought = next(row for row in rows if row["id"].startswith("TH-SES-2544-R33B-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    rural_home = next(row for row in rows if row["id"].startswith("TH-SES-2544-R35B-") and row["geo"] == "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด" and row["category"].startswith("ครัวเรือนผลิตเอง, อาหารและเครื่องดื่ม"))
    if (bangkok_bought["value"], rural_home["value"]) != (5151.96, 517.65):
        raise SystemExit((bangkok_bought["value"], rural_home["value"], rural_home["category"]))
    rented_wage_housing = [row["id"] for row in rows if row["id"].startswith("TH-SES-2544-R32B-") and row["geo"].endswith("เช่าที่ดิน 1/") and "ที่อยู่อาศัย" in row["category"] and row["category"].startswith("ได้รับเป็นส่วนหนึ่งของค่าแรง")]
    if rented_wage_housing:
        raise SystemExit(rented_wage_housing)
    decile_bought = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51B-") and row["geo"] == "ครัวเรือนทั้งหมด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    decile_low_bought = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51B-") and row["geo"] == "ต่ำกว่า 878" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    decile_home = next(row for row in rows if row["id"].startswith("TH-SES-2544-R51B-") and row["geo"] == "ครัวเรือนทั้งหมด" and row["category"] == "ครัวเรือนผลิตเอง, อาหารและเครื่องดื่ม 1/")
    if (decile_bought["value"], decile_low_bought["value"], decile_home["value"]) != (2694, 1180, 418):
        raise SystemExit((decile_bought["value"], decile_low_bought["value"], decile_home["value"]))
    if decile_home.get("note") != "รวมพืชผลที่ได้รับเป็นค่าเช่า":
        raise SystemExit(decile_home.get("note"))
    bangkok_decile = next(row for row in rows if row["id"].startswith("TH-SES-2544-R52B-") and row["geo"] == "กทม. และ 3 จังหวัด" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    rural_decile = next(row for row in rows if row["id"].startswith("TH-SES-2544-R54B-") and row["geo"] == "นอกเขตเทศบาล ยกเว้น กทม.และ 3 จังหวัด, ต่ำกว่า 789" and row["category"] == "ซื้อ, อาหารและเครื่องดื่ม")
    if (bangkok_decile["value"], rural_decile["value"]) != (5151.96, 1085.35):
        raise SystemExit((bangkok_decile["value"], rural_decile["value"]))
    missing_wage_housing = [row["id"] for row in rows if row["id"].startswith("TH-SES-2544-R51B-") and row["geo"] == "ต่ำกว่า 878" and row["category"].startswith("ได้รับเป็นส่วนหนึ่งของค่าแรง") and "ที่อยู่อาศัย" in row["category"]]
    if missing_wage_housing:
        raise SystemExit(missing_wage_housing)
    path = ROOT / "th_ses.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
