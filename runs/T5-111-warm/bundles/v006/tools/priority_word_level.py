"""pre tool. Tests: [["c0020", "P1"], ["c0004", "P2"], ["c0050", "P3"], ["c0053", "P1"]]"""
import re

def run(docs):
    text = "\n".join(d["text"] for d in docs)
    if re.search(r"Response required within\s+\d+", text):
        return ""
    m = re.search(r"Priority:\s*(Urgent|High|Normal)\b", text)
    if not m:
        return ""
    level = {"Urgent": "P1", "High": "P2", "Normal": "P3"}[m.group(1)]
    return "No response line is printed; the printed priority word " + m.group(1) + " gives priority " + level + "."
