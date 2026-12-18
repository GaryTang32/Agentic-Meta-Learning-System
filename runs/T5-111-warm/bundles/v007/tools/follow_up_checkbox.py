"""pre tool. Tests: [["c0031", "YES"], ["c0111", "YES"], ["c0116", "YES"]]"""
import re

def run(docs):
    text = "\n".join(d["text"] for d in docs)
    if re.search(r"Follow-up required:\s*\[[xX]\]", text):
        return "The service report prints Follow-up required as ticked [x]; the answer for follow_up is YES."
    return ""
