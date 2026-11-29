"""post tool for payment_terms. Tests: [["Net 45", "NET45"], ["within 60 days of invoice date", "NET60"], ["cash on delivery", "COD"], ["NET30", "NET30"], ["", ""], ["Net30", "NET30"]]"""
import re

def run(value):
    if not value:
        return value
    v = value.strip()
    low = v.lower()
    if re.fullmatch(r"net\d+", low):
        return low.upper()
    if "cash on delivery" in low or re.search(r"\bcod\b", low):
        return "COD"
    m = re.search(r"net\s*-?\s*(\d+)", low)
    if m:
        return "NET" + m.group(1)
    m = re.search(r"(\d+)\s*days", low)
    if m:
        return "NET" + m.group(1)
    return value
