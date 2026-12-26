import sys,json,pickle,collections,math,re,statistics as st; sys.path.insert(0,'/home/claude/work/scripts')
from export import D,Dm,MR,LR,EX,TA,sta,enc,T_tm2ll,T_ll2tm,view,D3,OUT,TR,unary_union,LineString,Point,transform,dump,S
from preloc import SP
from core import ok,special,dup,avg,T0,ASOF,pn,G,PG,store,unsplit
from shapely.ops import linemerge
def ln(g): return enc([T_tm2ll(x,y) for x,y in g.coords])
base={'asof':'2026-12-10','rel':'2026-12-21'}
base['dist']=[[enc(list(max(getattr(D[d].simplify(2e-5),'geoms',[D[d].simplify(2e-5)]),key=lambda g:g.area).exterior.coords))] for d in D3]
import shapefile,glob
def lines_(zz):
    r=shapefile.Reader(glob.glob(f'/home/claude/work/raw/gis/{zz}/**/*.shp',recursive=True)[0],encoding='utf-8'); o=[]
    for sh,rec in zip(r.iterShapes(),r.iterRecords()):
        p=list(sh.parts)+[len(sh.points)]
        for a,b in zip(p,p[1:]):
            if b-a>1:
                q=LineString([(z[0],z[1]) for z in sh.points[a:b]])
                if q.distance(view)<10: o.append((rec.as_dict(),q))
    return o
def tl(L):
    g=unary_union([a for _,a in L]).intersection(view); g=linemerge(g) if g.geom_type=='MultiLineString' else g
    return [ln(a.simplify(2)) for a in getattr(g,'geoms',[g]) if a.length>40]
base['mrt']=tl(MR); base['lrt']=tl(LR)
base['sta']=[[k.replace('站','') if k!='高雄車站' else '高雄車站','m',round(sum(p[0] for p in v)/len(v),5),round(sum(p[1] for p in v)/len(v),5)] for k,v in sta['exits'].items() if view.contains(Point(T_ll2tm(*v[0])))]+[[k,'t',round(v[0],5),round(v[1],5)] for k,v in sta['tra'].items() if view.contains(Point(T_ll2tm(*v)))]
TL=lines_('tra_line'); base['tra']=tl(TL)
from near import W as RW,TG as RT,X as RX,Y as RY
fw=collections.defaultdict(list)
for i,r in RW:
    t=RT[i]
    if t['highway']=='motorway' and t.get('ref') in('1','10') or t.get('name')=='高雄都會區快速道路': fw['快速' if t['highway']!='motorway' else t['ref']].append(LineString([(RX[k],RY[k]) for k in r]))
base['fwy']=[]
for k,v in fw.items():
    g=linemerge(unary_union(v).intersection(view)); base['fwy']+=[[k,ln(a.simplify(3))] for a in getattr(g,'geoms',[g]) if a.length>60]
print('tra',len(base['tra']),'fwy',len(base['fwy']))
# 道路標註：門牌點沿路排序取中心線
rd=collections.defaultdict(list)
for (d,s),p in SP.items():
    if re.fullmatch(r'[^\d巷弄]+(路|街|大道)([一二三四五六七八九十]段)?',s) or re.fullmatch(r'[^\d巷弄]*(路|大道)',s): rd[s]+=p
roads=[]
import numpy as np
for s,p in rd.items():
    a=np.array(sorted(set((round(x),round(y)) for x,y in p)))
    if len(a)<8: continue
    c=a.mean(0); u,sv,vt=np.linalg.svd(a-c,full_matrices=False); t=(a-c)@vt[0]; w=(a-c)@vt[1]; L=np.percentile(t,97)-np.percentile(t,3)
    if L<330 or sv[1]/max(1,sv[0])>.42: continue
    n=max(3,min(9,int(L/170))); q=np.linspace(np.percentile(t,2),np.percentile(t,98),n+1); pts=[]
    for i in range(n):
        m=(t>=q[i])&(t<=q[i+1])
        if m.sum()>=2: pts.append((t[m].mean(),np.median(w[m])))
    if len(pts)<2: continue
    co=[c+vt[0]*tt+vt[1]*ww for tt,ww in pts]; roads.append((L*min(2,len(a)**.25/2.4)*(1.5 if '路' in s and not re.search('街',s) else .75),s,LineString(co)))
roads.sort(key=lambda r:-r[0]); base['road']=[[s,round(w),ln(g.simplify(4))] for w,s,g in roads[:170]]; print(len(roads),[r[1] for r in roads[:24]])
# 區域統計
def stat(f):
    A=[r for g in G for r in g['recs'] if f(g['d']) and ok(r) and not special(r) and not dup(r) and r['t']>=20231211]; P=[r for k,v in pn.items() for r in v if f(k[0]) and ok(r) and not special(r) and r['t']>=20231211]
    o={'r':[sum(r['t']>=t for r in A) for t in T0],'p':[sum(r['t']>=t for r in P) for t in T0],'ra':[avg([r for r in A if r['t']>=t])[0] for t in T0],'pa':[avg([r for r in P if r['t']>=t])[0] or 0 for t in T0]}
    m=collections.defaultdict(list); 
    for r in A: m[r['t']//100].append(r)
    mp=collections.Counter(r['t']//100 for r in P); ks=[]; y,mo=2023,12
    while (y,mo)<=(2026,12): ks.append(y*100+mo); mo+=1; y,mo=(y+1,1) if mo>12 else (y,mo)
    o['m']=[[k,len(m[k]),mp[k],avg(m[k])[0] or 0] for k in ks]; return o
base['stat']={'高雄':stat(lambda d:1),**{d:stat(lambda q,d=d:q==d) for d in D3}}
for k,v in base['stat'].items(): print(k,v['r'],v['p'],v['ra'],v['pa'])
cd=sorted({g['d'] for g in G}|{k[0] for k in pn}); C38=[]
for d in cd:
    x=stat(lambda q,d=d:q==d)
    if x['r'][2]+x['p'][2]>0: C38.append([d]+x['r']+x['p']+[x['ra'][0] or 0,x['pa'][0] or 0])
base['city']=sorted(C38,key=lambda x:-(x[1]+x[4])); print('行政區',len(C38),base['city'][:6])
base['count']={d:[sum(o['d']==d and o['s']==s for o in OUT) for s in (0,1)] for d in D3}; base['count']['高雄']=[sum(o['s']==0 for o in OUT),sum(o['s']==1 for o in OUT)]
base['area']=json.load(open('/home/claude/work/out/zone_area.json')); print(base['count'])
json.dump(base,open(S+'g.json','w'),ensure_ascii=False,separators=(',',':')); import os; print('g.json',os.path.getsize(S+'g.json')//1024,'KB')

import szcolor; szcolor.run()
