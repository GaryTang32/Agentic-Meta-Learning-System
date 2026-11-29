"""post tool for incoterm. Tests: [["DAP Busan", "DAP"], ["EXW Los Angeles", "EXW"], ["CIF", "CIF"], ["", ""], ["unknown", "unknown"]]"""
import re

def run(value):
    if not value:
        return value
    m = re.search(r'\b(EXW|FOB|CIF|DAP|CIP|CPT|FCA|FAS|CFR|DDP|DPU)\b', value.upper())
    if m:
        return m.group(1)
    return value
