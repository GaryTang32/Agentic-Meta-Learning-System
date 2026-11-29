"""pre tool. Tests: [["c0110", "CIF"], ["c0064", "No delivery-term"]]"""
def run(docs):
    import re
    spelled = [
        ("cost, insurance and freight", "CIF"),
        ("cost and freight", "CFR"),
        ("free on board", "FOB"),
        ("free carrier", "FCA"),
        ("ex works", "EXW"),
        ("ex-works", "EXW"),
        ("carriage and insurance paid", "CIP"),
        ("carriage paid", "CPT"),
        ("delivered at terminal", "DPU"),
        ("delivered at place", "DAP"),
        ("delivered duty paid", "DDP"),
    ]
    codes = {"EXW", "FCA", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP"}
    pat = re.compile(r"^\s*(incoterms?|terms of delivery|delivery terms|terms)\s*:\s*(.+)$", re.I | re.M)
    found = []
    for d in docs:
        for m in pat.finditer(d["text"]):
            val = m.group(2).strip()
            code = ""
            if val[:3] in codes and (len(val) == 3 or not val[3].isalpha()):
                code = val[:3]
            else:
                low = val.lower()
                for name, c in spelled:
                    if low.startswith(name):
                        code = c
                        break
            if code:
                found.append(code)
    codes_found = sorted(set(found))
    if not codes_found:
        return "No delivery-term line with an Incoterms code found."
    if len(codes_found) == 1:
        return "Delivery-term line gives code " + codes_found[0] + "."
    return "Conflicting delivery-term codes found: " + ", ".join(codes_found) + ". Use the governing document's line."
