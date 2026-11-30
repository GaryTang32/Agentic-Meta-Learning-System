"""post tool for invoice_number. Tests: [["INV-203S3", "INV-20353"], ["INV-20B39", "INV-20839"], ["INV-20B59", "INV-20859"], ["INV-20630", "INV-20630"], ["20177", "20177"], ["", ""]]"""
import re

def run(value):
    m = re.fullmatch(r"(INV-)([A-Za-z0-9]{5})", value.strip())
    if not m:
        return value
    digits = m.group(2)
    if digits.isdigit():
        return value
    table = {"S": "5", "s": "5", "O": "0", "o": "0", "B": "8", "l": "1", "I": "1", "Z": "2"}
    fixed = "".join(table.get(c, c) for c in digits)
    if not fixed.isdigit():
        return value
    return m.group(1) + fixed
