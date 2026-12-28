"""post tool for labour_hours. Tests: [["8", "8.00"], ["0.5", "0.50"], ["4.0", "4.00"], ["2.50", "2.50"], [" 3 ", "3.00"], ["1 h 30 min", "1 h 30 min"], ["n/a", "n/a"], ["", ""]]"""
from decimal import Decimal, ROUND_HALF_UP
import re

def run(value):
    v = value.strip()
    if not re.fullmatch(r"\d{1,3}(\.\d{1,2})?", v):
        return value
    return str(Decimal(v).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
