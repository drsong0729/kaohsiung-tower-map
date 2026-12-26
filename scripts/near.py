# 每個建案：學區學校、市場、捷運、輕軌、台鐵、高鐵、國道入口的步行與行車距離、時間與路線
import sys,pickle,subprocess,struct,collections,math; sys.path.insert(0,'/home/claude/work/scripts')
from net import *; import school
from shapely.geometry import LineString; from shapely import STRtree,points
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
W0='/home/claude/work/out/'; PO=pickle.load(open(W0+'poi.pkl','rb')); RM=pickle.load(open(W0+'ramps.pkl','rb')); P,VL=pickle.load(open(W0+'doors.pkl','rb'))
CE,WE=edges(); WALK=80/60.                   # 公尺／秒（每分鐘 80 公尺）
def comp(E,strong):
    u=np.array([e[0] for e in E]); v=np.array([e[1] for e in E]); n,l=connected_components(coo_matrix((np.ones(len(u)),(u,v)),shape=(NN,NN)),directed=strong,connection='strong' if strong else 'weak'); c=np.bincount(l[u]); return l==c.argmax()
wm=comp(WE,False); cm=comp(CE,True); WE=[e for e in WE if wm[e[0]] and wm[e[1]]]; CE=[e for e in CE if cm[e[0]] and cm[e[1]]]
print('步行路段',len(WE),'行車路段',len(CE))
SURF=[i for i,e in enumerate(CE) if TG[W[e[4]][0]]['highway'] not in('motorway','motorway_link','trunk','trunk_link')]
wt=STRtree([LineString([(X[u],Y[u]),(X[v],Y[v])]) for u,v,*_ in WE]); ct=STRtree([LineString([(X[CE[i][0]],Y[CE[i][0]]),(X[CE[i][1]],Y[CE[i][1]])]) for i in SURF])
def proj(p,u,v):
    dx,dy=X[v]-X[u],Y[v]-Y[u]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-X[u])*dx+(p[1]-Y[u])*dy)/L)); return t,math.hypot(p[0]-X[u]-t*dx,p[1]-Y[u]-t*dy)
def snapw(p):
    j=int(wt.nearest(Point(p))); u,v,L,k=WE[j]; t,d=proj(p,u,v); return [(u,d+t*L,d+t*L),(v,d+(1-t)*L,d+(1-t)*L)],(j,t,d)
def snapc(p,arrive):
    q=Point(p); j0=int(ct.nearest(q)); d0=ct.geometries[j0].distance(q); o=[]
    for j in ct.query(q.buffer(d0+.5)):
        u,v,L,tm,k=CE[SURF[int(j)]]; t,d=proj(p,u,v)
        if d>d0+.4: continue
        a=(u,t) if arrive else (v,1-t); o.append((a[0],d/2.5+a[1]*tm,d+a[1]*L))
    return o
def csr(E,rev,wi):
    s=np.array([e[1] if rev else e[0] for e in E],np.int32); h=np.array([e[0] if rev else e[1] for e in E],np.int32); w=np.array([e[wi] for e in E],np.float32); l=np.array([e[2] for e in E],np.float32); i=np.argsort(s,kind='stable'); return np.concatenate([[0],np.cumsum(np.bincount(s,minlength=NN))]).astype(np.int32),h[i],w[i],l[i]
def graph(fn,o,h,w,l):
    with open(fn,'wb') as f: f.write(struct.pack('ii',NN,len(h))); [f.write(a.tobytes()) for a in(o,h,w,l)]
o,h,w,l=csr(WE+[(v,u,L,k) for u,v,L,k in WE],False,2); graph(W0+'gw.bin',o,h,w,l); graph(W0+'gc.bin',*csr(CE,True,3))
def run(g,srcs,qs,pairs):
    """srcs: [[(node,w,l)..]..]；qs: [[(node,w,l)..]..]；pairs: {src: [q..]} 需要路徑者"""
    with open(W0+'jobs.bin','wb') as f:
        qo=np.concatenate([[0],np.cumsum([len(q) for q in qs])]).astype(np.int32); fl=[x for q in qs for x in q]; f.write(struct.pack('ii',len(srcs),len(qs))); f.write(qo.tobytes())
        for k,t in((0,np.int32),(1,np.float32),(2,np.float32)): f.write(np.array([x[k] for x in fl],t).tobytes())
        for i,s in enumerate(srcs):
            f.write(struct.pack('i',len(s))); [f.write(np.array([x[k] for x in s],t).tobytes()) for k,t in((0,np.int32),(1,np.float32),(2,np.float32))]; p=pairs.get(i,[]); f.write(struct.pack('i',len(p))); f.write(np.array(p,np.int32).tobytes())
    assert not subprocess.run([W0+'dj',W0+g,W0+'jobs.bin',W0+'res.bin'],capture_output=True).returncode
    b=open(W0+'res.bin','rb').read(); p=0; D=np.zeros((len(srcs),len(qs),2),np.float32); path={}
    for i in range(len(srcs)):
        D[i]=np.frombuffer(b,np.float32,2*len(qs),p).reshape(-1,2); p+=8*len(qs)
        for q in pairs.get(i,[]):
            c=struct.unpack_from('i',b,p)[0]; p+=4; path[(i,q)]=np.frombuffer(b,np.int32,c,p).tolist(); p+=4*c
    return D,path
# 設施
F=[]                                     # (類別, 名稱, 代表點, 步行起點群, 行車點)
for s in PO['SC']: F.append(('ej'.index(s['k']) and 'j' or 'e',s['n'],s['p'],[s['p']],s['p']))
for n,t,p,ad in PO['M']: F.append(('n' if t=='夜' else 'm',n,p,[p],p))
for s in PO['MRT']: F.append(('r',s['n'],s['c'],[x[1] for x in s['x']],s['c']))
for s in PO['LRT']: F.append(('l',s['n'],s['c'],[s['c']],s['c']))
for s in PO['TRA']: q=[s['c'],PO['HSR']['c']] if s['n']=='新左營' else [s['c']]; F.append(('t',s['n'],s['c'],q,q[-1]))   # 新左營與高鐵左營站同一棟
F.append(('h','高鐵左營站',PO['HSR']['c'],[PO['HSR']['c']],PO['HSR']['c'])); NF=len(F)
RL={17833:('10','翠華路入口'),15153:('10','翠華路南側入口'),17370:('10','大中二路入口'),13259:('10','大中一路入口'),24138:('1','大中一路入口'),59129:('1','九如一路入口'),60142:('1','建國一路入口'),57429:('1','中正一路入口'),64458:('1','中正一路入口'),38145:('10','仁武交流道'),38142:('10','仁武交流道'),37000:('1','楠梓交流道'),141216:('1','楠梓交流道'),141323:('1','楠梓交流道'),146379:('1','楠梓交流道'),141221:('1','楠梓交流道')}
RP=[(n,f'國道{a}號 {b}',(X[n],Y[n]),a) for n,(a,b) in RL.items()]
IX=collections.defaultdict(list)
for i,f in enumerate(F): IX[f[0]].append(i)
def simp(ns,a,b):
    g=LineString([a]+[(X[n],Y[n]) for n in ns]+[b]).simplify(5); o=[]; px=py=0
    for x,y in g.coords:
        lo,la=T_tm2ll(x,y); u,v=round((lo-120.2)*1e5),round((la-22.6)*1e5)
        if o and u==px and v==py: continue
        o+=[u-px,v-py]; px,py=u,v
    return o
def compute(items):
    """items: [(id,(x,y),d,Counter{(里,鄰):n})]"""
    Q=[it[1] for it in items]; sw=[]; meta=[]
    for q in Q: a,m=snapw(q); sw.append(a); meta.append(m)
    S=[]; SM=[]
    for f in F:
        a=[];m=[]
        for x in f[3]: z,mm=snapw(x); a+=z; m.append(mm)
        S.append(a); SM.append(m)
    Dw,_=run('gw.bin',S,sw,{}); Dw=Dw[:,:,0].copy()
    for q,(j,t,d) in enumerate(meta):        # 同一路段直接走
        L=WE[j][2]
        for i,ms in enumerate(SM):
            for (jj,tt,dd) in ms:
                if jj==j: Dw[i,q]=min(Dw[i,q],abs(t-tt)*L+d+dd)
        for i,f in enumerate(F):
            for x in f[3]:
                e=math.hypot(x[0]-Q[q][0],x[1]-Q[q][1])
                if e<70: Dw[i,q]=min(Dw[i,q],e*1.25)
    sc=[snapc(q,False) for q in Q]; SCr=[snapc(f[4],True) for f in F]+[[(r[0],0.,0.)] for r in RP]; Dc,_=run('gc.bin',SCr,sc,{})
    pick=[]; pw=collections.defaultdict(list); pc=collections.defaultdict(list); sd=[]
    nm={(F[i][0],F[i][1]):i for i in range(NF)}
    for q,(id_,xy,d,vl) in enumerate(items):
        sel=[]; s={}
        for lv in 'ej':
            c=collections.Counter()
            for (li,ln),n in vl.items():
                for sc_,fr in school.look(lv,d,li,ln): c[(sc_,fr)]+=n
            T=sum(vl.values()) or 1; r=[(nm[(lv,k[0])],int(k[1]),round(n/T*100)) for k,n in c.most_common() if n/T>=.03][:4]; s[lv]=r; sel+=[(lv,i) for i,_,_ in r]
        s['v']=[[li,sorted({ln for (l2,ln) in vl if l2==li})] for li in dict.fromkeys(l for (l,_),_n in vl.most_common())][:3]; sd.append(s)
        mk=sorted(IX['m'],key=lambda i:Dw[i,q])[:2]; sel+=[('m',i) for i in mk if i==mk[0] or Dw[i,q]<1600]
        nt=min(IX['n'],key=lambda i:Dw[i,q]); sel+=[('n',nt)] if Dw[nt,q]<1300 else []
        for k in 'rlth': sel.append((k,min(IX[k],key=lambda i:Dw[i,q])))
        b=min(range(len(RP)),key=lambda i:Dc[NF+i,q,0]); sel.append(('f',NF+b)); pick.append(sel)
        for k,i in sel: (pc if k in 'hf' else pw)[i].append(q)
    _,PW=run('gw.bin',S,sw,pw); _,PC=run('gc.bin',SCr,sc,pc); out={}
    exits={}
    for i in IX['r']:
        st=next(s for s in PO['MRT'] if s['n']==F[i][1]); exits[i]=st['x']
    for q,(id_,xy,d,vl) in enumerate(items):
        L=[]
        for k,i in pick[q]:
            cs,cm_=float(Dc[i,q,0]),float(Dc[i,q,1])
            if k in 'hf': ns=PC.get((i,q),[]); end=F[i][4] if i<NF else RP[i-NF][2]
            else: ns=PW.get((i,q),[]); end=min(F[i][3],key=lambda x:math.hypot(x[0]-X[ns[-1]],x[1]-Y[ns[-1]])) if ns else F[i][3][0]
            ex=''
            if k=='r':
                xs=exits[i]; lastn=ns[-1] if ns else None; end=min(xs,key=lambda x:math.hypot(x[1][0]-X[lastn],x[1][1]-Y[lastn]) if lastn is not None else math.hypot(x[1][0]-xy[0],x[1][1]-xy[1])); ex=end[0]; end=end[1]
            straight=math.hypot(end[0]-xy[0],end[1]-xy[1]); wv=float(Dw[i,q]) if i<NF else 0
            if k not in 'hf' and wv<straight*1.02 or straight<70: ns=[]
            L.append([k,i,round(wv),round(cm_),round(cs),simp(ns,xy,end)]+([ex] if ex else []))
        out[id_]={'sd':sd[q],'L':L}
    return out
def faclist():
    """給前端的設施表：[類別,名稱,x,y,附註]"""
    o=[]
    for f in F:
        lo,la=T_tm2ll(*f[2]); e=''
        if f[0] in 'ej': s=next(s for s in PO['SC'] if s['n']==f[1] and s['k']==f[0]); e='總量管制' if s['cap'] else '空間充裕' if s['op'] else ''
        if f[0]=='m': e={'公':'公有','民':'','黃':''}[next(m[1] for m in PO['M'] if m[0]==f[1])]
        if f[0]=='r': e=next(s['ref'] for s in PO['MRT'] if s['n']==f[1]) or ''
        if f[0]=='l': e=next(s['ref'] for s in PO['LRT'] if s['n']==f[1]) or ''
        o.append([f[0],f[1],round(lo,5),round(la,5),e])
    for n,b,p,a in RP: lo,la=T_tm2ll(*p); o.append(['f',b,round(lo,5),round(la,5),a])
    return o
