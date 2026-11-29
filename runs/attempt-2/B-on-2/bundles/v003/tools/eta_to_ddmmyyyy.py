"""post tool for eta_date. Tests: [["2026-03-22", "22/03/2026"], ["26 February 2026", "26/02/2026"], ["April 28, 2026", "28/04/2026"], ["2026.05.06", "06/05/2026"], ["22/03/2026", "22/03/2026"], ["", ""]]"""
import re
import datetime

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

def _mk(y, m, d):
    try:
        datetime.date(int(y), int(m), int(d))
    except Exception:
        return None
    return "%02d/%02d/%04d" % (int(d), int(m), int(y))

def _mon(name):
    return MONTHS.get(name.lower()[:3])

def run(value):
    if value is None:
        return value
    s = str(value).strip()
    m = re.match(r"^(\d{4})[-./](\d{1,2})[-./](\d{1,2})$", s)
    if m:
        r = _mk(m.group(1), m.group(2), m.group(3))
        return r if r else value
    m = re.match(r"^(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\.?,?\s+(\d{4})$", s)
    if m and _mon(m.group(2)):
        r = _mk(m.group(3), _mon(m.group(2)), m.group(1))
        return r if r else value
    m = re.match(r"^([A-Za-z]+)\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})$", s)
    if m and _mon(m.group(1)):
        r = _mk(m.group(3), _mon(m.group(1)), m.group(2))
        return r if r else value
    return value
