# 建案建物輪廓：門牌點所在建物；大型連棟街廓則取門牌點周邊
import sys,pickle,math,collections; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from shapely import STRtree
from shapely.geometry import MultiPoint
import numpy as np
B=pickle.load(open('/home/claude/work/out/bld.pkl','rb')); C=pickle.load(open('/home/claude/work/out/coords.pkl','rb'))
tree=STRtree(B); out={}; k=collections.Counter()
for i,c in C.items():
    pts=[Point(a) for _,a in c['pts']]; hit={}
    for p in pts:
        ix=tree.query(p.buffer(9)); best=None
        for j in ix:
            d=B[j].distance(p)
            if d<=9 and (best is None or d<best[0]): best=(d,int(j))
        if best is None:
            for j in tree.query(p.buffer(32)):
                d=B[j].distance(p)
                if d<=32 and B[j].area>140 and (best is None or d<best[0]): best=(d,int(j))
        if best: hit.setdefault(best[1],[]).append(p)
    parts=[]
    for j,ps in hit.items():
        b=B[j]
        if b.area<=1500+650*max(1,len(ps)) and b.area<=6500: parts.append(b); k['whole']+=1
        else:
            h=MultiPoint(ps).convex_hull.buffer(13+min(6,len(ps)),quad_segs=2); q=b.intersection(h); 
            q=max(getattr(q,'geoms',[q]),key=lambda g:g.area) if not q.is_empty else None
            if q is not None and q.area>40: parts.append(q); k['clip']+=1
    if not parts:
        x,y=c['xy']; parts=[Polygon([(x-10,y-10),(x+10,y-10),(x+10,y+10),(x-10,y+10)])]; k['square']+=1
    out[i]={'poly':parts,'comp':list(hit)}
print(k,len(out),'area med',np.median([sum(p.area for p in v['poly']) for v in out.values()]))
pickle.dump(out,open('/home/claude/work/out/foot.pkl','wb'))
