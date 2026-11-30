"""pre tool. Tests: [["c0004", "AT-7619"], ["c0010", "AT-3925"], ["c0061", ""]]"""
import re

def run(docs):
    for d in docs:
        if "MAINTENANCE WORK ORDER" in d.get("text", ""):
            return ""
    for d in docs:
        m = re.search(r"Asset:\s*AT-(\d+)", d.get("text", ""))
        if m:
            digits = m.group(1)
            stripped = digits.lstrip("0") or "0"
            if stripped != digits:
                return "asset_tag: on this layout write the tag without leading zeros: AT-" + stripped
            return ""
    return ""
