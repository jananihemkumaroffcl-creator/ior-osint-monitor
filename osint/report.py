"""Tactical (last 24 h) and strategic (last 30 days) Markdown reports."""
from collections import Counter
from .analyze import window, trends

def _safe(s):
    return s.replace("[", "(").replace("]", ")").replace("|", "/")

def _head(title, region, now, n):
    return [f"# {title}: {region}", "",
            f"Generated {now:%Y-%m-%d %H:%M} UTC from {n} matching items. "
            "Automated keyword triage, **not verified intelligence**.", ""]

def tactical(items, region, now):
    recent = sorted(window(items, now, 1), key=lambda i: (-i["severity"], i["grade"]))
    out = _head("Tactical report (24 h)", region, now, len(recent))
    if not recent:
        return "\n".join(out + ["No matching items collected in this window."]) + "\n"
    out += ["| Severity | Grade | Type | Location | Headline |", "|---|---|---|---|---|"]
    out += [f"| {i['severity']} | {i['grade']} | {i['kind']} | {', '.join(i['locations'])} | "
            f"[{_safe(i['title'])}]({i['url']}) |" for i in recent[:20]]
    return "\n".join(out) + "\n"

def strategic(items, region, now):
    month = window(items, now, 30)
    out = _head("Strategic report (30 days)", region, now, len(month))
    out += ["## Week-on-week volume", "", "| Theme | Last 7 d | Previous 7 d | Direction |", "|---|---|---|---|"]
    has_baseline = bool(window(items, now, 7, 7))
    for c, (cur, prev) in sorted(trends(items, now).items(), key=lambda x: -x[1][0]):
        d = "no baseline" if not has_baseline else "up" if cur > prev else "down" if cur < prev else "flat"
        out.append(f"| {c.replace('_', ' ')} | {cur} | {prev} | {d} |")
    out += ["", "## Most mentioned locations", ""]
    out += [f"- {l}: {n}" for l, n in Counter(l for i in month for l in i["locations"]).most_common(5)]
    out += ["", "## Analyst assessment", "",
            "_Write by hand: key judgement, confidence (low / moderate / high), "
            "alternative explanation, what would change the judgement._"]
    return "\n".join(out) + "\n"
