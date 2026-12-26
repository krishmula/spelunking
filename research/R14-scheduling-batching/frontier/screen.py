"""Run after retrieval.py in a fresh scratch directory. Writes discovery.tsv and abstract-screen.tsv in that directory."""
import json,re,glob
works={}
for f in sorted(glob.glob('oa[0-9]*')):
 for x in json.load(open(f))['results']:
  k=re.sub('[^a-z0-9]','',x['title'].lower())
  works.setdefault(k,x).setdefault('files',[]).append(f)
import csv,os
D=os.getcwd()
out=csv.writer(open(D+'/discovery.tsv','w'),delimiter='\t',lineterminator='\n')
out.writerow('key title authors date venue link retrieval_sets decision family in_set_references'.split())
ids={x['id']:'D'+str(i) for i,x in enumerate(works.values())}
groups={'applications':'agentic|multi.turn|reasoning|workflow|multi.modal|multimodal|agent workload','priorities':'fair|priority|predict|deadline|length.aware|SLO|QoE|starvation|shortest','phase':'prefill|disaggregat|phase split','memory':'KV.?cache|prefix|preempt|offload|evict|memory.aware','fleet':'cluster|rout|load balanc|placement|multi.model|heterogen|elastic|multi.tenant|parallelism','energy':'energy|power|carbon','packing':'batch|mixed.prompt|chunk|speculative','measurement':'benchmark|characteriz|trace|workload|simulat|measurement|survey','control':'schedul|admission|queue|goodput|allocat|throughput|latency'}
for i,x in enumerate(works.values()):
 t=x['title'];g=[k for k,v in groups.items() if re.search(v,t,re.I)]
 ok=g and re.search('serving|inference|decoding|prefill|kv.?cache|LLM.s? workloads?',t,re.I) and not re.search('artifact for|dataset for|data and code|recommender|federated learning|fine.tuning|inference of |training of |job.shop|scheduling using LLM',t,re.I) and x['publication_date']<='2026-12-26'
 l=x['primary_location'] or {}
 out.writerow(['D'+str(i),t,', '.join(a['author']['display_name'] or '' for a in x['authorships']),x['publication_date'],(l.get('source') or {}).get('display_name'),x['doi'] or l.get('landing_page_url') or x['id'],','.join(x['files']),'retain' if ok else 'defer',','.join(g),','.join(ids[a] for a in x['referenced_works'] if a in ids)])
import requests,os,csv,time
D=os.getcwd()
ids={x['id'].split('/')[-1]:'D'+str(i) for i,x in enumerate(works.values())}
keys={r['key'] for r in csv.DictReader(open(D+'/discovery.tsv'),delimiter='\t') if r['decision']=='retain'}
sel=[i for i in ids if ids[i] in keys]
out=csv.writer(open(D+'/abstract-screen.tsv','w'),delimiter='\t',lineterminator='\n')
out.writerow(['key','openalex','abstract_words','matches','disposition'])
for n in range(0,len(sel),50):
 p='ab'+str(n)
 if not os.path.exists(p):
  r=requests.get('https://api.openalex.org/works',params={'filter':'openalex_id:'+'|'.join(sel[n:n+50]),'select':'id,abstract_inverted_index','per_page':50},timeout=35)
  if not r.ok:print(r.status_code,r.text[:180]);break
  open(p,'wb').write(r.content);time.sleep(.4)
 for x in json.load(open(p))['results']:
  a=x['abstract_inverted_index'] or {};s=' '.join(k for i,k in sorted((i,k) for k,v in a.items() for i in v))
  tags={k:len(re.findall(v,s,re.I)) for k,v in {'control':r'schedul|admission|queu|preempt|batching|routing|placement|load balanc|provision|replica|offload|disaggregat','inference':r'LLM|large language model|autoregressive','measurement':r'throughput|latency|SLO|goodput|tail|deadline|fairness|energy|cost|utilization','production':r'production|trace|real.world|deploy','limits':r'fail|degrad|limitation|bottleneck|trade.off|contrary'}.items()}
  out.writerow([ids[x['id'].split('/')[-1]],x['id'],len(s.split()),' '.join(k+'='+str(v) for k,v in tags.items() if v),'prioritize' if all(tags[k] for k in ['control','inference','measurement']) else 'no abstract' if not s else 'defer'])
