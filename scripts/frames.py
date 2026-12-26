# 由分棟建物框圖磚取出每一棟建物的輪廓
import sys,os,math,pickle,collections; sys.path.insert(0,'/home/claude/work/scripts')
import cv2,numpy as np
from tiles import ll2t,t2ll,path
from geo_common import *
Z=19; K5=np.ones((5,5),np.uint8); K3=np.ones((3,3),np.uint8)
def px(x,y):
    a,b=ll2t(*T_tm2ll(x,y),Z); return a*256,b*256
def tm(a,b): return T_ll2tm(*t2ll(a/256,b/256,Z))
_c={}
def tile(l,a,b):
    k=(l,a,b)
    if k not in _c:
        if len(_c)>1600: _c.clear()
        p=path(l,Z,a,b); im=cv2.imread(p,cv2.IMREAD_UNCHANGED) if os.path.exists(p) and os.path.getsize(p) else None
        if l=='BUILDX': v=np.zeros((256,256),np.uint8) if im is None or im.ndim<3 or im.shape[2]<4 or im.shape[0]!=256 else im[...,3]
        else:
            v=np.zeros((256,256),np.uint8)
            if im is not None and im.shape[0]==256:
                im=im[...,:3]; m=cv2.inRange(im,(222,214,221),(243,238,243)); g=im.max(2).astype(np.int16)-im.min(2); m[g<4]=0; v=m
        _c[k]=v
    return _c[k]
def mosaic(l,x0,y0,x1,y1):
    o=np.zeros((y1-y0,x1-x0),np.uint8)
    for a in range(x0//256,(x1-1)//256+1):
        for b in range(y0//256,(y1-1)//256+1):
            t=tile(l,a,b); X=a*256-x0; Y=b*256-y0; sx,sy=max(0,-X),max(0,-Y); ex,ey=min(256,x1-x0-X),min(256,y1-y0-Y)
            o[Y+sy:Y+ey,X+sx:X+ex]=t[sy:ey,sx:ex]
    return o
MPP=156543.03392804097/2**Z*math.cos(math.radians(22.66))
def window(pts,r=60):
    q=[px(*p) for p in pts]; R=r/MPP; x0=int(min(a for a,_ in q)-R); y0=int(min(b for _,b in q)-R); x1=int(max(a for a,_ in q)+R); y1=int(max(b for _,b in q)+R); return x0,y0,x1,y1
def regions(x0,y0,x1,y1):
    """回傳 label 影像、統計、各區建物比例"""
    L=mosaic('BUILDX',x0,y0,x1,y1); B=mosaic('EMAPX99',x0,y0,x1,y1)
    C=cv2.morphologyEx((L>24).astype(np.uint8),cv2.MORPH_CLOSE,K5)
    n,lab,st,_=cv2.connectedComponentsWithStats(cv2.erode((C==0).astype(np.uint8),K3),connectivity=4)
    tot=np.bincount(lab.ravel(),minlength=n); inb=np.bincount(lab.ravel(),weights=(B>0).ravel().astype(np.float64),minlength=n); lab[C>0]=0
    return lab,st,inb/np.maximum(tot,1),L,B
def poly(lab,k,st,x0,y0,eps=1.6,fill=False):
    x,y,w,h,_=st[k]; p=4; m=np.zeros((h+2*p,w+2*p),np.uint8); m[p:p+h,p:p+w]=lab[y:y+h,x:x+w]==k; m=cv2.dilate(m,K3 if fill else K5)
    m=cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea); c=cv2.approxPolyDP(c,eps*2,True)[:,0]
    if len(c)<3: return None
    g=Polygon([tm(x0+x-p+(a+.5)/2,y0+y-p+(b+.5)/2) for a,b in c]).buffer(0); return max(getattr(g,'geoms',[g]),key=lambda q:q.area)
