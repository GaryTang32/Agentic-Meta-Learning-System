"""post tool for transit_days. Tests: [["12-15", "15"], ["7-9 days", "9"], ["20 - 24", "24"], ["26", "26"], ["", ""], ["approx. 6 weeks", "approx. 6 weeks"]]"""
import re

def run(value):
    m = re.fullmatch(r"\s*(\d+)\s*[-–]\s*(\d+)\s*(?:days?)?\s*", value)
    if m:
        return m.group(2)
    return value
