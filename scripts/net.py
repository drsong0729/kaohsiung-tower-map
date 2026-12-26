# 讀路網，建立步行圖與行車圖
import json,math,collections,pickle,sys; sys.path.insert(0,'/home/claude/work/scripts')
import numpy as np
from geo_common import *
t,n,w=open('/home/claude/work/raw/web/roads.txt',encoding='utf-8').read().split('\n@@\n')
TG=[json.loads(x) for x in t.split('\n')]
a=np.array([[int(v) for v in s.split(',')] for s in n.split(';')],dtype=np.int64).cumsum(0)/1e6
X,Y=T_ll2tm(a[:,1],a[:,0]); X=np.array(X); Y=np.array(Y); NN=len(X)
W=[]
for l in w.split('\n'):
    i,r=l.split('|'); W.append((int(i),np.cumsum([int(v) for v in r.split(',')])))
MOTOR={'motorway':85,'motorway_link':42,'trunk':45,'trunk_link':32,'primary':30,'primary_link':24,'secondary':27,'secondary_link':22,'tertiary':24,'tertiary_link':20,'unclassified':19,'residential':17,'living_street':12,'service':10,'road':17}
NOW={'motorway','motorway_link','trunk_link'}
def car(t):
    h=t['highway']
    if h not in MOTOR or t.get('area')=='yes' or 'indoor' in t: return 0
    for k in('motorcar','motor_vehicle','vehicle','access'):
        if k in t: 
            if t[k] in('no','private','agricultural','forestry','delivery','emergency','permit','customers;no') : return 0
            break
    v=MOTOR[h]
    if h in('motorway','trunk') and t.get('maxspeed','').isdigit(): v=min(v,int(t['maxspeed'])*.9)
    return v
def walk(t):
    h=t['highway']
    if t.get('foot') in('no','private','use_sidepath') : return False
    if h in NOW: return t.get('foot') in('yes','designated')
    if h=='trunk' and t.get('foot') not in('yes','designated') and t.get('sidewalk') in(None,'no'): return False
    if t.get('access') in('no','private') and t.get('foot') not in('yes','designated','permissive'): return False
    if h=='cycleway' and t.get('foot') not in('yes','designated',None): return False
    return True
def ow(t):
    o=t.get('oneway')
    if o in('-1','reverse'): return -1
    if o in('yes','true','1') or t['highway'] in('motorway','motorway_link') and o!='no' or t.get('junction') in('roundabout','circular'): return 1
    return 0
def edges():
    CE=[];WE=[]                       # (u,v,len,time,way) 有向 ; (u,v,len,way) 無向
    for k,(i,r) in enumerate(W):
        t=TG[i]; v=car(t); wk=walk(t); o=ow(t)
        for p,q in zip(r[:-1].tolist(),r[1:].tolist()):
            if p==q: continue
            L=math.hypot(X[p]-X[q],Y[p]-Y[q])
            if v:
                if o>=0: CE.append((p,q,L,L/(v/3.6),k))
                if o<=0: CE.append((q,p,L,L/(v/3.6),k))
            if wk: WE.append((p,q,L,k))
    return CE,WE
if __name__=='__main__':
    CE,WE=edges(); print('nodes',NN,'car edges',len(CE),'walk edges',len(WE))
    # 上國道入口：一般道路節點 → motorway_link（單向）→ 能走到 motorway
    link=collections.defaultdict(list); mot=set(); surf=collections.defaultdict(set)
    for u,v,L,tm,k in CE:
        h=TG[W[k][0]]['highway']
        if h=='motorway_link': link[u].append((v,k))
        elif h=='motorway': mot.add(u); mot.add(v)
        else: surf[u].add(k); surf[v].add(k)
    out=[]
    for u in link:
        if u not in surf: continue
        st=[(u,0)]; seen={u}; hit=None; ks=[]; ln=0
        dist={u:0}
        while st and hit is None:
            x,d=st.pop(0)
            for v,k in link.get(x,()):
                if v in seen: continue
                seen.add(v); ks.append(k)
                if v in mot: hit=v; break
                if v in surf and v!=u and not link.get(v): continue
                st.append((v,0))
        if hit is None: continue
        nm=collections.Counter(TG[W[k][0]].get('name','') for k in surf[u]).most_common(); ds=[TG[W[k][0]].get(z) for k in ks for z in('destination','destination:ref','destination:street','name','ref') if TG[W[k][0]].get(z)]
        mt=[(TG[W[k][0]].get('name'),TG[W[k][0]].get('ref')) for x,y,L,tm,k in CE if x==hit and TG[W[k][0]]['highway']=='motorway'][:1]
        lo,la=T_tm2ll(X[u],Y[u]); out.append((round(la,5),round(lo,5),u,[a for a,_ in nm if a][:3],list(dict.fromkeys(ds))[:6],mt,round(math.hypot(X[u]-X[hit],Y[u]-Y[hit]))))
    for o in sorted(out): print(o)
