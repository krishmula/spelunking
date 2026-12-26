"""Join screened works to OpenAlex title discovery and count observed citation links."""
from pathlib import Path
from collections import Counter
import csv,re
root=Path(__file__).resolve().parents[1]
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def arxiv(s):
 m=re.search(r'arxiv[./](?:abs/|pdf/)?(?:org/(?:abs/|pdf/))?(\d{4}\.\d{4,5})',s.lower())
 return m[1] if m else None
with open(root/'discovery.tsv') as f: d=list(csv.DictReader(f,delimiter='\t'))
with open(root/'catalog.tsv') as f: c=list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
ref=Counter(k for x in d for k in x['in_set_references'].split(',') if k)
with open(root/'crosswalk.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['id','key','title','match','within_sample_citing_titles','within_sample_references'])
 for x in c:
  match=False
  for y in d:
   a=arxiv(x['url'])
   if (a and a==arxiv(y['link'])) or norm(x['title'])==norm(y['title']):
    match=True
    w.writerow([x['id'],y['key'],x['title'],'arXiv' if a and a==arxiv(y['link']) else 'title',ref[y['key']],y['in_set_references']])
  if not match:w.writerow([x['id'],'',x['title'],'no exact match','',''])
