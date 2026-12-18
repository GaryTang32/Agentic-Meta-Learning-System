"""pre tool. Tests: [["c0002", "Response window: 24 hours"], ["c0018", "Response window: 8 hours"]]"""
import re

def run(docs):
    for d in docs:
        t = d.get("text", "")
        if "SUPERSEDED" in t.upper():
            continue
        m = re.search(r"Response required within\s+(\d+)\s*hours?", t, re.I)
        if m:
            return "Response window: %s hours" % m.group(1)
    return ""
