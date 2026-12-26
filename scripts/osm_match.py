import sys,pickle,re,math,collections,glob; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import T_ll2tm
G,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb')); C=pickle.load(open('/home/claude/work/out/coords.pkl','rb'))
def tfl(g):
    c=collections.Counter(r['tf'] for r in g['recs'] if r.get('tf')); return c.most_common(1)[0][0] if c else None
TF={i:tfl(G[i]) for i in C}
O=[]
for f in sorted(glob.glob('/home/claude/work/raw/osm/*.txt')):
    for ln in open(f).read().replace('\n',';').split(';'):
        p=ln.strip().split('|')
        if len(p)<4 or not p[2].isdigit(): continue
        O.append((p[0].strip(),int(p[1]) if p[1].isdigit() else None,T_ll2tm(120+int(p[3])/1e5,22+int(p[2])/1e5)))
print('osm',len(O))
from shapely.geometry import Point
from shapely import STRtree
B=[g for k,g in pickle.load(open('/home/claude/work/out/unitsX.pkl','rb')) if k!='line']; F0=pickle.load(open('/home/claude/work/out/foot3.pkl','rb')); TB=STRtree(B)
F={i:{'poly':[g for _,g in F0.get(i,{}).get('p',[])] or [Point(c['xy'])],'comp':F0.get(i,{}).get('js',[])} for i,c in C.items()}
def comp(p):
    P=Point(p); best=None
    for j in TB.query(P.buffer(12)):
        d=B[j].distance(P)
        if d<=12 and (best is None or d<best[0]): best=(d,int(j))
    return best[1] if best else None
grid=collections.defaultdict(list)
for i,c in C.items():
    for k,a in c['pts']: grid[(int(a[0]//80),int(a[1]//80))].append((i,a,k))
def near(p,r):
    x,y=int(p[0]//80),int(p[1]//80); b={}
    for u in range(x-1,x+2):
        for v in range(y-1,y+2):
            for i,a,k in grid[(u,v)]:
                d=math.hypot(a[0]-p[0],a[1]-p[1])
                if d<=r and (i not in b or d<b[i]): b[i]=d
    return b
PO=pickle.load(open('/home/claude/work/out/police.pkl','rb'))
def fz(s): return re.sub(r'大樓|大廈|華廈|社區|[\s．・·]','',s).lower()
def sim(a,b):
    a,b=fz(a),fz(b); return a in b or b in a or len(set(a)&set(b))>=.5*min(len(set(a)),len(set(b)))
# 名稱→建物點群
cand=collections.defaultdict(lambda:collections.defaultdict(lambda:[999,0,None]))
for n,l,p in O:
    cj=comp(p)
    for i,d in near(p,95).items():
        if i in PO and not sim(n,PO[i]): continue
        t=TF[i]; s=d
        fd=min(Point(p).distance(q) for q in F[i]['poly']); same=cj is not None and cj in F[i]['comp']
        s=min(d,fd*2+8 if same else d+(12 if cj is not None else 0)); s-=40 if i in PO else 0
        if l and t: s+= -18 if abs(l-t)<=0 else (0 if abs(l-t)==1 else 45)
        q=cand[n][i]
        if s<q[0]: cand[n][i]=[s,d,l]
pairs=[(v[0],v[1],n,i,v[2]) for n,x in cand.items() for i,v in x.items() if v[0]<=48]
pairs.sort(key=lambda x:x[0])
nameOf={}; used=collections.Counter(); pts=collections.Counter(n for n,_,_ in O)
for s,d,n,i,l in pairs:
    if i in nameOf: continue
    if used[n]>=max(1,min(3,pts[n])): continue
    if used[n]>=1 and not(l and l==TF[i] and d<40): continue
    nameOf[i]=(n,round(s),round(d),l,TF[i]); used[n]+=1
print('matched groups',len(nameOf),'names used',len(used),'of',len(pts))
if __name__=='__main__':
    # 以既有名稱驗證
    seed={}
    for part in open('/home/claude/work/raw/seed.txt').read().split('\n'):
        if '::' not in part: continue
        d,rest=part.split('::',1)
        for x in rest.split(';'):
            if '|' in x: a,n=x.split('|',1); seed[(d.strip(),a.strip().rstrip('號'))]=n.strip()
    s2g={}
    for i in C:
        for b in G[i]['bases']:
            k=(b[0],f'{b[1]}{b[2]}')
            if k in seed: s2g[i]=seed[k]
    both=[(i,s2g[i],nameOf[i]) for i in s2g if i in nameOf]; print('seed groups',len(s2g),'both',len(both))
    print([ (a,b[0],b[1:]) for _,a,b in both])
    un=[n for n in pts if n not in used]; print('未配對',len(un),un[:80])
    pickle.dump(nameOf,open('/home/claude/work/out/osm_names.pkl','wb'))
