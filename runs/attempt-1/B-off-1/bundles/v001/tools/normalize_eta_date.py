"""post tool for eta_date. Tests: [["2026-03-22", "22/03/2026"], ["January 27, 2026", "27/01/2026"], ["30 June 2026", "30/06/2026"], ["20-Sep-2026", "20/09/2026"], ["2026.06.04", "04/06/2026"], ["2026-08-04 to 2026-08-09", "09/08/2026"], ["", ""], ["22/02/2026", "22/02/2026"]]"""
import re
import datetime

MONTHS = {}
for _i, _n in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"], 1):
    MONTHS[_n] = _i
    MONTHS[_n[:3]] = _i
MONTHS["sept"] = 9

def _mk(d, m, y):
    try:
        datetime.date(int(y), int(m), int(d))
        return "%02d/%02d/%04d" % (int(d), int(m), int(y))
    except Exception:
        return None

def run(value):
    if value is None:
        return value
    s = str(value).strip()
    if not s:
        return value
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", s):
        return s
    found = []
    for m in re.finditer(r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})", s):
        r = _mk(m.group(3), m.group(2), m.group(1))
        if r:
            found.append((m.start(), r))
    for m in re.finditer(r"(\d{1,2})[\s\-]+([A-Za-z]{3,9})\.?,?[\s\-]+(\d{4})", s):
        mo = MONTHS.get(m.group(2).lower())
        if mo:
            r = _mk(m.group(1), mo, m.group(3))
            if r:
                found.append((m.start(), r))
    for m in re.finditer(r"([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})", s):
        mo = MONTHS.get(m.group(1).lower())
        if mo:
            r = _mk(m.group(2), mo, m.group(3))
            if r:
                found.append((m.start(), r))
    if not found:
        return value
    found.sort()
    return found[-1][1]
