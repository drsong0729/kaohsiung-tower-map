import sys; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *
import math,subprocess,os,time
from concurrent.futures import ThreadPoolExecutor
D3=['左營區','鼓山區','三民區']; tw=towns()
area=unary_union([tw[d] for d in D3]); A=transform(T_ll2tm,area).buffer(60)
print('area km2',{d:round(transform(T_ll2tm,tw[d]).area/1e6,2) for d in D3}, 'bbox',area.bounds)
R=285; dx=R*math.sqrt(3); dy=R*1.5
x0,y0,x1,y1=A.bounds; cells=[]; j=0; y=y0
while y<y1+dy:
    x=x0+(dx/2 if j%2 else 0)
    while x<x1+dx:
        if A.intersects(Point(x,y).buffer(R)): cells.append((x,y))
        x+=dx
    y+=dy; j+=1
print('cells',len(cells)); os.makedirs('/home/claude/work/raw/corp',exist_ok=True)
def get(i):
    f=f'/home/claude/work/raw/corp/{i:04d}.json'
    if os.path.exists(f) and os.path.getsize(f)>1: return 0
    lon,lat=T_tm2ll(*cells[i]); u=f'https://api.nlsc.gov.tw/other/MarkBufferAnlys/bus/{lon:.6f}/{lat:.6f}/300'
    for a in range(4):
        r=subprocess.run(['curl','-sS','-m','90','-w','\n%{http_code}',u],capture_output=True); b=r.stdout.rsplit(b'\n',1)
        if len(b)==2 and b[1]==b'200':
            try: n=len(json.loads(b[0] or b'[]')); open(f,'wb').write(b[0] or b'[]'); return n
            except Exception: pass
        time.sleep(2)
    print('fail',i,b[-1][:60]); return -1
with ThreadPoolExecutor(3) as ex: ns=list(ex.map(get,range(len(cells))))
print('done',len(ns),'failed',sum(n<0 for n in ns),'rows',sum(max(0,n) for n in ns),'max',max(ns))
