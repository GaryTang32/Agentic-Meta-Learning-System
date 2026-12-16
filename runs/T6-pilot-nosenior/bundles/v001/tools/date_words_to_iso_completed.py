"""post tool for completed_date. Tests: [["9 May 2026", "2026-05-09"], ["25 March 2026", "2026-03-25"], ["8 August 2026", "2026-08-08"], ["7 September 2026", "2026-09-07"], ["2026-05-09", "2026-05-09"], ["31 February 2026", "31 February 2026"], ["Planned completion 23 April 2026", "Planned completion 23 April 2026"]]"""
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
