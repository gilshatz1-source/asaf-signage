#!/usr/bin/env python3
"""Fetch ynet RSS feeds and write news.json (titles only, unmodified)."""
import json, sys, urllib.request, datetime
import xml.etree.ElementTree as ET

FEEDS = [
    ("flash", "https://www.ynet.co.il/Integration/StoryRss1854.xml", 12),
    ("news",  "https://www.ynet.co.il/Integration/StoryRss2.xml", 10),
    ("sport", "https://www.ynet.co.il/Integration/StoryRss3.xml", 10),
]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

out = {c: [] for c, _, _ in FEEDS}
for cat, url, n in FEEDS:
    try:
        root = ET.fromstring(fetch(url))
        for it in root.iter("item"):
            t = (it.findtext("title") or "").strip()
            if t:
                out[cat].append(t)
            if len(out[cat]) >= n:
                break
    except Exception as e:
        print("feed failed", cat, e, file=sys.stderr)

# interleave: flash, sport, news, flash, sport, news ...
items, i = [], 0
while any(i < len(v) for v in out.values()):
    for cat in ("flash", "sport", "news"):
        if i < len(out[cat]):
            items.append({"c": cat, "t": out[cat][i]})
    i += 1

if not items:
    print("no items fetched", file=sys.stderr)
    sys.exit(1)

with open("news.json", "w", encoding="utf-8") as f:
    json.dump({"updated": datetime.datetime.utcnow().isoformat() + "Z", "items": items}, f, ensure_ascii=False)
print("wrote", len(items), "items")
