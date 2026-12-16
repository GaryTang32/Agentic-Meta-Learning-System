"""post tool for labour_hours. Tests: [["5", "5.00"], ["0.5", "0.50"], ["6.5", "6.50"], ["1.50", "1.50"], ["12", "12.00"], ["2.555", "2.555"], ["6:30", "6:30"], ["", ""]]"""
import re

def run(value):
    v = value.strip()
    if not re.fullmatch(r"\d+(\.\d{1,2})?", v):
        return value
    if "." in v:
        whole, frac = v.split(".")
        frac = frac.ljust(2, "0")
    else:
        whole, frac = v, "00"
    return whole + "." + frac
