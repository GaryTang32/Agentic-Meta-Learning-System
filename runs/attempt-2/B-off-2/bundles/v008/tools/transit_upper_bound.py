"""post tool for transit_days. Tests: [["16-18", "18"], ["26-30 days", "30"], ["21 \u2013 25", "25"], ["18", "18"], ["", ""], ["12 days", "12"]]"""
import re

def run(value):
    if value is None:
        return value
    m = re.match(r'^\s*(\d+)\s*(?:-|\u2013|\u2014|to)\s*(\d+)\s*(?:days?)?\s*$', str(value))
    if m:
        return str(max(int(m.group(1)), int(m.group(2))))
    m = re.match(r'^\s*(\d+)\s*days?\s*$', str(value))
    if m:
        return m.group(1)
    return value
