"""pre tool. Tests: [["c0064", "35"], ["c0087", "35"], ["c0018", "14"], ["c0034", "42"]]"""
import re

PAT = re.compile(r"(?i)transit\s+time[^\n]*?(\d+)\s*weeks?")

def run(docs):
    for d in docs:
        m = PAT.search(d.get("text", ""))
        if m:
            n = int(m.group(1))
            return (d.get("name", "doc") + ": transit printed as " + str(n)
                    + " weeks, so days = " + str(n) + " x 7 = " + str(7 * n)
                    + ". Answer with the day count.")
    return ""
