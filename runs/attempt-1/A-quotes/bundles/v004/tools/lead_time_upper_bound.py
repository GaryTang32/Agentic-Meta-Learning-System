"""post tool for lead_time_days. Tests: [["35-49", "49"], ["7-12", "12"], ["14 \u2013 28", "28"], ["28", "28"], ["", ""], ["10 to 17 days", "17"]]"""
import re

def run(value):
    if value is None:
        return value
    s = str(value).strip()
    m = re.fullmatch(r'(\d+)\s*(?:-|–|—|to)\s*(\d+)(?:\s*days?)?', s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return str(max(a, b))
    return value
