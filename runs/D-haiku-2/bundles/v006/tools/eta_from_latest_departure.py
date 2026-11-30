"""pre tool. Tests: [["c0099", "Computed ETA (departure + upper transit bound): 15/06/2026"], ["c0073", "Computed ETA (departure + upper transit bound): 09/05/2026"], ["c0083", "Computed ETA (departure + upper transit bound): 01/09/2026"]]"""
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

def _transit(text):
    for line in text.splitlines():
        if re.search(r'(?i)transit', line):
            m = re.search(r'(\d+)\s*[-–]\s*(\d+)\s*days', line)
            if m:
                return int(m.group(2))
            m = re.search(r'(\d+)\s*days', line)
            if m:
                return int(m.group(1))
            m = re.search(r'(?i)approx\.?\s*(\d+)\s*weeks', line)
            if m:
                return 7 * int(m.group(1))
    return None

def _doc_info(text):
    issued = None
    for line in text.splitlines():
        m = re.search(r'(?i)document issued\s*:\s*(.+)$', line)
        if m:
            d = _parse(m.group(1))
            if d:
                issued = d
    dep = None
    for line in text.splitlines():
        m = re.search(r'(?i)(vessel departure|sailing date|departure date)\s*:\s*(.+)$', line)
        if m:
            d = _parse(m.group(2))
            if d:
                dep = d
    return issued, dep

def run(docs):
    text = "\n".join(d["text"] for d in docs)
    # A printed ETA wins: stay silent.
    if re.search(r'(?i)\b(eta|arrival)\b[^\n]*\d', text):
        return ""
    best = None
    for i, d in enumerate(docs):
        issued, dep = _doc_info(d["text"])
        if dep is None:
            continue
        key = (issued or datetime.min, i)
        if best is None or key > best[0]:
            best = (key, dep, d["text"])
    if best is None:
        return ""
    dep, base_text = best[1], best[2]
    tr = _transit(base_text)
    if tr is None:
        tr = _transit(text)
    if tr is None:
        return ""
    eta = dep + timedelta(days=tr)
    return "Computed ETA (departure + upper transit bound): " + eta.strftime("%d/%m/%Y")
