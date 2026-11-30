"""post tool for invoice_number. Tests: [["INV-203S3", "INV-20353"], ["INV-20B39", "INV-20839"], ["INV-2145O", "INV-21450"], ["INV-20177", "INV-20177"], ["20177", "20177"], ["", ""]]"""
import re

def run(value):
    m = re.fullmatch(r'(INV-)([0-9A-Za-z]{5})', value.strip())
    if not m:
        return value
    d = m.group(2)
    if d.isdigit():
        return value
    tbl = {'O': '0', 'o': '0', 'S': '5', 's': '5', 'B': '8', 'l': '1', 'I': '1', 'Z': '2', 'G': '6'}
    out = ''.join(tbl.get(c, c) for c in d)
    if out.isdigit():
        return m.group(1) + out
    return value
