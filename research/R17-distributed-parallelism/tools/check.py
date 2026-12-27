#!/usr/bin/env python3
"""Validate source records. usage: check.py frontier/<slice>.jsonl ...
Every quote must appear verbatim (ignoring case, spacing, hyphenation, punctuation) in the cached text of the record's source."""
import json, re, sys
from common import CACHE, key_for, norm
BASE = "key title authors year venue type url depth quote loc proves does_not_prove tags".split()
FULL = "problem mechanism why_works assumptions claims baselines models hardware interconnect workload metrics metrics_omitted sim_vs_real artifact author_limits author_future our_limits followups".split()
TYPES = "paper preprint engineering repo trace secondary".split(); bad = 0; n = f = 0; seen = {}
for path in sys.argv[1:]:
    for i, line in enumerate(open(path), 1):
        if not line.strip(): continue
        def p(m):
            global bad; bad += 1; print(f"{path}:{i}: {m}")
        try: r = json.loads(line)
        except Exception as e: p(f"bad json {e}"); continue
        n += 1; f += r.get("depth") == "full"
        miss = [k for k in BASE + (FULL if r.get("depth") == "full" else []) if not str(r.get(k, "")).strip()]
        if miss: p(f"{r.get('key')}: empty {miss}")
        if r.get("type") not in TYPES: p(f"type {r.get('type')}")
        if r.get("depth") not in ("full", "screen"): p(f"depth {r.get('depth')}")
        k = key_for(r.get("url", ""))
        if r.get("key") != k: p(f"key {r.get('key')} should be {k}")
        if (path, k) in seen: p(f"duplicate {k}")
        seen[path, k] = 1
        c = CACHE / f"{k}.txt"
        if not c.exists(): p(f"{k}: not in cache, run fetch.py {r.get('url')}"); continue
        text = norm(c.read_text())
        for q in [r.get("quote", "")] + r.get("more_quotes", []):
            q = q["quote"] if isinstance(q, dict) else q
            for part in re.split(r"\s*(?:\.\.\.|…|\[\.\.\.\])\s*", q):
                if norm(part) and norm(part) not in text: p(f"{k}: quote not found: {part[:90]}")
        if len(norm(r.get("quote", ""))) < 25: p(f"{k}: quote too short")
print(f"{n} records, {f} full, {bad} problems"); sys.exit(bool(bad))
