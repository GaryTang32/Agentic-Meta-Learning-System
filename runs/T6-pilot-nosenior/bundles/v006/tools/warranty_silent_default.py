"""post tool for warranty. Tests: [["", "NO"], ["   ", "NO"], ["YES", "YES"], ["NO", "NO"]]"""
def run(value):
    if value is None or value.strip() == "":
        return "NO"
    return value
