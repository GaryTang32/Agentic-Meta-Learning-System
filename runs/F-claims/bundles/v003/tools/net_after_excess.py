"""pre tool. Tests: [["c0098", "6257.33"], ["c0001", "2650.12"], ["c0027", "455.19"]]"""
import re
from decimal import Decimal

def run(docs):
    text = "\n".join(d["text"] for d in docs)
    m = re.search(r"Approved amount:\s*£([\d,]+\.\d{2})", text)
    if not m:
        return ""
    if not re.search(r"less the standard[^.\n]*excess", text):
        return ""
    p = re.search(r"POL-(PRP|MTR|TRV)", text)
    if not p:
        return ""
    ex = {"PRP": 500, "MTR": 250, "TRV": 100}[p.group(1)]
    net = Decimal(m.group(1).replace(",", "")) - Decimal(ex)
    return "settled_amount: net after standard excess = " + str(net.quantize(Decimal("0.01")))
