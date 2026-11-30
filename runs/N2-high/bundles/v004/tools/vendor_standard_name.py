"""pre tool. Tests: [["c0064", "Halvorsen Industrial Supply AS"], ["c0071", "Kestrel Hydraulics Inc"], ["c0031", "Kestrel Hydraulics Inc"], ["c0026", "Orchard Valley Packaging Ltd"]]"""
import re

def run(docs):
    pats = [
        (r"halvorsen\s+ind", "Halvorsen Industrial Supply AS"),
        (r"kestrel\s+hydr", "Kestrel Hydraulics Inc"),
        (r"orchard\s+valley\s+pa?c?k", "Orchard Valley Packaging Ltd"),
        (r"brightwater\s+polym", "Brightwater Polymers LLC"),
        (r"meridian\s+fasteners", "Meridian Fasteners GmbH"),
        (r"quillon\s+aerospace", "Quillon Aerospace Parts SAS"),
        (r"lumen\s+electrical", "Lumen Electrical Wholesale BV"),
        (r"ironbridge\s+castings", "Ironbridge Castings"),
    ]
    text = "\n".join(d.get("text", "") for d in docs).lower()
    best = None
    for p, name in pats:
        m = re.search(p, text)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), name)
    if best is None:
        return ""
    return "Standard vendor name (seller): " + best[1] + ". Use it for vendor_name and for vendor_code memory."
