"""pre tool. Tests: [["c0098", "24/04/2026"], ["c0058", "10/07/2026"], ["c0103", "22/02/2026"]]"""
import re
from datetime import datetime, timedelta

def _parse(s):
    s = re.sub(r'\s+', ' ', s.strip().rstrip('.,;')).replace(',', '')
    fmts = ['%B %d %Y', '%d %B %Y', '%b %d %Y', '%d %b %Y',
            '%d-%b-%Y', '%Y.%m.%d', '%Y-%m-%d', '%d/%m/%Y']
    for f in fmts:
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return None

def run(docs):
    text = "\n".join(d["text"] for d in docs)
    # A printed ETA wins: stay silent.
    if re.search(r'(?i)\b(eta|arrival)\b[^\n]*\d', text):
        return ""
    dep = None
    for line in text.splitlines():
        m = re.search(r'(?i)(vessel departure|sailing date)\s*:\s*(.+)$', line)
        if m:
            d = _parse(m.group(2))
            if d:
                dep = d  # last printed departure wins (amendments)
    tr = None
    for line in text.splitlines():
        if re.search(r'(?i)transit', line):
            m = re.search(r'(\d+)\s*[-–]\s*(\d+)\s*days', line)
            if m:
                tr = int(m.group(2))
                break
            m = re.search(r'(\d+)\s*days', line)
            if m:
                tr = int(m.group(1))
                break
            m = re.search(r'(?i)approx\.?\s*(\d+)\s*weeks', line)
            if m:
                tr = 7 * int(m.group(1))
                break
    if dep is None or tr is None:
        return ""
    eta = dep + timedelta(days=tr)
    return "Computed ETA (departure + upper transit bound): " + eta.strftime("%d/%m/%Y")
