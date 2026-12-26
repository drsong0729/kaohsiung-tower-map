import sys,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/claude/work/scripts')
from tiles import *; from doorocr import labels
import pickle,re,collections,json,urllib.parse as up,numpy as np,math
from concurrent.futures import ThreadPoolExecutor
import geocode as G
P=G.load(); groups,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb'))
D3={'左營區':'E03','鼓山區':'E02','三民區':'E05'}
KX=111320*math.cos(math.radians(22.66)); KY=110750
dist=lambda a,b:math.hypot((a[0]-b[0])*KX,(a[1]-b[1])*KY)
cf='/home/claude/work/raw/roadcross.json'; RC=json.load(open(cf)) if os.path.exists(cf) else {}
def rc(d,s):
    k=d+s
    if k not in RC:
        t=subprocess.run(['curl','-sS','-m','60',f'https://api.nlsc.gov.tw/idc/ListRoadCross/E/{D3[d]}/{up.quote(s)}'],capture_output=True,text=True).stdout
        RC[k]=[[n,float(x),float(y)] for n,x,y in re.findall(r'<name>(.*?)</name>\s*<x>([\d.]+)</x>\s*<y>([\d.]+)</y>',t)]
    return RC[k]
st=lambda s:re.sub(r'^[^\d路街道巷]{1,3}里(?=.*[路街道])','',s)
known={ (k[0],k[1]) for k in P}
def fix(b):
    s=b[1]
    if (b[0],s) not in known and re.match(r'^[^\d路街道巷]{1,3}里.+[路街道]',s): s=st(s)
    return (b[0],s,b[2])
todo=[g for g in groups if g['d'] in D3 and not any(fix(b) in P for b in g['bases'])]
print('todo',len(todo))
ss={(b[0],fix(b)[1]) for g in todo for b in g['bases'][:12]}
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda q:rc(*q),[q for q in ss if q[0]+q[1] not in RC]))
json.dump(RC,open(cf,'w'),ensure_ascii=False); print('streets',len(ss),'no cross',sum(not RC[a+b] for a,b in ss))
byS=collections.defaultdict(list)
for (d,s,n),xy in P.items(): byS[(d,s)].append((n,xy))
def axis(d,s):
    pts=[(x,y) for _,x,y in RC.get(d+s,[])]
    pts+= [xy for _,xy in byS.get((d,s),[])]
    m=re.match(r'^(.*?[路街道])(\d+巷)?',s)
    return pts
def seg(p,a,b):
    ax,ay=(b[0]-a[0])*KX,(b[1]-a[1])*KY; px,py=(p[0]-a[0])*KX,(p[1]-a[1])*KY; L=ax*ax+ay*ay
    t=0 if L==0 else max(0,min(1,(px*ax+py*ay)/L)); return math.hypot(px-t*ax,py-t*ay)
def poly(pts):
    if len(pts)<2: return pts
    a=np.array(pts); c=a.mean(0); q=(a-c)*[KX,KY]; u=np.linalg.svd(q,full_matrices=False)[2][0]; return [tuple(x) for x in a[np.argsort(q@u)]]
def road_d(p,pl):
    if not pl: return 9e9
    if len(pl)==1: return dist(p,pl[0])
    return min(seg(p,pl[i],pl[i+1]) for i in range(len(pl)-1))
Z=19
def need(g):
    """回傳需要的圖磚集合"""
    T=set()
    for b in g['bases'][:6]:
        d,s,n=fix(b); nb=sorted((abs(m-n),xy) for m,xy in byS.get((d,s),[]))
        if nb and nb[0][0]<=40: cs=[xy for _,xy in nb[:2]]; rad=130
        else:
            pl=poly([(x,y) for _,x,y in RC.get(d+s,[])])
            if not pl:
                m=re.match(r'^(.*?[路街道])(\d+)巷',s)
                if m:
                    mm=sorted((abs(k-int(m.group(2))),xy) for k,xy in byS.get((d,m.group(1)),[])); cs=[xy for _,xy in mm[:2]]; rad=160
                else: cs=[];rad=0
            else:
                cs=[]; 
                for i in range(len(pl)-1):
                    L=dist(pl[i],pl[i+1]); k=max(1,int(L//90))
                    for j in range(k+1): cs.append((pl[i][0]+(pl[i+1][0]-pl[i][0])*j/k,pl[i][1]+(pl[i+1][1]-pl[i][1])*j/k))
                if len(pl)==1: cs=pl
                rad=80
        for c in cs:
            x0,y0=ll2t(c[0]-rad/KX,c[1]+rad/KY,Z); x1,y1=ll2t(c[0]+rad/KX,c[1]-rad/KY,Z)
            T|={(x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)}
    return T
N=[need(g) for g in todo]; allT=set().union(*N); print('tiles',len(allT)); t=time.time()
print(fetch('EMAP98',Z,sorted(allT),5),round(time.time()-t))
# 以 12x12 區塊解碼（含 1 格重疊）
blk=collections.defaultdict(set)
for x,y in allT: blk[(x//12,y//12)].add((x,y))
LAB={}
for (bx,by) in blk:
    for n,s,lo,la in labels(bx*12-1,by*12-1,bx*12+12,by*12+12): LAB[(n,s,round(lo,6),round(la,6))]=1
LAB=list(LAB); print('labels',len(LAB))
byn=collections.defaultdict(list)
for n,s,lo,la in LAB: byn[n].append((lo,la))
out={}; bad=[]
for g in todo:
    cand={}
    for b in g['bases']:
        d,s,n=fix(b); pl=poly([(x,y) for _,x,y in RC.get(d+s,[])]); nb=[xy for m,xy in byS.get((d,s),[])]
        c=[]
        for p in byn.get(n,[]):
            r=road_d(p,pl) if pl else 9e9
            if nb: r=min(r,min(dist(p,q) for q in nb))
            if r<62: c.append((r,p))
        if c: cand[b]=c
    if not cand: bad.append(g); continue
    best=None
    for b,c in cand.items():
        for r,p in c:
            sc=sum(any(dist(p,q)<95 for _,q in cc) for bb,cc in cand.items() if bb!=b)
            # 同街鄰號加分
            k=(sc,-r)
            if best is None or k>best[0]: best=(k,p,b)
    pts=[min((dist(best[1],q),q) for _,q in cc) for cc in cand.values()]; pts=[q for dd,q in pts if dd<95]
    out[g['bases'][0]]=(float(np.median([q[0] for q in pts])),float(np.median([q[1] for q in pts])),len(pts),len(g['bases']),round(-best[0][1]))
print('found',len(out),'bad',len(bad),[f"{b['bases'][0][0]}{b['bases'][0][1]}{b['bases'][0][2]}" for b in bad])
pickle.dump(out,open('/home/claude/work/out/geo2.pkl','wb'))
