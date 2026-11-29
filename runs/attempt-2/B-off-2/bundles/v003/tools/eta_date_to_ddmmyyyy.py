"""post tool for eta_date. Tests: [["2026-03-22", "22/03/2026"], ["8 June 2026", "08/06/2026"], ["2026-06-13 to 2026-06-16", "16/06/2026"], ["2026.02.24", "24/02/2026"], ["20-Sep-2026", "20/09/2026"], ["March 24, 2026", "24/03/2026"], ["14/05/2026", "14/05/2026"], ["", ""]]"""
import re

def run(value):
    months = {'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12}
    s = (value or '').strip()
    if not s:
        return value
    part = re.split(r'\s+to\s+|\s+-\s+|\s+\u2013\s+', s)[-1].strip()
    d = mo = y = None
    m = re.match(r'^(\d{4})[-./](\d{1,2})[-./](\d{1,2})$', part)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m = re.match(r'^(\d{1,2})[-/ .]+([A-Za-z]+)\.?,?[-/ .]+(\d{4})$', part)
        if m and m.group(2)[:3].lower() in months:
            d, mo, y = int(m.group(1)), months[m.group(2)[:3].lower()], int(m.group(3))
        else:
            m = re.match(r'^([A-Za-z]+)\.?\s+(\d{1,2}),?\s+(\d{4})$', part)
            if m and m.group(1)[:3].lower() in months:
                mo, d, y = months[m.group(1)[:3].lower()], int(m.group(2)), int(m.group(3))
            else:
                m = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{4})$', part)
                if m:
                    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if d is None or not (1 <= mo <= 12) or not (1 <= d <= 31):
        return value
    return "%02d/%02d/%04d" % (d, mo, y)
