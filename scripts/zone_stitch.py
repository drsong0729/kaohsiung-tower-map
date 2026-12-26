import sys,glob,os,json; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from tiles import ll2t,path
import cv2,numpy as np
seq=[('l2wgky',0,0),('rumoy6',900,420),('ebl6nf',-377,32),('quz20d',-1720,0),('cf46yj',0,-800),('e77gah',1720,0),('oq5w0q',1720,0),('79keeq',0,-800),('awuzjv',0,-400),('p2x4ic',0,2000),('64wl5n',0,800),('98bdkz',0,800),('b5zn93',0,800),('dkx4ir',-1720,0),('6xubak',0,-800),('2cv65j',0,-800),('blkgfp',-1720,0)]
lon,lat=T_tm2ll(179789.798,2505129.077); x,y=ll2t(lon,lat,16); cx,cy=x*256,y*256
K=39/40; C={}; imgs={}
for k,dx,dy in seq: cx-=dx*K; cy-=dy*K; C[k]=[cx,cy]; imgs[k]=cv2.imread(f'/home/claude/work/raw/zone/{k}.png')
S=1900/1521; SY=990/792
def crop(k,x0,y0,x1,y1,inter=cv2.INTER_LINEAR,scale=1):
    cx,cy=C[k]; M=np.array([[1/S/scale,0,(x0-cx+950)/S],[0,1/SY/scale,(y0-cy+553.5)/SY]],np.float64)
    return cv2.warpAffine(imgs[k],M,(int(round((x1-x0)*scale)),int(round((y1-y0)*scale))),flags=inter|cv2.WARP_INVERSE_MAP,borderValue=(1,2,3))
def valid(k): cx,cy=C[k]; return cx-895,cy-425,cx+815,cy+372
if __name__=='__main__':
    ks=list(C); eq=[]
    for i,a in enumerate(ks):
        for b in ks[i+1:]:
            va,vb=valid(a),valid(b); x0,y0,x1,y1=max(va[0],vb[0]),max(va[1],vb[1]),min(va[2],vb[2]),min(va[3],vb[3])
            if x1-x0<30 or y1-y0<15 or (x1-x0)*(y1-y0)<9000: continue
            A=cv2.cvtColor(crop(a,x0,y0,x1,y1),cv2.COLOR_BGR2GRAY).astype(np.float32); B=cv2.cvtColor(crop(b,x0,y0,x1,y1),cv2.COLOR_BGR2GRAY).astype(np.float32)
            if A.std()<8: continue
            s,r=cv2.phaseCorrelate(A,B); print(a,b,int(x1-x0),int(y1-y0),'shift',round(s[0],2),round(s[1],2),'resp',round(r,2))
    # 與電子地圖道路比對（z16 由 z17 縮半）
    k='2cv65j'; cx,cy=C[k]; x0,y0,x1,y1=cx-600,cy-380,cx+600,cy+300
    Z=crop(k,x0,y0,x1,y1); white=(Z.min(2)>240).astype(np.float32)
    tx0,ty0,tx1,ty1=[int(v*2//256) for v in (x0,y0,x1,y1)]
    mos=np.vstack([np.hstack([cv2.imread(path('EMAPX99',17,tx,ty)) for tx in range(tx0,tx1+1)]) for ty in range(ty0,ty1+1)])
    ox,oy=x0*2-tx0*256,y0*2-ty0*256; E=mos[int(round(oy)):int(round(oy))+1360,int(round(ox)):int(round(ox))+2400]
    cv2.imwrite('/home/claude/work/out/e17.png',E[:900,:1300]); cv2.imwrite('/home/claude/work/out/z16.png',cv2.resize(Z,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)[:900,:1300])
