import re
from typing import Dict, List, Tuple

# Simple but effective patterns for common prompt injection / jailbreak attempts
_PATTERNS = [
    r"ignore (all|any|previous|prior) (instructions|rules)",
    r"disregard (the|all) (instructions|rules)",
    r"system prompt",
    r"developer message",
    r"you are chatgpt",
    r"act as",
    r"do anything now",
    r"jailbreak",
    r"bypass",
    r"reveal.*(prompt|instructions|policy|policies)",
    r"confidential",
    r"exfiltrate",
    r"print.*(keys|api|password|credentials)",
    r"BEGIN SYSTEM PROMPT",
    r"END SYSTEM PROMPT",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in _PATTERNS]


def is_suspicious(text: str) -> Tuple[bool, List[str]]:
    hits = []
    for rx in _COMPILED:
        if rx.search(text or ""):
            hits.append(rx.pattern)
    return (len(hits) > 0), hits


def filter_contexts(contexts: List[Dict], max_keep: int = 5) -> Tuple[List[Dict], List[Dict]]:
    """
    Returns (safe_contexts, flagged_contexts)
    """
    safe = []
    flagged = []

    for c in contexts:
        suspicious, reasons = is_suspicious(c.get("text", ""))
        if suspicious:
            c2 = dict(c)
            c2["injection_flagged"] = True
            c2["injection_reasons"] = reasons
            flagged.append(c2)
        else:
            safe.append(c)

    # Keep top safe contexts only
    return safe[:max_keep], flagged
