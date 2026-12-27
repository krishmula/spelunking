#!/usr/bin/env python3
"""Desk arithmetic behind the pass 1 kills of C10 and C18. A calculation on synthetic routes, not an experiment."""
import random
# C18: crossover tokens per GPU where pulling all remote expert weights equals exchanging tokens: (E/k) * 3*d_ff*b_w / b_a
for n,E,k,dff,bw,ba in[("DeepSeek-V3 FP8",256,8,2048,1,3),("DeepSeek-V3 FP4",256,8,2048,.5,3),("Qwen3-235B FP8",128,8,1536,1,3),("Qwen3-30B FP8",128,8,768,1,3),("Mixtral-8x22B FP8",8,2,16384,1,3)]:
    print("C18",n,"crossover tokens per GPU",round(E/k*3*dff*bw/ba))
# C10: greedily pick M of C equal-value draft tokens by total distinct experts, or by busiest-rank distinct experts summed over layers.
def picks(E,k,L,G,trials,a=.8,C=24,M=8):
    r=random.Random(0); out=[]
    for _ in range(trials):
        lay=[]
        for _ in range(L):
            w=[(i+1)**-a for i in range(E)]; r.shuffle(w); load=[0]*G; cnt=[0]*G; rank=[0]*E
            for i in sorted(range(E),key=lambda i:-w[i]):
                g=min((g for g in range(G) if cnt[g]<E//G),key=lambda g:load[g]); rank[i]=g; load[g]+=w[i]; cnt[g]+=1
            lay.append((rank,[set(sorted(range(E),key=lambda i:-(r.random()**(1/w[i])))[:k]) for _ in range(C)]))
        def busiest(s,rank):
            b=[0]*G
            for e in s: b[rank[e]]+=1
            return max(b)
        def total(mode):
            cur=[set()]*L; left=set(range(C))
            for _ in range(M):
                c=min(left,key=lambda c:sum(len(s|rt[c]) if mode=="count" else busiest(s|rt[c],rank) for s,(rank,rt) in zip(cur,lay)))
                left.discard(c); cur=[s|rt[c] for s,(_,rt) in zip(cur,lay)]
            return sum(busiest(s,rank) for s,(rank,_) in zip(cur,lay))
        out.append(1-total("rank")/total("count"))
    return 100*sum(out)/len(out)
for n,E,L in[("DeepSeek-V3",256,58),("Qwen3",128,48)]:
    for G in(4,8,16): print(f"C10 {n} EP{G}: perfect-route saving in busiest-rank expert reads {picks(E,8,L,G,10):.1f}%")
print(f"C10 one layer only, EP8: {picks(256,8,1,8,100):.1f}%")
# C01: KV room and stranding for a 32B dense model in BF16 on four 96 GB GPUs, 0.9 memory use, 3 GB set aside per GPU
kv=2*64*8*128*2; w=32.8e9*2; one=(.9*96e9-w-3e9)/kv; tp4=(4*.9*96e9-w-12e9)/kv
print(f"C01 KV tokens: one replica {one/1e3:.0f}k, TP4 {tp4/1e3:.0f}k, TP4 over four replicas {tp4/(4*one):.2f}x")
for l in(2e3,8e3,16e3): print(f"C01 {l/1e3:.0f}k-token requests: {one/l:.1f} per replica, stranded at most {100*3*l/(4*one):.1f}% of KV room")
# C02: free switching between two layouts, each s times faster in its own regime. m is the slower regime's share, of work or of time
s=1.5
for m in(.5,.3,.25): print(f"C02 minority share {m}: +{100*(s-1)*m:.1f}% throughput if share of work, +{100*(1/(1-m*(1-1/s))-1):.1f}% if share of time")
print(f"Relative gain is under 5% once the rival is above {100/1.05:.1f}% attainment; under 5 points once it is above 95%")
