# 學區範圍：以每個門牌的里鄰對應學校，取最近門牌鋪滿行政區，再向量化
import sys,pickle,collections; sys.path.insert(0,'/home/claude/work/scripts')
import numpy as np,cv2; from geo_common import *; import school; from scipy.spatial import cKDTree
P,VL=pickle.load(open('/home/claude/work/out/doors.pkl','rb')); D=pickle.load(open('/home/claude/work/out/districts.pkl','rb')); D3=['左營區','鼓山區','三民區']
R=7.; out={}
Dm={d:transform(T_ll2tm,D[d]).buffer(0) for d in D3}; b=unary_union(list(Dm.values())).bounds; W=int((b[2]-b[0])/R)+3; H=int((b[3]-b[1])/R)+3; x0=b[0]-R; y1=b[3]+R
def mask(g):
    m=np.zeros((H,W),np.uint8)
    for p in getattr(g,'geoms',[g]):
        cv2.fillPoly(m,[np.array([[(x-x0)/R,(y1-y)/R] for x,y in p.exterior.coords],np.int32)],1)
        for h in p.interiors: cv2.fillPoly(m,[np.array([[(x-x0)/R,(y1-y)/R] for x,y in h.coords],np.int32)],0)
    return m
M={d:mask(g) for d,g in Dm.items()}
for lv in 'ej':
    ids={}; L=np.zeros((H,W),np.int32)
    for d in D3:
        K=[k for k in P if k[0]==d]; xy=np.array([P[k][:2] for k in K]); z=np.array([ids.setdefault(tuple(s for s,_ in school.look(lv,d,P[k][2],P[k][3])),len(ids)+1) for k in K])
        yy,xx=np.nonzero(M[d]); q=np.stack([x0+(xx+.5)*R,y1-(yy+.5)*R],1); dist,i=cKDTree(xy).query(q,k=5,distance_upper_bound=150)
        v=np.zeros(len(q),np.int32); ok=np.isfinite(dist[:,0]); zz=np.where(np.isfinite(dist),z[np.minimum(i,len(z)-1)],0)
        # 五個最近門牌加權多數
        w=1/(dist+4); w[~np.isfinite(w)]=0; best=np.zeros(len(q)); 
        for c in range(5):
            s=((zz==zz[:,c:c+1])*w).sum(1); s[zz[:,c]==0]=0; u=s>best; best[u]=s[u]; v[u]=zz[u,c]
        L[yy[ok],xx[ok]]=v[ok]
    # 去除零星小塊：小於 2,500 平方公尺者併入周圍
    for _ in range(2):
        for k in range(1,len(ids)+1):
            n,lb,st,_c=cv2.connectedComponentsWithStats((L==k).astype(np.uint8),connectivity=4)
            for j in range(1,n):
                if st[j][4]*R*R<2600:
                    m=(lb==j).astype(np.uint8); r=(cv2.dilate(m,np.ones((3,3),np.uint8))>0)&(m==0); c=np.bincount(L[r].ravel(),minlength=len(ids)+1); c[0]=0; c[k]=0
                    if c.max()>0: L[m>0]=int(c.argmax())
    z=[]
    for names,k in ids.items():
        m=cv2.resize((L==k).astype(np.uint8)*255,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST); m=(cv2.GaussianBlur(m,(0,0),2.2)>127).astype(np.uint8); cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); g=[]
        if h is None: continue
        for i,c in enumerate(cs):
            if h[0][i][3]!=-1 or cv2.contourArea(c)*R*R/4<2500: continue
            f=lambda c:[(x0+(a+.5)/2*R,y1-(b_+.5)/2*R) for a,b_ in cv2.approxPolyDP(c,1.3,True)[:,0]]; o=f(c); hs=[]; j=h[0][i][2]
            while j!=-1:
                if cv2.contourArea(cs[j])*R*R/4>2500: hs.append(f(cs[j]))
                j=h[0][j][0]
            if len(o)>=3: g.append(Polygon(o,[q for q in hs if len(q)>=3]).buffer(0))
        g=[p for q in g for p in getattr(q,'geoms',[q])]
        if g: z.append((names,g))
    out[lv]=z; print(lv,'學區',len(z),'單一',sum(len(n)==1 for n,_ in z),'自由',sum(len(n)>1 for n,_ in z),'多邊形',sum(len(g) for _,g in z),'點數',sum(len(p.exterior.coords) for _,g in z for p in g))
    if __name__=='__main__':
        rng=np.random.RandomState(3); col=np.vstack([[255,255,255],rng.randint(120,245,(len(ids),3))]).astype(np.uint8); cv2.imwrite(f'/home/claude/work/shots/sz_{lv}.png',col[L])
pickle.dump(out,open('/home/claude/work/out/szone.pkl','wb'))
