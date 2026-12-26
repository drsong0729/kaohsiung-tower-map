import sys,json,pickle; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from tiles import t2ll,ll2t
import cv2,numpy as np,warnings; warnings.filterwarnings('ignore')
from shapely import STRtree
lab=np.load('/home/claude/work/out/zone_lab.npy'); X0,Y0,X1,Y1,SC=json.load(open('/home/claude/work/out/zone_meta.json'))
D=pickle.load(open('/home/claude/work/out/districts.pkl','rb'))
N=['road','res','com','sch','park','ind','pub','sq','agr','mkt','riv','util','tomb']
def ll(p): return t2ll((X0+(p[0]+.5)/SC)/256,(Y0+(p[1]+.5)/SC)/256,16)
Dm={d:transform(T_ll2tm,g) for d,g in D.items()}; Ub=unary_union(list(Dm.values())).buffer(220)
feats=[]
for ci in range(1,len(N)):
    m=(lab==ci).astype(np.uint8)
    if not m.any(): continue
    cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if h is None: continue
    for i,c in enumerate(cs):
        if h[0][i][3]!=-1 or cv2.contourArea(c)<60: continue
        def simp(c,e=1.15):
            a=cv2.approxPolyDP(c,e,True)[:,0]
            return [T_ll2tm(*ll(p)) for p in a]
        ext=simp(c)
        if len(ext)<3: continue
        holes=[]; j=h[0][i][2]
        while j!=-1:
            if cv2.contourArea(cs[j])>60:
                q=simp(cs[j])
                if len(q)>=3: holes.append(q)
            j=h[0][j][0]
        g=Polygon(ext,holes).buffer(0)
        if g.is_empty or not g.intersects(Ub): continue
        feats.append([N[ci],g])
print('polys',len(feats))
# 依行政區切分
out=[]
for z,g in feats:
    hit=False
    for d,dg in Dm.items():
        if not g.intersects(dg): continue
        a=g.intersection(dg).area
        if a/g.area>.985: out.append([z,d,g]); hit=True; break
    if hit: continue
    rest=g
    for d,dg in Dm.items():
        if g.intersects(dg):
            q=g.intersection(dg)
            for p in getattr(q,'geoms',[q]):
                if p.geom_type=='Polygon' and p.area>25: out.append([z,d,p])
            rest=rest.difference(dg)
    rest=rest.intersection(Ub)
    for p in getattr(rest,'geoms',[rest]):
        if p.geom_type=='Polygon' and p.area>60: out.append([z,'',p])
out=[[z,d,p] for z,d,g in out for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>20]
import collections; print(len(out),collections.Counter((z,d) for z,d,_ in out).most_common(6)); print('pts',sum(len(g.exterior.coords)+sum(len(r.coords) for r in g.interiors) for _,_,g in out))
pickle.dump(out,open('/home/claude/work/out/zones.pkl','wb'))
