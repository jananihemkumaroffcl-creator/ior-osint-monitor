"""Tagging, location matching, scoring, source grading and trends."""
import re
from collections import Counter
from datetime import datetime, timedelta
from urllib.parse import urlparse

def has(term, text):
    return re.search(rf"\b{re.escape(term)}(s|es|ed|ing)?\b", text, re.I) is not None

def grade(url, table):
    host = urlparse(url).netloc.lower()
    for domain, g in table.items():
        if host == domain or host.endswith("." + domain):
            return g
    return "F"  # Admiralty code: reliability cannot be judged

def analyze(item, cfg):
    t = item["title"]
    return {**item,
            "categories": [c for c, kw in cfg["categories"].items() if any(has(k, t) for k in kw)],
            "locations": [l for l in cfg["locations"] if has(l, t)],
            "severity": sum(w for k, w in cfg["severity_terms"].items() if has(k, t)),
            "grade": grade(item["url"], cfg["source_reliability"])}

def dedupe(items):
    seen, out = set(), []
    for i in items:
        keys = {i["url"], re.sub(r"\W+", "", i["title"].lower())}
        if not keys & seen:
            out.append(i)
        seen |= keys
    return out

def relevant(i):
    return bool(i["categories"] and i["locations"])

def window(items, now, days, offset=0):
    end = now - timedelta(days=offset)
    start = end - timedelta(days=days)
    return [i for i in items if start < datetime.fromisoformat(i["published"]) <= end]

def trends(items, now, days=7):
    cur, prev = (Counter(c for i in window(items, now, days, o) for c in i["categories"])
                 for o in (0, days))
    return {c: (cur[c], prev[c]) for c in cur.keys() | prev.keys()}
