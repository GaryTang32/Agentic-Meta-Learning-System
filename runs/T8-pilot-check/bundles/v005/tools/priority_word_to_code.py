"""post tool for priority. Tests: [["Urgent", "P1"], ["High", "P2"], ["Normal", "P3"], ["P2", "P2"], ["Low", "Low"], ["", ""]]"""
def run(value):
    mapping = {"Urgent": "P1", "High": "P2", "Normal": "P3"}
    v = value.strip()
    return mapping.get(v, value)
