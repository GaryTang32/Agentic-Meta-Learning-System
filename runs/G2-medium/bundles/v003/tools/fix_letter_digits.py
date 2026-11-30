"""post tool for invoice_number. Tests: [["INV-2072B", "INV-20728"], ["INV-20B59", "INV-20859"], ["INV-2O968", "INV-20968"], ["2O968", "20968"], ["INV-20177", "INV-20177"], ["", ""]]"""
import re

def run(value):
    m = re.match(r'^(INV-)?([0-9OB]{5})$', value.strip())
    if not m:
        return value
    body = m.group(2)
    if sum(c.isdigit() for c in body) < 3:
        return value
    body = body.replace('O', '0').replace('B', '8')
    return (m.group(1) or '') + body
