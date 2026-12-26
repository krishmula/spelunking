"""Read-only structural audit. Run from any folder with Python 3."""
import csv
import re
from pathlib import Path
root = Path(__file__).resolve().parents[1]

def read(name):
    with (root / name).open() as source:
        data = list(csv.reader(source, delimiter="\t", quoting=csv.QUOTE_MINIMAL if name == "discovery.tsv" else csv.QUOTE_NONE))
    assert all(len(r) == len(data[0]) for r in data), name
    assert len(set(r[0] for r in data)) == len(data), name
    return {r[0]:dict(zip(data[0], r)) for r in data[1:]}

ledger = read("ledger.tsv")
assert len(set(x["url"] for x in ledger.values())) == len(ledger)
papers = read("catalog.tsv")
assert set(papers) == {i for i,x in ledger.items() if x["type"] in ("paper","preprint")}
assert len(set(re.sub(r"\W", "",x["title"].lower()) for x in papers.values())) == len(papers)
assert set(read("matrix.tsv")) == set(papers)
reviews = read("limitations.tsv")
assert set(reviews) == {i for i,x in papers.items() if x["depth"] == "targeted full text"}
discovery = read("discovery.tsv")
screen = read("abstract-screen.tsv")
assert set(screen) == {i for i,x in discovery.items() if x["decision"] == "retain"}
for row in discovery.values():
    assert set(row["in_set_references"].split(",")) - {""} <= set(discovery)
for f in root.rglob("*.md"):
    s = f.read_text()
    for i in re.findall(r"\bL\d+\b", s):
        assert i in ledger or (f.name == "coverage.md" and i in {"L316","L319","L320","L38"}), (f, i)
    for link in re.findall(r"\]\(([^)]+)\)", s):
        if "://" not in link and not link.startswith("#"):
            assert (f.parent / link.split("#")[0]).exists(), (f,link)
print(len(ledger), "sources,",len(papers),"works,",len(reviews),"targeted reviews,",len(discovery),"discovery titles,",len(screen),"retained")
