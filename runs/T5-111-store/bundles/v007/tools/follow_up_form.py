"""post tool for follow_up. Tests: [["None", "NO"], ["", "NO"], ["No further action required.", "NO"], ["No follow-up required", "NO"], ["Monitoring not required", "NO"], ["Second visit needed to fit part (on order)", "YES"], ["Return visit needed; temporary repair only", "YES"], ["Monitor for a week and inspect again.", "YES"], ["Tested under load, all in order", "Tested under load, all in order"], ["YES", "YES"]]"""
import re

def run(value):
    low = value.strip().lower().rstrip(".").strip()
    if low == "":
        return "NO"
    if low in ("yes", "y"):
        return "YES"
    if low in ("no", "n"):
        return "NO"
    if re.match(r"^(none|nothing|nil|n/a|na)\b", low) or re.match(r"^no\b", low):
        return "NO"
    if "not required" in low or "not needed" in low:
        return "NO"
    triggers = ("second visit", "return visit", "further visit", "monitor", "inspect again", "part on order")
    if any(t in low for t in triggers):
        return "YES"
    return value
