#!/usr/bin/env python3
"""arXiv title+abstract search. usage: search.py <agent> <max 25-200> '"tensor parallelism" inference' ...
All words must match; quote phrases. Results are newest first unless RELEVANCE=1. Logs hits to frontier/hits/<agent>.jsonl."""
import html, json, os, re, sys, urllib.parse
from common import ROOT, get
agent, n = sys.argv[1], int(sys.argv[2]); log = ROOT / "frontier/hits"; log.mkdir(exist_ok=True)
size = next(s for s in (25, 50, 100, 200) if s >= min(n, 200))
clean = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t or ""))).strip()
def first(p, t): m = re.search(p, t, re.S); return clean(m.group(1)) if m else ""
for q in sys.argv[3:]:
    url = "https://arxiv.org/search/?" + urllib.parse.urlencode(dict(query=q, searchtype="all", abstracts="show", order="" if os.environ.get("RELEVANCE") else "-announced_date_first", size=size))
    try: page = get(url, gap=4).decode("utf8", "replace")
    except Exception as e: print("FAILED", q, repr(e)[:120]); continue
    total = first(r"Showing [\d,]+.{1,3}[\d,]+ of ([\d,]+) results", page) or "0-or-all"
    items = page.split('<li class="arxiv-result">')[1:]; print(f"## {q} -> {len(items)} of {total}")
    with open(log / f"{agent}.jsonl", "a") as f:
        for t in items:
            pid = first(r"arxiv\.org/abs/([^\"v]+)", t)
            d = re.search(r"Submitted</span>\s*(\d+) (\w+), (\d{4})", t)
            r = dict(id=pid, date=" ".join(d.groups()) if d else "", title=first(r'<p class="title[^>]*>(.*?)</p>', t),
                     authors=re.findall(r"searchtype=author[^>]*>([^<]+)</a>", t), abstract=re.sub(r"\s*△ Less$", "", first(r'abstract-full[^>]*>(.*?)</span>\s*</p>', t)),
                     comment=first(r"Comments:</span>(.*?)</p>", t), query=q, agent=agent)
            f.write(json.dumps(r) + "\n"); print(r["id"], d.group(3) if d else "", r["title"], "|", r["comment"][:60])
