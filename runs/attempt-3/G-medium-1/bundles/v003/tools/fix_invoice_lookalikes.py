"""post tool for invoice_number. Tests: [["INV-2072B", "INV-20728"], ["INV-2041l", "INV-20411"], ["INV-20B59", "INV-20859"], ["INV-2O968", "INV-20968"], ["2O968", "20968"], ["INV-20353", "INV-20353"], ["", ""]]"""
import re

def run(value):
    if not isinstance(value, str):
        return value
    m = re.match(r'^(INV-)?([0-9A-Za-z]{5})$', value.strip())
    if not m:
        return value
    body = m.group(2)
    if sum(c.isdigit() for c in body) < 3:
        return value
    table = {'O': '0', 'o': '0', 'B': '8', 'l': '1', 'I': '1'}
    body = ''.join(table.get(c, c) for c in body)
    if not body.isdigit():
        return value
    return (m.group(1) or '') + body
