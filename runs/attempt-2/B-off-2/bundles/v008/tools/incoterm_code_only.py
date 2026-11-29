"""post tool for incoterm. Tests: [["CIF Shanghai", "CIF"], ["DAP Busan", "DAP"], ["EXW", "EXW"], ["", ""], ["FOB", "FOB"], ["Unknown thing", "Unknown thing"]]"""
def run(value):
    if not isinstance(value, str):
        return value
    codes = ["EXW","FCA","FAS","FOB","CFR","CIF","CPT","CIP","DAP","DPU","DDP"]
    v = value.strip()
    parts = v.replace(",", " ").split()
    if parts and parts[0].upper() in codes:
        return parts[0].upper()
    return value
