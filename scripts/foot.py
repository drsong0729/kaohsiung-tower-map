import sys,pickle,json,math,os,time,collections; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from tiles import ll2t,t2ll,path
import cv2,numpy as np,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import MultiPoint
from shapely import STRtree
t0=time.time(); z=17; TX0,TX1,TY0,TY1=109313,109358,57037,57085
W,H=(TX1-TX0+1)*256,(TY1-TY0+1)*256; M=np.zeros((H,W),np.uint8); miss=0
for ty in range(TY0,TY1+1):
    for tx in range(TX0,TX1+1):
        p=path('EMAPX99',z,tx,ty)
        im=cv2.imread(p) if os.path.exists(p) and os.path.getsize(p)>0 else None
        if im is None: miss+=1; continue
        if im.shape[0]!=256: continue
        m=cv2.inRange(im,(222,214,221),(243,238,243))   # BGR≈(233,226,233)
        g=im.max(2).astype(np.int16)-im.min(2).astype(np.int16); m[(g<4)]=0  # 排除中性灰
        M[(ty-TY0)*256:(ty-TY0+1)*256,(tx-TX0)*256:(tx-TX0+1)*256]=m
print('tiles missing',miss,'building frac',round(float((M>0).mean()),4),round(time.time()-t0,1))
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
D=pickle.load(open('/home/claude/work/out/districts.pkl','rb')); Dm=unary_union([transform(T_ll2tm,g) for g in D.values()]).buffer(70)
cs,h=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); h=h[0]
def tm(p): return T_ll2tm(*t2ll(TX0+(p[0]+.5)/256,TY0+(p[1]+.5)/256,z))
polys=[]; from shapely.prepared import prep; PD=prep(Dm)
for i,c in enumerate(cs):
    if h[i][3]!=-1: continue
    a=cv2.contourArea(c)
    if a<38: continue
    e=cv2.approxPolyDP(c,1.25,True)[:,0]
    if len(e)<3: continue
    q=[tm(p) for p in e]
    if not PD.contains(Point(q[0])): continue
    holes=[]; j=h[i][2]
    while j!=-1:
        if cv2.contourArea(cs[j])>70:
            f=cv2.approxPolyDP(cs[j],1.6,True)[:,0]
            if len(f)>=3: holes.append([tm(p) for p in f])
        j=h[j][0]
    g=Polygon(q,holes).buffer(0)
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon' and p.area>42: polys.append(p)
print('buildings',len(polys),'pts',sum(len(p.exterior.coords) for p in polys),'area med',np.median([p.area for p in polys]),round(time.time()-t0,1))
pickle.dump(polys,open('/home/claude/work/out/bld.pkl','wb'))
