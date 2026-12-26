# 全區分棟輪廓 → 以官方門牌歸到各建案，並依門牌最高樓層決定每一棟的高度比例
from frames import *
from shapely import STRtree
from shapely.geometry import MultiPoint,box
import time; t0=time.time()
T=set(pickle.load(open('/home/claude/work/out/bx_T.pkl','rb'))); K9=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
S=6; blocks=sorted({(a//S,b//S) for a,b in T}); U=[]; stat=collections.Counter()
for bx,by in blocks:
    m=2; x0,y0,x1,y1=(bx*S-m)*256,(by*S-m)*256,((bx+1)*S+m)*256,((by+1)*S+m)*256; cx0,cy0,cx1,cy1=m*256,m*256,(m+S)*256,(m+S)*256
    L=mosaic('BUILDX',x0,y0,x1,y1); B=mosaic('EMAPX99',x0,y0,x1,y1)
    if not B.any() and not L.any(): continue
    Bf=cv2.morphologyEx((B>0).astype(np.uint8),cv2.MORPH_CLOSE,K9); C=cv2.morphologyEx((L>24).astype(np.uint8),cv2.MORPH_CLOSE,K5)
    n,lab,st,ce=cv2.connectedComponentsWithStats(cv2.erode((C==0).astype(np.uint8),K3),connectivity=4); fl=lab.ravel()
    fr=np.bincount(fl,weights=Bf.ravel().astype(np.float64),minlength=n)/np.maximum(1,np.bincount(fl,minlength=n)); lab[C>0]=0
    ok=np.zeros(n,bool)
    for k in range(1,n):
        a=st[k][4]*MPP*MPP
        if a<10 or a>30000: continue
        if fr[k]<.5:
            if 40<a<2600 and cx0<=ce[k][0]<cx1 and cy0<=ce[k][1]<cy1:
                g=poly(lab,k,st,x0,y0)
                if g is not None and g.area>40: U.append(('line',g)); stat['line']+=1
            continue
        ok[k]=True
        if cx0<=ce[k][0]<cx1 and cy0<=ce[k][1]<cy1:
            g=poly(lab,k,st,x0,y0)
            if g is not None and g.area>12: U.append(('frame',g)); stat['frame']+=1
    cov=cv2.dilate(ok[lab].astype(np.uint8),np.ones((9,9),np.uint8)); R=cv2.morphologyEx(((B>0)&(cov==0)).astype(np.uint8),cv2.MORPH_CLOSE,K9)&(cov==0).astype(np.uint8); R=cv2.morphologyEx(R,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n2,lb2,s2,c2=cv2.connectedComponentsWithStats(R,connectivity=4)
    for k in range(1,n2):
        if s2[k][4]*MPP*MPP<45 or not(cx0<=c2[k][0]<cx1 and cy0<=c2[k][1]<cy1): continue
        g=poly(lb2,k,s2,x0,y0,fill=True)
        if g is not None and g.area>40: U.append(('fill',g)); stat['fill']+=1
print(stat,len(U),round(time.time()-t0,1),flush=True)
pickle.dump(U,open('/home/claude/work/out/unitsX.pkl','wb'))
