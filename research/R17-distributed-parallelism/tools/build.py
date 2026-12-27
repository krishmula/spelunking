#!/usr/bin/env python3
"""Merge frontier/*.jsonl and frontier/hits into the record's TSV files. Ledger ids stay stable across rebuilds (frontier/ids.json)."""
import collections, csv, json, re
from common import ROOT, norm
F = ROOT / "frontier"; TODAY = "2026-12-26"
cell = lambda v: re.sub(r"\s+", " ", "; ".join(map(str, v)) if isinstance(v, list) else str(v if v is not None else "")).strip().replace('"', "'")
recs = {}; readings = 0
for p in sorted(F.glob("*.jsonl")):
    for line in open(p):
        if not line.strip(): continue
        r = json.loads(line); r["slice"] = [p.stem]; readings += 1; k = r["key"]
        if k in recs:
            a, b = (recs[k], r) if recs[k]["depth"] == "full" or r["depth"] != "full" else (r, recs[k])
            a["slice"] = sorted(set(a["slice"] + b["slice"])); a.setdefault("also", []).append(b)
            a["also"] += b.pop("also", []); recs[k] = a
        else: recs[k] = r
idf = F / "ids.json"; ids = json.loads(idf.read_text()) if idf.exists() else {}
for k in recs:
    if k not in ids: ids[k] = f"L{max([int(v[1:]) for v in ids.values()] or [0]) + 1}"
idf.write_text(json.dumps(ids, indent=0))
order = sorted(recs, key=lambda k: int(ids[k][1:]))
def write(name, cols, rows):
    with open(ROOT / name, "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows: f.write("\t".join(cell(x) for x in r) + "\n")
bf = F / "bearing.json"; bearing = json.loads(bf.read_text()) if bf.exists() else {}
write("ledger.tsv", "id title year venue type url fetched quote proves does_not_prove bearing".split(),
      [[ids[k], r["title"], r["year"], r["venue"], r["type"], r["url"], TODAY, r["quote"], r["proves"], r["does_not_prove"], bearing.get(ids[k], "landscape: " + cell(r["tags"]))] for k in order for r in [recs[k]]])
M = "problem mechanism why_works assumptions claims baselines models hardware interconnect workload metrics metrics_omitted sim_vs_real artifact author_limits author_future our_limits followups".split()
full = [k for k in order if recs[k]["depth"] == "full"]
write("matrix.tsv", ["id", "title", "authors", "date", "venue", "url", "loc"] + M + ["read_by_slices"],
      [[ids[k], r["title"], r["authors"], r.get("date", r["year"]), r["venue"], r["url"], r["loc"]] + [r.get(m, "") for m in M] + [r["slice"]] for k in full for r in [recs[k]]])
lim = []
for k in full:
    r = recs[k]; q = " | ".join(f"\"{x['quote']}\" ({x.get('loc', '')})" for x in r.get("more_quotes", []) if isinstance(x, dict))
    lim.append([ids[k], r["title"], r["author_limits"], r["author_future"], q, r["our_limits"], r["followups"]])
write("limitations.tsv", "id title author_limits author_future quotes our_critique later_work".split(), lim)
hits = {}; nh = 0
for p in sorted((F / "hits").glob("*.jsonl")):
    for line in open(p):
        h = json.loads(line); nh += 1; g = hits.setdefault(h["id"], dict(h, queries=set())); g["queries"].add(h["query"])
P = re.compile(r"infer|serv|decod|generat|prefill|LLM|language model|transformer|mixture-of-experts|\bMoE\b", re.I)
D = re.compile(r"parallel|distribut|multi-?(gpu|node|chip|device|instance|cluster)|cluster|GPUs|shard|partition|heterogen|collective|interconnect|network|communicat|all-reduce|all-to-all|expert|replica|pipelin|topolog|scal(e|ing)[- ](out|up)|disaggregat|migrat|edge|decentral|offload|placement|routing", re.I)
Y = re.compile(r"\bLLMs?\b|language model|transformer|mixture-of-experts|\bMoE\b|diffusion|attention|prefill", re.I)
def scope(h):
    t = h["title"] + " " + h["abstract"]
    return "in scope" if P.search(t) and D.search(t) and Y.search(t) and re.search(r"infer|serv|decod|prefill|generation", t, re.I) else "off scope"
rows = [[ids[k], r["depth"], r["title"], r["authors"], r.get("date", r["year"]), r["venue"], r["type"], r["url"], r["tags"], r["slice"], sorted(hits.get(k, {}).get("queries", []))[:4]] for k in order for r in [recs[k]]]
titles = {norm(recs[k]["title"]) for k in recs}; disc = [h for i, h in hits.items() if i not in recs and norm(h["title"]) not in titles]
ins = sorted((h for h in disc if scope(h) == "in scope"), key=lambda h: h["id"], reverse=True)
rows += [["", "abstract filter only", h["title"], h["authors"][:6], h["date"], h["comment"][:80] or "arXiv", "preprint", "https://arxiv.org/abs/" + h["id"], "", [], sorted(h["queries"])[:4]] for h in ins]
write("literature.tsv", "id depth title authors date venue_or_comment type url tags slices queries".split(), rows)
c = dict(source_readings=readings, distinct_sources=len(recs), full=len(full), screen=len(recs) - len(full), by_type=collections.Counter(r["type"] for r in recs.values()), by_year=collections.Counter(str(r["year"]) for r in recs.values()),
         search_hits=nh, distinct_hits=len(hits), hits_in_scope_by_filter=len([1 for h in hits.values() if scope(h) == "in scope"]), unread_in_scope=len(ins), literature_rows=len(rows))
(F / "counts.json").write_text(json.dumps(c, indent=1)); print(json.dumps(c))
