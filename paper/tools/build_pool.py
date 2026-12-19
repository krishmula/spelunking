#!/usr/bin/env python3
"""Build the source pool for the review paper from the R record ledgers.

Usage: build_pool.py <research_dir> <out_dir>
Writes pool.tsv (one row per unique paper or preprint) and pool.bib
(BibTeX for every arXiv source, taken from the arXiv API, not typed in).
"""
import csv, glob, os, re, sys, time, collections, unicodedata
import urllib.request, xml.etree.ElementTree as ET

TOPIC = {"R01": "kv", "R03": "kv", "R09": "gpu"}  # all other R records: spec
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"


def load(research):
    for f in sorted(glob.glob(os.path.join(research, "R*/ledger.tsv"))):
        r = os.path.basename(os.path.dirname(f))[:3]
        for x in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if (x.get("type") or "").strip().lower() in ("paper", "preprint"):
                x["R"] = r
                yield x


def arxiv_id(x):
    m = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", x.get("url") or "")
    return m.group(1) if m else None


def fetch(ids):
    out = {}
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        url = "https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(chunk)
        root = ET.fromstring(urllib.request.urlopen(url, timeout=60).read())
        for e in root.iter(ATOM + "entry"):
            aid = re.sub(r"v\d+$", "", e.findtext(ATOM + "id").rsplit("/abs/", 1)[-1])
            out[aid] = {
                "title": " ".join(e.findtext(ATOM + "title").split()),
                "authors": [a.findtext(ATOM + "name") for a in e.iter(ATOM + "author")],
                "year": e.findtext(ATOM + "published")[:4],
                "cat": e.find(ARXIV + "primary_category").get("term"),
                "journal": e.findtext(ARXIV + "journal_ref") or "",
            }
        time.sleep(3)
    return out


def bibkey(meta, used):
    last = unicodedata.normalize("NFKD", meta["authors"][0].split()[-1]).encode("ascii", "ignore").decode()
    word = next((w for w in re.findall(r"[A-Za-z]+", meta["title"]) if len(w) > 3), "x")
    base = re.sub(r"[^a-z0-9]", "", (last + meta["year"] + word).lower())
    key, n = base, 1
    while key in used:
        n += 1
        key = f"{base}{n}"
    used.add(key)
    return key


def tex(s):
    return s if "$" in s else re.sub(r"([&%#_])", r"\\\1", s)


def main(research, out):
    # A paper can appear once with an arXiv URL and once with a venue URL.
    # Merge rows that share an arXiv id or the first 40 letters of the title.
    rows_in, by_title = list(load(research)), {}
    for x in rows_in:
        t = re.sub(r"[^a-z0-9]", "", (x.get("title") or "").lower())[:40]
        if arxiv_id(x):
            by_title.setdefault(t, arxiv_id(x))
    groups = collections.OrderedDict()
    for x in rows_in:
        t = re.sub(r"[^a-z0-9]", "", (x.get("title") or "").lower())[:40]
        k = arxiv_id(x) or by_title.get(t) or "t:" + t
        groups.setdefault(k, []).append(x)
    meta = fetch([k for k in groups if not k.startswith("t:")])
    used, bib, rows = set(), [], []
    for k, v in groups.items():
        topics = "+".join(sorted({TOPIC.get(y["R"], "spec") for y in v}))
        refs = ";".join(f'{y["R"]}:{y["id"]}' for y in v)
        m = meta.get(k)
        if m:
            key = bibkey(m, used)
            note = f"  note = {{{tex(m['journal'])}}},\n" if m["journal"] else ""
            bib.append(
                f"@misc{{{key},\n  title = {{{{{tex(m['title'])}}}}},\n"
                f"  author = {{{' and '.join(m['authors'])}}},\n  year = {{{m['year']}}},\n"
                f"  eprint = {{{k}}},\n  archivePrefix = {{arXiv}},\n  primaryClass = {{{m['cat']}}},\n{note}}}\n")
            rows.append([key, topics, len({y["R"] for y in v}), m["year"], m["title"], v[0].get("venue", ""), "arxiv:" + k, refs, "arxiv-api"])
        else:
            rows.append(["", topics, len({y["R"] for y in v}), v[0].get("year", ""), v[0].get("title", ""), v[0].get("venue", ""), v[0].get("url", ""), refs, "UNCHECKED"])
    rows.sort(key=lambda r: (r[1], -r[2], r[3]))
    with open(os.path.join(out, "pool.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writerow(["bibkey", "topics", "r_records", "year", "title", "ledger_venue", "source", "ledger_rows", "bib_status"])
        w.writerows([[str(c).replace("\t", " ") for c in r] for r in rows])
    open(os.path.join(out, "pool.bib"), "w", encoding="utf-8").write("\n".join(bib))
    c = collections.Counter(r[8] for r in rows)
    print(len(rows), "unique sources;", dict(c))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
