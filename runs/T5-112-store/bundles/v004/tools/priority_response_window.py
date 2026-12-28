"""pre tool. Tests: [["c0003", "P2"], ["c0028", "P3"], ["c0037", "P1"]]"""
import re

def run(docs):
    # Guard: a printed Priority line is read by the extractor; say nothing here.
    if any(re.search(r"priority\s*:", d["text"], re.I) for d in docs):
        return ""
    windows = set()
    for d in docs:
        t = d["text"]
        # Superseded orders do not set the current window.
        if re.search(r"superseded", t, re.I):
            continue
        for m in re.finditer(r"response\s+required\s+within\s+(\d+)\s*hours?", t, re.I):
            windows.add(int(m.group(1)))
    if len(windows) != 1:
        return ""
    h = windows.pop()
    if h <= 4:
        code = "P1"
    elif h <= 24:
        code = "P2"
    else:
        code = "P3"
    return ("No Priority line is printed. Response window on the current order: "
            f"{h} hours. Window-to-code rule gives {code}.")
