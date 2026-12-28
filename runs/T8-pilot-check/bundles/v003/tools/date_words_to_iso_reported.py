"""post tool for reported_date. Tests: [["6 May 2026", "2026-05-06"], ["3 June 2026", "2026-06-03"], ["10 August 2026", "2026-08-10"], ["7 September 2026", "2026-09-07"], ["2026-05-06", "2026-05-06"], ["31 February 2026", "31 February 2026"], ["Planned completion 6 May 2026", "Planned completion 6 May 2026"]]"""
import re
import datetime

MONTHS = {m: i for i, m in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"], start=1)}

def run(value):
    m = re.fullmatch(r"\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})\s*", value)
    if not m:
        return value
    month = MONTHS.get(m.group(2).lower())
    if month is None:
        return value
    try:
        d = datetime.date(int(m.group(3)), month, int(m.group(1)))
    except ValueError:
        return value
    return d.isoformat()
