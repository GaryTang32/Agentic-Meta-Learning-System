"""post tool for follow_up. Tests: [["Part on order, a second visit is needed to fit it.", "YES"], ["No further action required.", "NO"], ["Tested under load, all in order.", "NO"], ["Nothing outstanding", "NO"], ["None", "NO"], ["Monitor for a week and inspect again.", "Monitor for a week and inspect again."], ["YES", "YES"], ["", ""]]"""
def run(value):
    v = value.strip()
    low = v.lower().rstrip(".")
    if low == "":
        return value
    if "second visit" in low or low.startswith("part on order") or " on order" in low:
        return "YES"
    if low in ("none", "nothing outstanding", "no", "nil"):
        return "NO"
    if "no further action" in low or "all in order" in low:
        return "NO"
    return value
