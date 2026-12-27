"""Approximate keyword tallies over the deep-read matrix. Text matches, not hand labels."""
import csv,re
r=list(csv.DictReader(open('../matrix.tsv'),delimiter='\t')); n=len(r)
def c(name,cols,pat):
    m=[x['id'] for x in r if re.search(pat,' '.join(x[k] for k in cols),re.I)]
    print(f'{name}\t{len(m)}\t{len(m)/n:.0%}')
print('all',n)
W=['workload','claims','hardware']
c('NVLink named',['interconnect','hardware'],r'nvlink|nvswitch|nvl72|nvs?hm')
c('PCIe named',['interconnect','hardware'],r'pcie')
c('Ethernet, RoCE, IB, EFA, RDMA named',['interconnect','hardware'],r'ethernet|roce|infiniband|\bIB\b|EFA|rdma|gbps')
c('production or public trace',['workload'],r'trace|azure|burstgpt|mooncake|servegen|production')
c('simulation in sim_vs_real',['sim_vs_real'],r'simulat|model(l)?ed|analytic|projection|emulat')
c('MoE model',['models'],r'moe|mixtral|deepseek|qwen3-\d+B-A|235b|gpt-oss|maverick|scout|minimax|glm|kimi')
c('hybrid or SSM model',['models'],r'mamba|nemotron-h|qwen3\.[5-9]|qwen4|kda|hybrid|jamba|zamba|glm-5\.3')
c('tail metric',['metrics'],r'p9\d|tail|slo|goodput')
c('energy or cost metric',['metrics'],r'energy|joule|power|cost|\$')
c('no stated author limit',['author_limits'],r'^\s*(not stated|none)')
