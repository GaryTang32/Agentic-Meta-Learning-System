"""post tool for follow_up. Tests: [["", "NO"], ["none", "NO"], ["None", "NO"], ["No follow-up required", "NO"], ["Monitor for a week and inspect again.", "Monitor for a week and inspect again."], ["YES", "YES"]]"""
import re

NO_FORM = re.compile(r"\s*(|none|no|no follow[- ]up( required| needed)?|no further (action|work)|not required|nil|n/a)\s*\.?\s*$", re.I)

def run(value):
    if NO_FORM.match(value):
        return "NO"
    return value
