# 建物單元 → 建案（官方門牌歸戶），產出 foot3.pkl：每個建案的多邊形、樓高比例、門牌數、里鄰
import sys,pickle,collections,math,re,statistics as st; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from shapely import STRtree
from shapely.geometry import MultiPoint
U=pickle.load(open('/home/claude/work/out/unitsX.pkl','rb')); P,VL=pickle.load(open('/home/claude/work/out/doors.pkl','rb')); G,_=pickle.load(open('/home/claude/work/out/groups.pkl','rb')); C=pickle.load(open('/home/claude/work/out/coords.pkl','rb'))
D3=('左營區','鼓山區','三民區'); tfm=lambda g:(collections.Counter(r['tf'] for r in g['recs'] if r['tf']).most_common(1) or [(0,0)])[0][0]; FL={i:tfm(g) for i,g in enumerate(G)}
UL=[g for k,g in U if k=='line']; U=[u for u in U if u[0]!='line']; poly=[g for _,g in U]; T=STRtree(poly); K=list(P); V=[P[k] for k in K]; pts=[Point(v[0],v[1]) for v in V]
own={}                                   # 門牌 → 建案
for i,g in enumerate(G):
    if g['d'] in D3:
        for b in g['bases']: own.setdefault(tuple(b),i)
# 門牌 → 建物
du=[-1]*len(K); a,b=T.query(pts,predicate='intersects')
for i,j in zip(a,b):
    if du[i]<0 or poly[j].area<poly[du[i]].area: du[i]=int(j)
rest=[i for i in range(len(K)) if du[i]<0]
for i in rest:
    c=[(poly[int(j)].distance(pts[i]),int(j)) for j in T.query(pts[i].buffer(4))]; c=[x for x in c if x[0]<=4]
    if c: du[i]=min(c)[1]
print('doors in units',sum(x>=0 for x in du),'/',len(du))
inU=collections.defaultdict(list)
for i,j in enumerate(du):
    if j>=0: inU[j].append(i)
dg=collections.defaultdict(list)
for i,k in enumerate(K):
    if k[:3] in own: dg[own[k[:3]]].append(i)
votes=collections.defaultdict(collections.Counter)  # 建物 → 各建案門牌數
for g,ds in dg.items():
    for i in ds:
        if du[i]>=0: votes[du[i]][g]+=V[i][4]
claim={j:c.most_common(1)[0][0] for j,c in votes.items()}; multi={j:c for j,c in votes.items() if len(c)>1}
print('units claimed',len(claim),'shared by several projects',len(multi))
mf=lambda j:max([V[i][6] for i in inU.get(j,[])]+[0])
A=collections.defaultdict(set); why=collections.Counter()
for j,g in claim.items(): A[g].add(j)
for j,c in multi.items():
    for g in c:
        if c[g]>=.25*sum(c.values()): A[g].add(j)
# 門牌在建物外：取最近、沒有別人門牌的建物（還沒有建物的建案優先）
for g,ds in sorted(dg.items(),key=lambda x:bool(A[x[0]])):
    f=FL.get(g,0)
    for i in ds:
        if du[i]>=0: continue
        best=None; R=18 if A[g] else 20
        for j in T.query(pts[i].buffer(R)):
            j=int(j); d=poly[j].distance(pts[i])
            if d>R or poly[j].area<90 or j in claim and claim[j]!=g: continue
            if any(V[q][6]>=6 or V[q][5] and poly[j].area<140 for q in inU.get(j,[]) if own.get(K[q][:3])!=g): continue
            s=d-min(8,poly[j].area/250)
            if best is None or s<best[0]: best=(s,j)
        if best: 
            j=best[1]
            if j not in A[g]: A[g].add(j); claim[j]=g; why['outside']+=1
            inU[j].append(i); du[i]=j
# 同社區、同街（巷）且樓高相符，但沒有成交過的棟
nearD=collections.defaultdict(list)
for i,k in enumerate(K):
    if V[i][6]>=7 and k[:3] not in own: nearD[(k[0],k[1])].append(i)
for g,ds in dg.items():
    f=FL.get(g,0)
    if f<7 or not A[g]: continue
    z=MultiPoint([pts[i] for i in ds]).convex_hull.buffer(28)
    for s in {(K[i][0],K[i][1]) for i in ds}:
        for i in nearD.get(s,[]):
            j=du[i]
            if j<0 or j in claim or abs(V[i][6]-f)>2 or not z.contains(pts[i]): continue
            ln={V[q][3] for q in ds}|{0}
            if V[i][3] in ln and V[i][2] in {V[q][2] for q in ds}: A[g].add(j); claim[j]=g; why['sibling']+=1
# 夾在自己兩棟之間、沒有任何門牌的小棟
for g,js in list(A.items()):
    if not js: continue
    cand=collections.Counter()
    for j in js:
        for k in T.query(poly[j].buffer(.9)):
            k=int(k)
            if k in js or k in claim or inU.get(k): continue
            if poly[k].buffer(.9).intersection(poly[j]).area>2.2: cand[k]+=1
    for k,n in cand.items():
        if n>=2 and poly[k].area<500: A[g].add(k); claim[k]=g; why['gap']+=1
print(why)
from shapely import voronoi_polygons
TL=STRtree(UL); la,lb=TL.query(pts,predicate='intersects'); lin=dict(zip(la.tolist(),lb.tolist())); base_n=len(poly)
for g,ds in dg.items():
    if A[g]: continue
    js={lin[i] for i in ds if i in lin}
    if not js or not any(V[i][6]>=3 for i in ds if i in lin): continue
    m={}
    for x in js: m[x]=len(poly); poly.append(UL[x]); A[g].add(m[x]); claim[m[x]]=g
    for i in ds:
        if i in lin: du[i]=m[lin[i]]; inU[m[lin[i]]].append(i)
    why['line']+=1
part={}                                  # (建物, 建案) → 切開後的多邊形
def split(j,gs):
    own_={g:[pts[i] for i in dg[g] if du[i]==j] for g in gs}; own_={g:v for g,v in own_.items() if v}
    if len(own_)<2: return
    al=[(p,g) for g,v in own_.items() for p in v]; vd=voronoi_polygons(MultiPoint([p for p,_ in al]),extend_to=poly[j].envelope.buffer(20)); cells=collections.defaultdict(list)
    for c in vd.geoms:
        g=min(((c.distance(p),k) for k,(p,_) in enumerate(al)))[1]; cells[al[g][1]].append(c)
    for g,cs in cells.items():
        m=unary_union(cs).buffer(.05).intersection(poly[j]); m=max(getattr(m,'geoms',[m]),key=lambda x:x.area)
        if m.area>20: part[(j,g)]=m
sh_=collections.defaultdict(list)
for g,js in A.items():
    for j in js: sh_[j].append(g)
for g in dg:                              # 沒有分到建物、但門牌在共用建物內
    if not A[g]:
        for j in {du[i] for i in dg[g] if du[i]>=0}: A[g].add(j); sh_[j].append(g); why['few']+=1
for j,gs in sh_.items():
    if len(gs)>1: split(j,gs); why['split']+=1
print(why)
def hull(ds,f):                           # 圖資尚未繪出：以門牌點群推估量體
    P0=[pts[i] for i in ds]; n=len(P0); c=list(range(n))
    def r(x):
        while c[x]!=x: x=c[x]
        return x
    for a in range(n):
        for b in range(a):
            if P0[a].distance(P0[b])<15: c[r(a)]=r(b)
    cl=collections.defaultdict(list)
    for a in range(n): cl[r(a)].append(P0[a])
    o=[]; near_=[poly[int(k)] for k in T.query(MultiPoint(P0).buffer(30))]; big_=max(near_,key=lambda g:g.area) if near_ else None; ang=0
    if big_ is not None:
        e=list(big_.minimum_rotated_rectangle.exterior.coords); ang=math.degrees(math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]))
    from shapely.affinity import rotate
    for v in cl.values():
        m=MultiPoint(v); w=rotate(m,-ang,origin=(0,0)); x0,y0,x1,y1=w.bounds; k=8.5 if len(v)>1 else 11
        g=rotate(Polygon([(x0-k,y0-k),(x1+k,y0-k),(x1+k,y1+k),(x0-k,y1+k)]),ang,origin=(0,0))
        o.append(g)
    g=unary_union(o)
    for z in near_: g=g.difference(z.buffer(1.2,join_style=2))
    g=g.buffer(-1.6,join_style=2).buffer(1.6,join_style=2); return [x for x in getattr(g,'geoms',[g]) if x.geom_type=='Polygon' and x.area>70]
out={}; q=collections.Counter(); area=[]
from shapely.affinity import translate
for g in dg.keys()|C.keys():
    f=FL.get(g,0) or 1; js=sorted(A.get(g,())); ds=dg.get(g,[]); r={'js':js,'units':sum(V[i][4] for i in ds),'vl':collections.Counter((V[i][2],V[i][3]) for i in ds for _ in range(V[i][4])),'mf':max([V[i][6] for i in ds]+[0]),'n1':sum(V[i][5] for i in ds)}
    if ds: r['xy0']=(st.mean(V[i][0] for i in ds),st.mean(V[i][1] for i in ds))
    lv=collections.defaultdict(list); hi=[j for j in js if mf(j)>=.62*f or mf(j)>=10]; S_=lambda j:part.get((j,g),poly[j]); link=set(hi); grow=True
    while grow:                              # 與高樓相連、只有一樓門牌的區段屬於同一棟
        grow=False
        for j in js:
            if j not in link and mf(j)<2 and any(poly[j].distance(poly[h])<.9 for h in link) and poly[j].area<max(700,.8*sum(poly[h].area for h in hi)): link.add(j); grow=True
    for j in js:
        m=mf(j); s=1. if (m>=.62*f or f<=5) else (m+0.)/f if m>=2 else None
        if s is None:                    # 只有一樓門牌：緊貼高樓者視為裙樓店面，獨立者視為低樓
            s=1. if j in link or not hi else min(1,(4 if poly[j].area>500 else 3)/f)
        lv[round(s*20)/20 or .05].append(S_(j))
    P2=[]
    for s,gs in lv.items():
        m=unary_union([p.buffer(.32,join_style=2) for p in gs]).buffer(-.32,join_style=2)
        for p in getattr(m,'geoms',[m]):
            if p.geom_type!='Polygon' or p.area<12: continue
            ex=Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>20]).simplify(.35)
            if ex.geom_type=='Polygon' and ex.area>12: P2.append((round(s,2),ex))
    if not P2 and ds:
        P2=[(1.,x) for x in hull(ds,f)]; q['hull']+=bool(P2); r['est']=1
    if P2: r['p']=sorted(P2,key=lambda x:-x[1].area); r['a']=sum(p.area for _,p in P2); area.append(r['a']); q['ok']+=1
    else: q['none']+=1
    tw=[]; seen=set()
    for j in js:
        if j in seen: continue
        st_=[j]; comp=set()
        while st_:
            a_=st_.pop()
            if a_ in comp: continue
            comp.add(a_); st_+=[k for k in js if k not in comp and poly[k].distance(poly[a_])<.9]
        seen|=comp; di=[i for i in ds if du[i] in comp]; h_=[i for i in di if V[i][6]>=3]
        if h_: tw.append((sorted({K[i][1:3] for i in h_}),sum(V[i][7] for i in h_),max(V[i][6] for i in h_),len({K[i][:3] for i in h_}),sum(V[i][4] for i in di)))
    lo=[i for i in ds if V[i][6]>=3 and du[i] not in set(js)]
    if lo: tw.append((sorted({K[i][1:3] for i in lo}),sum(V[i][7] for i in lo),max(V[i][6] for i in lo),len({K[i][:3] for i in lo}),sum(V[i][4] for i in lo)))
    r['tw']=tw; out[g]=r
print(q,'area med',round(st.median(area)),'max',round(max(area)),'parts med',st.median(len(r['p']) for r in out.values() if 'p' in r))
pickle.dump(out,open('/home/claude/work/out/foot3.pkl','wb')); pickle.dump((claim,du),open('/home/claude/work/out/claim.pkl','wb'))
big=sorted(((r['a'],g) for g,r in out.items() if 'a' in r),reverse=True)[:14]; print([(round(a),g,G[g]['bases'][0][1:],FL.get(g),len(out[g]['p'])) for a,g in big])
print('none:',[(g,G[g]['bases'][0][1:],FL.get(g),out[g]['mf']) for g in out if 'p' not in out[g]][:40])
