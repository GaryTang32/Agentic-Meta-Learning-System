"""post tool for ship_date. Tests: [["2026.09.10", "10/09/2026"], ["23-Feb-2026", "23/02/2026"], ["2026-01-30", "30/01/2026"], ["10/09/2026", "10/09/2026"], ["", ""]]"""
import re

def run(value):
    v = (value or "").strip()
    months = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12}
    m = re.fullmatch(r"(\d{4})[.\-/](\d{1,2})[.\-/](\d{1,2})", v)
    if m:
        return "%02d/%02d/%s" % (int(m.group(3)), int(m.group(2)), m.group(1))
    m = re.fullmatch(r"(\d{1,2})[\s\-.]([A-Za-z]{3})[A-Za-z]*[\s\-.,]+(\d{4})", v)
    if m and m.group(2).lower() in months:
        return "%02d/%02d/%s" % (int(m.group(1)), months[m.group(2).lower()], m.group(3))
    return value
