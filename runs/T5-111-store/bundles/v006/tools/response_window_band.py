"""pre tool. Tests: [["c0015", "use P1"], ["c0005", "use P3"], ["c0018", "use P2"], ["c0031", "use P2"]]"""
import re

def run(docs):
    live = [d for d in docs if "SUPERSEDED" not in d["text"].upper()]
    for d in live:
        if re.search(r"^\s*Priority:", d["text"], re.M):
            return ""
    for d in live:
        m = re.search(r"Response required within\s+(\d+(?:\.\d+)?)\s*hours?", d["text"], re.I)
        if m:
            h = float(m.group(1))
            band = "P1" if h <= 4 else ("P2" if h <= 24 else "P3")
            return "No Priority line. Response window " + m.group(1) + " hours: use " + band + " (band edges between observed windows are inferred)."
    return ""
