# 可上國道的入口：平面道路節點 → 匝道／都會快速道路 → 國道主線
import sys,pickle; sys.path.insert(0,'/home/claude/work/scripts')
from net import *
CE,WE=edges(); CTL={'motorway','motorway_link','trunk','trunk_link'}
out_=collections.defaultdict(list); mot={}; surf=collections.defaultdict(set)
for u,v,L,tm,k in CE:
    h=TG[W[k][0]]['highway']
    if h in CTL: out_[u].append((v,L,k))
    else: surf[u].add(k); surf[v].add(k)
    if h=='motorway': mot[u]=k; mot.setdefault(v,k)
R=[]
for u in list(out_):
    if u not in surf: continue
    import heapq
    q=[(0,u,())]; seen=set(); hit=None
    while q:
        d,x,ks=heapq.heappop(q)
        if x in seen: continue
        seen.add(x)
        if x in mot and x!=u: hit=(d,x,ks); break
        if x!=u and x in surf and any(TG[W[k][0]]['highway'] in('primary','secondary','tertiary','residential','unclassified') for k in surf[x]): continue
        for v,L,k in out_.get(x,()): heapq.heappush(q,(d+L,v,ks+(k,)))
    if not hit or hit[0]>4200: continue
    nm=collections.Counter(TG[W[k][0]].get('name','') for k in surf[u]); ln=list(dict.fromkeys(TG[W[k][0]].get('name') for k in hit[2] if TG[W[k][0]].get('name'))); m=TG[W[mot[hit[1]]][0]]
    lo,la=T_tm2ll(X[u],Y[u]); R.append(dict(node=u,la=round(la,5),lo=round(lo,5),st=[k for k,_ in nm.most_common() if k][:2],via=ln[:4],ref=m.get('ref'),d=round(hit[0]),end=hit[1]))
R.sort(key=lambda r:(-r['la']))
if __name__=='__main__':
    for r in R: print(r)
    pickle.dump(R,open('/home/claude/work/out/ramps.pkl','wb'))
