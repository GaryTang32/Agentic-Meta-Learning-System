"""pre tool. Tests: [["c0015", "AT-444"], ["c0003", ""]]"""
import re

def run(docs):
    sites = ("Juniper Lane Bakery", "Fenwick Cold Store")
    text = " ".join(d.get("text", "") for d in docs)
    if not any(s in text for s in sites):
        return ""
    m = re.search(r"Asset:\s*AT-(\d+)", text)
    if not m:
        return ""
    digits = m.group(1)
    stripped = digits.lstrip("0") or "0"
    if stripped != digits:
        return "asset_tag: at this site write the tag without leading zeros: AT-" + stripped
    return ""
