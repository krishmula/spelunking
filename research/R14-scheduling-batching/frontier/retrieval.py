import requests,json,concurrent.futures as cf,os
def fetch(q):
 p='oa'+str(queries.index(q))
 if os.path.exists(p):return
 r=requests.get('https://api.openalex.org/works',params=dict(filter='title.search:'+q,per_page=200,select='id,doi,title,publication_date,authorships,primary_location,referenced_works,cited_by_count'),timeout=45)
 print(q,r.status_code,len(r.content),flush=True)
 if r.ok:open(p,'wb').write(r.content)
queries=['LLM serving','LLM inference scheduling','language model serving','LLM batching','LLM scheduling','disaggregated inference','LLM inference KV cache','LLM inference SLO','agentic serving','LLM inference output length','inference serving scheduling','LLM inference cluster','LLM inference energy','LLM inference workload','LLM inference prefill']
with cf.ThreadPoolExecutor(3) as t:list(t.map(fetch,queries))
