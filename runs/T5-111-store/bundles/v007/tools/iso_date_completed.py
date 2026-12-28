"""post tool for completed_date. Tests: [["25 July 2026", "2026-07-25"], ["7 March 2026", "2026-03-07"], ["14.08.2026", "2026-08-14"], ["11 August 2026", "2026-08-11"], ["04/23/2026", "2026-04-23"], ["05/03/2026", "05/03/2026"], ["2026-05-03", "2026-05-03"], ["Work completed on: 3 May 2026", "Work completed on: 3 May 2026"], ["30 February 2026", "30 February 2026"]]"""
import re
import datetime

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}

def _iso(d, m, y):
    try:
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None

def run(value):
    s = value.strip()
    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]+)\.?\s+(\d{4})", s)
    if m and m.group(2).lower() in MONTHS:
        out = _iso(int(m.group(1)), MONTHS[m.group(2).lower()], int(m.group(3)))
        return out if out else value
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s)
    if m:
        out = _iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return out if out else value
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a > 12 and b <= 12:
            out = _iso(a, b, y)
            return out if out else value
        if b > 12 and a <= 12:
            out = _iso(b, a, y)
            return out if out else value
        return value
    return value
