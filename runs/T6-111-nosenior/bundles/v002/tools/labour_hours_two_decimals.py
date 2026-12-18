"""post tool for labour_hours. Tests: [["8", "8.00"], ["2.5", "2.50"], ["0.5", "0.50"], ["3", "3.00"], ["2.75", "2.75"], ["", ""], ["abc", "abc"], ["1.50", "1.50"]]"""
import re

def run(value):
    s = value.strip()
    m = re.fullmatch(r"(\d+)(?:\.(\d))?", s)
    if not m:
        return value
    whole = m.group(1)
    frac = m.group(2) or "0"
    return f"{whole}.{frac}0"
