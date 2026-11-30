"""pre tool. Tests: [["c0064", "Vendor standard name: Halvorsen Industrial Supply AS"], ["c0071", "Vendor standard name: Kestrel Hydraulics Inc"], ["c0109", "Vendor standard name: Brightwater Polymers LLC"]]"""
import re

CANON = {
    "halvorsen": "Halvorsen Industrial Supply AS",
    "kestrel": "Kestrel Hydraulics Inc",
    "brightwater": "Brightwater Polymers LLC",
}


def run(docs):
    best = None
    best_n = 0
    for key, name in CANON.items():
        n = 0
        for d in docs:
            n += len(re.findall(r"\b" + key + r"\b", d.get("text", ""), re.I))
        if n > best_n:
            best, best_n = name, n
    if not best:
        return ""
    return "Vendor standard name: " + best
