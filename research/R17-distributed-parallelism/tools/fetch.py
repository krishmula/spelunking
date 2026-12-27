#!/usr/bin/env python3
"""Fetch sources to the page cache as page-marked text.
usage: fetch.py <arxiv id | url> ...   prints: key, pages, chars, path, first line"""
import html, re, subprocess, sys
from common import CACHE, get, key_for
for src in sys.argv[1:]:
    key = key_for(src); out = CACHE / f"{key}.txt"
    try:
        if not out.exists():
            arx = re.fullmatch(r"\d{4}\.\d{4,5}", key)
            data = get(f"https://export.arxiv.org/pdf/{key}" if arx else src, gap=1.5 if arx else 0.5)
            if data[:4] == b"%PDF":
                pdf = CACHE / f"{key}.pdf"; pdf.write_bytes(data)
                txt = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, check=True).stdout.decode("utf8", "replace")
                txt = "".join(f"\n=== PAGE {i+1} ===\n{p}" for i, p in enumerate(txt.split("\f")) if p.strip())
            else:
                txt = data.decode("utf8", "replace")
                if "<html" in txt[:3000].lower() or "<!doctype" in txt[:300].lower():
                    txt = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", txt)
                    txt = re.sub(r"(?i)<(br|/p|/div|/li|/h\d|/tr)[^>]*>", "\n", txt)
                    txt = re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt)))
                    txt = re.sub(r"\n\s*\n+", "\n", txt)
            out.write_text(f"SOURCE {src}\n{txt}")
        t = out.read_text(); print(key, t.count("=== PAGE"), len(t), out, " ".join(t.split("\n")[1:12])[:140], sep=" | ")
    except Exception as e: print(key, "FAILED", src, repr(e)[:200], sep=" | ")
