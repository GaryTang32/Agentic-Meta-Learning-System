"""post tool for incoterm. Tests: [["EXW Santos", "EXW"], ["DAP Busan", "DAP"], ["FOB Durban", "FOB"], ["CIF", "CIF"], ["EXW - Shanghai", "EXW"], ["", ""], ["Pelican Freight", "Pelican Freight"]]"""
import re

CODES = ("EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP", "FAS", "FOB", "CFR", "CIF")

def run(value):
    m = re.match(r"^\s*([A-Za-z]{3})\b", value or "")
    if m and m.group(1).upper() in CODES:
        return m.group(1).upper()
    return value
