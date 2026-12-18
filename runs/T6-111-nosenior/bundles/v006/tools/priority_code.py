"""post tool for priority. Tests: [["Urgent", "P1"], ["High", "P2"], ["Normal", "P3"], ["P2", "P2"], ["Response required within 24 hours", "P2"], ["Response required within 72 hours", "P3"], ["4 hours response", "P1"], ["24 hours", "P2"], ["Approved for quotation", "Approved for quotation"], ["", ""]]"""
import re

WORD = {"urgent": "P1", "high": "P2", "normal": "P3"}

def hours_to_code(h):
    if h <= 4:
        return "P1"
    if h <= 24:
        return "P2"
    return "P3"

def run(value):
    v = (value or "").strip()
    low = v.lower()
    if low in WORD:
        return WORD[low]
    if re.fullmatch(r"P[123]", v):
        return v
    # answer copies a window phrase or is empty: caller passes the window in the value
    m = re.search(r"(\d+)\s*hours?", low)
    if m and (low.startswith("response") or low.startswith("window") or low == m.group(0) or "hour" in low and not low.startswith("pass")):
        return hours_to_code(int(m.group(1)))
    return value
