import sys,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *
import numpy as np,math,subprocess,os,time,glob,json,hashlib
from concurrent.futures import ThreadPoolExecutor
D3=['左營區','鼓山區','三民區']; tw=towns()
A=transform(T_ll2tm,unary_union([tw[d] for d in D3])).buffer(40)
R=285; dx=R*math.sqrt(3); dy=R*1.5
x0,y0,x1,y1=A.bounds; cells=[]; j=0; y=y0-0
A2=transform(T_ll2tm,unary_union([tw[d] for d in D3])).buffer(60); x0b,y0b,x1b,y1b=A2.bounds
y=y0b
while y<y1b+dy:
    x=x0b+(dx/2 if j%2 else 0)
    while x<x1b+dx:
        if A2.intersects(Point(x,y).buffer(R)): cells.append((x,y))
        x+=dx
    y+=dy; j+=1
discs=[]
for i,c in enumerate(cells):
    d=json.load(open(f'/home/claude/work/raw/corp/{i:04d}.json')); discs.append((c[0],c[1],300 if len(d)<300 else max(x['distance'] for x in d)))
O='/home/claude/work/raw/corp2'; os.makedirs(O,exist_ok=True)
for f in glob.glob(O+'/*.meta'): discs.append(tuple(json.load(open(f))))
from shapely import contains_xy
gx,gy=np.meshgrid(np.arange(x0,x1,22),np.arange(y0,y1,22)); m=contains_xy(A,gx,gy); pts=np.c_[gx[m],gy[m]]
cov=np.zeros(len(pts),bool)
def add(d): 
    global cov
    cov|=((pts[:,0]-d[0])**2+(pts[:,1]-d[1])**2)<(d[2]-4)**2
for d in discs: add(d)
print('samples',len(pts),'uncovered',(~cov).sum(),flush=True)
def get(c):
    lon,lat=T_tm2ll(*c); k=hashlib.md5(f'{c[0]:.1f},{c[1]:.1f}'.encode()).hexdigest()[:12]
    u=f'https://api.nlsc.gov.tw/other/MarkBufferAnlys/bus/{lon:.6f}/{lat:.6f}/300'
    for a in range(4):
        r=subprocess.run(['curl','-sS','-m','90','-w','\n%{http_code}',u],capture_output=True); b=r.stdout.rsplit(b'\n',1)
        if len(b)==2 and b[1]==b'200':
            try:
                d=json.loads(b[0] or b'[]'); open(f'{O}/{k}.json','wb').write(b[0] or b'[]')
                rad=300 if len(d)<300 else max(30,max(x['distance'] for x in d)); q=(c[0],c[1],rad); json.dump(q,open(f'{O}/{k}.meta','w')); return q
            except Exception: pass
        time.sleep(1.5)
    return (c[0],c[1],25)
n=0; t0=time.time(); rng=np.random.default_rng(1)
while (~cov).sum() and n<1600 and time.time()-t0<float(sys.argv[1]):
    un=pts[~cov]; pick=[]
    # 取最需要的點：以未覆蓋群聚中心為主
    un=un[rng.permutation(len(un))]
    for p in un:
        if all((p[0]-q[0])**2+(p[1]-q[1])**2>170**2 for q in pick): pick.append(tuple(p))
        if len(pick)>=36: break
    # 移到局部未覆蓋質心
    pk=[]
    for p in pick:
        w=un[((un[:,0]-p[0])**2+(un[:,1]-p[1])**2)<90**2]; pk.append(tuple(w.mean(0)))
    with ThreadPoolExecutor(4) as ex: ds=list(ex.map(get,pk))
    for d in ds: add(d)
    n+=len(pk); print(n,'uncovered',(~cov).sum(),round(time.time()-t0),flush=True)
print('DONE',n,(~cov).sum())
