# 由國土測繪中心「鄉鎮區界」圖層還原三區行政界線（向量）
import sys,json,pickle; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from tiles import ll2t,t2ll,path
import cv2,numpy as np
z=16; x0,y0=map(int,ll2t(120.238,22.7205,z)); x1,y1=map(int,ll2t(120.362,22.600,z))
rows=[]
for y in range(y0,y1+1):
    r=[]
    for x in range(x0,x1+1):
        im=cv2.imread(path('TOWN',z,x,y),cv2.IMREAD_UNCHANGED)
        if im is None: im=np.zeros((256,256,4),np.uint8)
        if im.ndim==3 and im.shape[2]==4: d=(im[...,3]>90)&(im[...,:3].max(2)<140)
        else: d=(im.reshape(256,256,-1).max(2)<140)
        r.append(d.astype(np.uint8))
    rows.append(np.hstack(r))
L=np.vstack(rows); print(L.shape,L.mean())
cv2.imwrite('/home/claude/work/out/town.png',cv2.resize(255-L*255,None,fx=.13,fy=.13,interpolation=cv2.INTER_AREA))
seeds={'左營區':(120.3065,22.6790),'鼓山區':(120.2905,22.6570),'三民區':(120.3130,22.6470)}
W=cv2.dilate(L,np.ones((3,3),np.uint8)); out={}
for d,(lo,la) in seeds.items():
    tx,ty=ll2t(lo,la,z); sx,sy=int((tx-x0)*256),int((ty-y0)*256)
    m=np.zeros((L.shape[0]+2,L.shape[1]+2),np.uint8); im=(W*255).copy()
    n=0
    while im[sy,sx]!=0 and n<60: sx+=3; n+=1
    a,_,_,rect=cv2.floodFill(im,m,(sx,sy),128,0,0,4)
    M=(im==128).astype(np.uint8); M=cv2.dilate(M,np.ones((3,3),np.uint8),iterations=1)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    c,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea); c=cv2.approxPolyDP(c,1.2,True)[:,0]
    pts=[t2ll(x0+(p[0]+.5)/256,y0+(p[1]+.5)/256,z) for p in c]
    g=Polygon(pts).buffer(0); out[d]=g; print(d,rect,len(pts),'km2',round(transform(T_ll2tm,g).area/1e6,2))
pickle.dump(out,open('/home/claude/work/out/districts.pkl','wb'))
