"""pre tool. Tests: [["c0014", "P3"], ["c0016", "P1"], ["c0035", "P2"], ["c0043", "P2"], ["c0057", "P3"]]"""
import re

TABLE = {2: "P1", 4: "P1", 8: "P2", 72: "P3"}

def run(docs):
    hours = set()
    for d in docs:
        name = d.get("name", "")
        text = d.get("text", "")
        if re.search(r"SUPERSEDED", name + " " + text):
            continue
        if re.search(r"^\s*Priority\s*:", text, re.M):
            return ""
        for m in re.finditer(r"Response required within\s+(\d+)\s+hours?", text, re.I):
            hours.add(int(m.group(1)))
    if len(hours) != 1:
        return ""
    h = hours.pop()
    if h not in TABLE:
        return ""
    return "Response time on the active order: %d hours. Response-time table gives %s." % (h, TABLE[h])
