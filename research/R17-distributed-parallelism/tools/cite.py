"""Replace {key,key} citations with [L..] ids in place. Keys: arXiv id, alias, or L id."""
import json,re,sys
ids=json.load(open('../frontier/ids.json')); al=json.load(open('aliases.json')); known=set(ids.values())
def one(k):
    k=k.strip()
    if k in known: return k
    k=al.get(k,k)
    if k in ids: return ids[k]
    if k in known: return k
    hit=[v for a,v in ids.items() if a.startswith(k)]
    if len(hit)==1: return hit[0]
    bad.append(k); return '??'+k
for f in sys.argv[1:]:
    bad=[]; s=open(f).read()
    s2=re.sub(r'\{([^{}\n]+)\}',lambda m:''.join('[%s]'%one(k) for k in m[1].split(',')),s)
    if bad: print(f,'UNKNOWN',sorted(set(bad))); continue
    open(f,'w').write(s2); print(f,'ok',len(re.findall(r'\[L\d+\]',s2)))
