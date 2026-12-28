"""pre tool. Tests: [["c0068", "P1"], ["c0078", "P1"], ["c0052", "P1"], ["c0058", "P1"], ["c0043", "P2"], ["c0057", "P3"], ["c0045", "P2"]]"""
import re

MAP = {2: "P1", 4: "P1", 8: "P2", 72: "P3"}

def run(docs):
    live = [d for d in docs if "SUPERSEDED" not in d["text"]]
    for d in live:
        t = d["text"]
        if re.search(r"^Priority:", t, re.M):
            return ""
        m = re.search(r"Response required within (\d+) hours", t)
        if m:
            h = int(m.group(1))
            if h in MAP:
                return ("Priority from the live order's response window: %d hours gives %s (no Priority line is printed)." % (h, MAP[h]))
            return ""
    return ""
