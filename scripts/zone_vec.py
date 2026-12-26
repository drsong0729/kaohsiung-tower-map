import sys,json,pickle,time; sys.path.insert(0,'/home/claude/work/scripts')
from zone_stitch import *
from tiles import t2ll
from shapely.geometry import shape,mapping
from shapely.validation import make_valid
t0=time.time()
D=pickle.load(open('/home/claude/work/out/districts.pkl','rb'))
U=unary_union(list(D.values()))
b=U.bounds; ax,ay=ll2t(b[0]-.004,b[3]+.003,16); bx,by=ll2t(b[2]+.004,b[1]-.003,16)
X0,Y0,X1,Y1=int(ax*256),int(ay*256),int(bx*256),int(by*256); W,H=X1-X0,Y1-Y0; SC=2
print('mosaic',W*SC,H*SC)
CLS=[('road',(255,255,255)),('res',(252,252,73)),('com',(252,73,117)),('sch',(207,162,252)),('park',(72,252,73)),('ind',(180,126,73)),('pub',(72,162,252)),('sq',(252,73,252)),('agr',(162,252,73)),('mkt',(252,117,73)),('riv',(162,252,252)),('util',(203,203,203)),('tomb',(253,250,165))]
P=np.array([c[::-1] for _,c in CLS],np.float32)
# LUT：6 bit/通道
g=np.arange(64)*4+2; B_,G_,R_=np.meshgrid(g,g,g,indexing='ij'); q=np.stack([B_,G_,R_],-1).reshape(-1,3).astype(np.float32)
dist=np.sqrt(((q[:,None]-P[None])**2).sum(-1)); lut=dist.argmin(1).astype(np.uint8); mn=dist.min(1)
lum=q@np.array([.114,.587,.299],np.float32)
lut[mn>46]=255                              # 邊線、反鋸齒
lut=lut.reshape(64,64,64)
lab=np.full((H*SC,W*SC),254,np.uint8)       # 254=未涵蓋
order=['l2wgky','rumoy6','awuzjv']+[k for k in C if k not in('l2wgky','rumoy6','awuzjv')]
for k in order:
    v=valid(k); x0,y0,x1,y1=[int(round(a)) for a in v]; x0,y0,x1,y1=max(x0,X0),max(y0,Y0),min(x1,X1),min(y1,Y1)
    if x1<=x0 or y1<=y0: continue
    im=crop(k,x0,y0,x1,y1,cv2.INTER_CUBIC,SC); im=im>>2
    c=lut[im[...,0],im[...,1],im[...,2]]
    # 左上「系統功能」與右側滑桿遮擋
    m=np.ones(c.shape,bool); cx,cy=C[k]
    def hole(a,b_,c_,d_):
        xa,ya,xb,yb=[int((v-o)*SC) for v,o in((cx-950+a,x0),(cy-553.5+b_,y0),(cx-950+c_,x0),(cy-553.5+d_,y0))]
        m[max(0,ya):max(0,yb),max(0,xa):max(0,xb)]=False
    hole(0,140,56,290); hole(1765,130,1900,350)
    S_=lab[(y0-Y0)*SC:(y1-Y0)*SC,(x0-X0)*SC:(x1-X0)*SC]; S_[m]=c[m]
    S2=(S_==254)&~m; S_[S2]=c[S2]
print('uncovered in districts',round(float((lab==254).mean()),3),round(time.time()-t0,1))
cov=(lab!=254)
u=(lab==11).astype(np.uint8); op=cv2.morphologyEx(u,cv2.MORPH_OPEN,np.ones((13,13),np.uint8)); keep=cv2.dilate(op,np.ones((9,9),np.uint8))&u; lab[(u>0)&(keep==0)]=255
# 邊線填補：以最近有效分區補（≤5px），其餘歸道路
unk=(lab==255); src=(~unk).astype(np.uint8)
dst,lb=cv2.distanceTransformWithLabels(unk.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
val=np.zeros(lb.max()+1,np.uint8); val[lb[~unk]]=lab[~unk]; f=val[lb]; lab[unk]=f[unk]; lab[(lab==254)]=0
del dst,lb,val,f
lab=cv2.medianBlur(lab,5)
np.save('/home/claude/work/out/zone_lab.npy',lab); json.dump([X0,Y0,X1,Y1,SC],open('/home/claude/work/out/zone_meta.json','w'))
# 各區面積（以像素計）
def rast(g):
    m=np.zeros(lab.shape,np.uint8)
    for p in getattr(g,'geoms',[g]):
        pts=np.array([[(ll2t(x,y,16)[0]*256-X0)*SC,(ll2t(x,y,16)[1]*256-Y0)*SC] for x,y in p.exterior.coords],np.int32); cv2.fillPoly(m,[pts],1)
    return m
import math
px=(156543.03392804097/2**16/SC*math.cos(math.radians(22.66)))**2
A={}
for d,g in D.items():
    m=rast(g); print(d,'uncovered',round(float((~cov)[m>0].mean()),4)); h=np.bincount(lab[m>0],minlength=len(CLS)); A[d]={CLS[i][0]:float(round(h[i]*px/1e4,1)) for i in range(len(CLS))}; print(d,A[d],round(h.sum()*px/1e6,2))
json.dump(A,open('/home/claude/work/out/zone_area.json','w'),ensure_ascii=False)
col=np.array([c[::-1] for _,c in CLS],np.uint8); cv2.imwrite('/home/claude/work/out/zone_prev.png',cv2.resize(col[lab],None,fx=.11,fy=.11,interpolation=cv2.INTER_AREA)); print(round(time.time()-t0,1))
