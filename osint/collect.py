"""Collectors for public sources: GDELT (news), Mastodon (social), RSS."""
import html, json, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ior-osint-monitor/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def _clean(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s or "")).split())

def _item(kind, title, url, when):
    return {"kind": kind, "title": _clean(title)[:300], "url": url,
            "published": when.astimezone(timezone.utc).isoformat()}

def parse_gdelt(raw):
    return [_item("news", a["title"], a["url"],
                  datetime.strptime(a["seendate"], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc))
            for a in json.loads(raw).get("articles", [])]

def parse_mastodon(raw):
    # Account names are deliberately not stored: we monitor topics, not people.
    return [_item("social", p["content"], p["url"],
                  datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")))
            for p in json.loads(raw)]

def parse_rss(raw):
    return [_item("news", i.findtext("title"), i.findtext("link"),
                  parsedate_to_datetime(i.findtext("pubDate")))
            for i in ET.fromstring(raw).iter("item") if i.findtext("pubDate")]

def collect(cfg):
    q = urllib.parse.urlencode({"query": cfg["gdelt_query"], "mode": "artlist", "format": "json",
                                "maxrecords": 100, "timespan": "3d"})
    jobs = [(parse_gdelt, f"https://api.gdeltproject.org/api/v2/doc/doc?{q}")]
    jobs += [(parse_mastodon, f"{cfg['mastodon_instance']}/api/v1/timelines/tag/{t}?limit=40")
             for t in cfg["mastodon_tags"]]
    jobs += [(parse_rss, u) for u in cfg["rss_feeds"]]
    items = []
    for parser, url in jobs:
        try:
            items += parser(_get(url))
        except Exception as e:  # one dead source must not stop the run
            print(f"WARN {url}: {e}", file=sys.stderr)
    return items
