"""pre tool. Tests: [["c0006", "Closing wording found"], ["c0029", "Closing wording found"], ["c0039", "Closing wording found"], ["c0057", "Closing wording found"], ["c0082", "Closing wording found"]]"""
import re

CLOSE = re.compile(r"job is closed|fault cleared|returned to service|nothing outstanding|all in order|tested under load", re.I)
GUARD = re.compile(r"return visit|revisit|re-visit|parts to follow|awaiting|monitor|inspect again|scheduled|booked|\[x\]|(?<!nothing )(?<!no )outstanding", re.I)

def run(docs):
    text_all = " ".join(d["text"] for d in docs)
    if GUARD.search(text_all):
        return ""
    m = CLOSE.search(text_all)
    if not m:
        return ""
    return ("Closing wording found: '" + m.group(0) + "'. No return visit or further work "
            "is requested in the documents, so follow_up is NO.")
