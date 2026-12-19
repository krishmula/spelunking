#!/usr/bin/env python3
"""Build refs.bib from the core sets: pool.bib entries plus extraction/*-extra.bib.

Usage: build_refs.py <paper_dir>. Fails if a core bibkey has no BibTeX entry.
"""
import csv, glob, os, re, sys

def entries(path):
    text = open(path, encoding="utf-8").read()
    return {m.group(1): b.strip() for b in re.split(r"\n(?=@)", text) if (m := re.match(r"@\w+\{([^,]+),", b.strip()))}

def main(d):
    bib = entries(os.path.join(d, "pool.bib"))
    for f in sorted(glob.glob(os.path.join(d, "extraction/*-extra.bib"))):
        bib.update(entries(f))
    keys, venue = {}, {}
    for f in sorted(glob.glob(os.path.join(d, "extraction/*-core.tsv"))):
        topic = os.path.basename(f).split("-")[0]
        for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
            keys.setdefault(r["bibkey"], []).append(topic)
            venue[r["bibkey"]] = r["published_venue"].strip()
    missing = [k for k in keys if k not in bib]
    if missing:
        sys.exit("no BibTeX for: " + ", ".join(missing))
    out = []
    for k in sorted(keys):
        e = bib[k].replace("\u03bb", "$\\lambda$")
        e = re.sub(r"\n\s*note = \{.*\},", "", e)  # venue comes from the core lists
        v = venue[k]
        eprint = re.search(r"eprint = \{([^}]+)\}", e)
        if (not v or v.lower() == "arxiv") and eprint:
            v = "arXiv preprint arXiv:" + eprint.group(1)
        vy = re.search(r"\s((?:19|20)\d{2})\b", v or "")
        if vy and not v.startswith("arXiv preprint"):
            # print the venue's year once, as the entry's year
            v = (v[:vy.start()] + v[vy.end():]).strip(" ,")
            e = re.sub(r"year = \{\d{4}\}", "year = {%s}" % vy.group(1), e, count=1)
        if v and "howpublished" not in e and "booktitle" not in e and "journal" not in e:
            v = re.sub(r"([&%#_$])", r"\\\1", v)
            e = e.rstrip().rstrip("}").rstrip() + f"\n  howpublished = {{{v}}},\n}}"
        out.append(e)
    open(os.path.join(d, "refs.bib"), "w", encoding="utf-8").write("\n\n".join(out) + "\n")
    dup = {k: t for k, t in keys.items() if len(t) > 1}
    print(len(keys), "entries; in two topics:", dup)

if __name__ == "__main__":
    main(sys.argv[1])
