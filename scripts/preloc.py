# 預售案定位：同地段鄰近地號 + 坐落街道門牌，並以已完工社區做留一驗證
import sys,pickle,re,collections,math,random; sys.path.insert(0,'/home/claude/work/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import geocode
from geo_common import T_ll2tm,T_tm2ll
from units import G,plots
C=pickle.load(open('/home/claude/work/out/coords.pkl','rb')); D3=('左營區','鼓山區','三民區')
E=geocode.load(); SP=collections.defaultdict(list)
for (d,s,n),p in E.items(): SP[(d,s)].append(T_ll2tm(*p))
for i,c in C.items():
    for k,a in c['pts']: SP[(k[0],k[1])].append(a)
SQ=collections.defaultdict(list)  # 官方門牌坐標，找路口用
for k,v in pickle.load(open('/home/claude/work/out/doors.pkl','rb'))[0].items(): SQ[(k[0],k[1])].append((v[0],v[1]))
L=collections.defaultdict(dict)
for i,c in C.items():
    for r in G[i]['recs']:
        for (d,seg,no) in r['lots']: L[(d,seg)].setdefault(no,(c['xy'],i))
def num(no): return int(no[:4]),int(no[4:])
def streets(d,s):
    s=re.sub(r'\s','',s or ''); out=[]
    names=sorted({k[1] for D_ in (SP,SQ) for k in D_ if k[0]==d},key=lambda n:(-len(n),n))
    for n in names:
        if len(n)>=3 and n in s and not any(n in o for o in out): out.append(n)
    return out[:4]
def locate(d,lots,road,skip=None):
    c=[]
    for (dd,seg,no) in lots:
        a=num(no)
        for q,(xy,i) in L.get((dd,seg),{}).items():
            if i==skip: continue
            b=num(q); diff=abs(a[0]-b[0])+(0 if a[1]==b[1] else .3); c.append((diff,xy))
    c.sort(key=lambda x:x[0]); est=None; q=9
    if c:
        t=c[:4]; t=[x for x in t if x[0]<=max(6,2.5*t[0][0]+3)]; w=[1/(.6+x[0])**1.5 for x in t]; est=(sum(x[1][0]*k for x,k in zip(t,w))/sum(w),sum(x[1][1]*k for x,k in zip(t,w))/sum(w)); q=t[0][0]
    ss=streets(d,road); pt=None
    if len(ss)>=2:  # 每兩條街的路口都算，取平均（基地夾在幾條街之間）
        J=[]
        for u in range(len(ss)):
            for v in range(u+1,len(ss)):
                A,B=[SQ.get((d,x)) or SP[(d,x)] for x in (ss[u],ss[v])]; best=None
                for a in A:
                    for b in B:
                        dd=math.hypot(a[0]-b[0],a[1]-b[1])
                        k=dd+(0.3*math.hypot((a[0]+b[0])/2-est[0],(a[1]+b[1])/2-est[1]) if est else 0)
                        if best is None or k<best[0]: best=(k,((a[0]+b[0])/2,(a[1]+b[1])/2),dd)
                if best and best[2]<140: J.append((best[2],best[1]))
        if J:
            J.sort(); near=[p for _,p in J if math.hypot(p[0]-J[0][1][0],p[1]-J[0][1][1])<450]
            pt=(sum(p[0] for p in near)/len(near),sum(p[1] for p in near)/len(near))
            if est and q<=2 and math.hypot(pt[0]-est[0],pt[1]-est[1])<250: pt=((pt[0]+est[0])/2,(pt[1]+est[1])/2)
    if pt and est and math.hypot(pt[0]-est[0],pt[1]-est[1])>900 and q<=20: pt=None
    if pt: return pt,'路口'
    if est and ss:
        a=min((a for s in ss for a in (SQ.get((d,s)) or SP[(d,s)])),key=lambda a:math.hypot(a[0]-est[0],a[1]-est[1]))
        dd=math.hypot(a[0]-est[0],a[1]-est[1])
        if dd<700: k=min(1,60/max(1,dd)) if q<=8 else 0; return (a[0]*(1-k*.5)+est[0]*k*.5,a[1]*(1-k*.5)+est[1]*k*.5),'鄰地'
    if est: return est,'鄰地'
    if ss: a=SQ.get((d,ss[0])) or SP[(d,ss[0])]; a=sorted(a); return a[len(a)//2],'路段'
    return None,''
if __name__=='__main__':
    random.seed(2); T=random.sample([i for i in C if C[i]['src']=='門牌'],260); er=[]
    for i in T:
        g=G[i]; lots={l for r in g['recs'] for l in r['lots']}; p,h=locate(g['d'],lots,g['bases'][0][1],skip=i)
        if p: er.append(math.hypot(p[0]-C[i]['xy'][0],p[1]-C[i]['xy'][1]))
    er.sort(); print('留一驗證',len(er),'median',round(er[len(er)//2]),'p75',round(er[int(.75*len(er))]),'p90',round(er[int(.9*len(er))]))
