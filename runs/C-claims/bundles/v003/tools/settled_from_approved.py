"""pre tool. Tests: [["c0042", "7365.41"], ["c0031", "9354.13"], ["c0097", "3042.13"]]"""
def run(docs):
    import re
    from decimal import Decimal
    text = "\n".join(d["text"] for d in docs)
    m = re.search(r"Approved amount:\s*£\s*([\d,]+\.\d{2})", text)
    if not m:
        return ""
    appr = Decimal(m.group(1).replace(",", ""))
    e = re.search(r"Policy excess:\s*£\s*([\d,]+\.\d{2})", text)
    if e:
        exc = Decimal(e.group(1).replace(",", ""))
    elif re.search(r"standard policy excess", text):
        exc = Decimal("250.00")
    else:
        exc = Decimal("0.00")
    val = appr - exc
    return "settled_amount: approved " + str(appr) + " minus excess " + str(exc) + " = " + str(val) + ". Use " + str(val) + "."
