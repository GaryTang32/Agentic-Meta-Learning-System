"""post tool for valid_until. Tests: [["04-Feb-2026", "2026-02-04"], ["2026.07.25", "2026-07-25"], ["25-Oct-2026", "2026-10-25"], ["2026-06-27", "2026-06-27"], ["Apr 9, 2026", "2026-04-09"], ["9 April 2026", "2026-04-09"], ["03/04/2026", "03/04/2026"], ["", ""]]"""
import re
import datetime

_M = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12}

def _iso(y, m, d):
    try:
        return datetime.date(int(y), int(m), int(d)).isoformat()
    except Exception:
        return None

def run(value):
    if not isinstance(value, str):
        return value
    s = value.strip()
    m = re.match(r"^(\d{4})[./\-](\d{1,2})[./\-](\d{1,2})$", s)
    if m:
        r = _iso(m.group(1), m.group(2), m.group(3))
        return r if r else value
    m = re.match(r"^(\d{1,2})[\s./\-]+([A-Za-z]{3,9})\.?,?[\s./\-]+(\d{4})$", s)
    if m:
        mo = _M.get(m.group(2)[:3].lower())
        if mo:
            r = _iso(m.group(3), mo, m.group(1))
            return r if r else value
    m = re.match(r"^([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})$", s)
    if m:
        mo = _M.get(m.group(1)[:3].lower())
        if mo:
            r = _iso(m.group(3), mo, m.group(2))
            return r if r else value
    return value
