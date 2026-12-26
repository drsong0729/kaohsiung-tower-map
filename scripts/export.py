import sys,os,json,pickle,collections,re,math,statistics as st,glob; sys.path.insert(0,'/home/claude/work/scripts')
import numpy as np,shapefile
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import transform,unary_union
from shapely import STRtree
from geo_common import T_ll2tm,T_tm2ll
from tiles import ll2t
from preloc import locate
from units import G
OUT,TR=pickle.load(open('/home/claude/work/out/built.pkl','rb')); C=pickle.load(open('/home/claude/work/out/coords.pkl','rb')); F=pickle.load(open('/home/claude/work/out/foot.pkl','rb'))
D3=['左營區','鼓山區','三民區']; S='/home/claude/work/site/data/'
U=5e-6
def enc(pts):
    o=[];px=py=0
    for x,y in pts:
        a,b=round((x-120.2)/U),round((y-22.6)/U)
        if o and a==px and b==py: continue
        o+=[a-px,b-py]; px,py=a,b
    return o
def ring(g): return enc([T_tm2ll(x,y) for x,y in list(g.exterior.coords)[:-1]])
def rings(g): return [ring(g)]+[enc([T_tm2ll(x,y) for x,y in list(h.coords)[:-1]]) for h in g.interiors]
def dump(name,rows):
    with open(S+name,'w') as f: f.write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]\n')
    print(name,len(rows),round(os.path.getsize(S+name)/1024),'KB')
Z=pickle.load(open('/home/claude/work/out/zones.pkl','rb')); N=['road','res','com','sch','park','ind','pub','sq','agr','mkt','riv','util','tomb']
lab=np.load('/home/claude/work/out/zone_lab.npy'); X0,Y0,X1,Y1,SC=json.load(open('/home/claude/work/out/zone_meta.json'))
zt=STRtree([z[2] for z in Z]); sta=json.load(open('/home/claude/work/out/stations.json'))
EX={k:[T_ll2tm(*p) for p in v] for k,v in sta['exits'].items()}; TA={k:T_ll2tm(*v) for k,v in sta['tra'].items()}
def lines(zz,test):
    r=shapefile.Reader(glob.glob(f'/home/claude/work/raw/gis/{zz}/*.shp')[0],encoding='utf-8'); out=[]
    for s,rec in zip(r.iterShapes(),r.iterRecords()):
        if test(rec.as_dict()): 
            p=list(s.parts)+[len(s.points)]
            for a,b in zip(p,p[1:]):
                if b-a>1: out.append((rec.as_dict(),LineString([(q[0],q[1]) for q in s.points[a:b]])))
    return out
MR=lines('mrt_line',lambda r:'高雄' in str(r)); LR=lines('lrt_line',lambda r:'高雄' in str(r)); print('mrt seg',len(MR),'lrt seg',len(LR))
D=pickle.load(open('/home/claude/work/out/districts.pkl','rb')); Dm={d:transform(T_ll2tm,g) for d,g in D.items()}; view=unary_union(list(Dm.values())).buffer(900)
lrt=unary_union([g for _,g in LR]) if LR else None
parks=[z[2] for z in Z if z[0]=='park' and z[2].area>2500]; schools=[z[2] for z in Z if z[0]=='sch' and z[2].area>6000]; pt_=STRtree(parks); st_=STRtree(schools)
def near(x,y):
    p=Point(x,y); m=min(((math.hypot(a-x,b-y),k) for k,v in EX.items() for a,b in v)); t=min((math.hypot(a-x,b-y),k) for k,(a,b) in TA.items())
    r=[[ 'm',m[1].replace('站','') if not m[1].endswith('車站') else m[1].replace('站',''),round(m[0])],['t',t[1],round(t[0])]]
    if lrt is not None: r.append(['l','輕軌沿線',round(lrt.distance(p))])
    r.append(['p','',round(parks[pt_.nearest(p)].distance(p))]); r.append(['s','',round(schools[st_.nearest(p)].distance(p))]); return r
import math as _m
MPP=156543.03392804097/2**16/SC*_m.cos(_m.radians(22.66)); R=int(500/MPP); yy,xx=np.ogrid[-R:R+1,-R:R+1]; disk=(xx*xx+yy*yy<=R*R)[::3,::3]
def env(lon,lat):
    a,b=ll2t(lon,lat,16); cx,cy=int((a*256-X0)*SC),int((b*256-Y0)*SC); x0,y0=cx-R,cy-R
    w=np.full((2*R+1,2*R+1),0,np.uint8); H,W=lab.shape; xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+2*R+1),min(H,y0+2*R+1)
    if xb>xa and yb>ya: w[ya-y0:yb-y0,xa-x0:xb-x0]=lab[ya:yb,xa:xb]
    h=np.bincount(w[::3,::3][disk],minlength=13); return [round(float(v)*100/h.sum(),1) for v in h[:13]]
def zcode(t):
    t=re.sub(r'\s','',t); K='一二三四五'
    m=re.match(r'第([一二三四五])種(?:特定)?住宅',t)
    if m: return '住'+str(K.index(m[1])+1)
    m=re.match(r'第([一二三四五])種商業',t)
    if m: return '商'+str(K.index(m[1])+1)
    m=re.match(r'第([一二三四五])種特定商業',t)
    if m: return '特商'+str(K.index(m[1])+1)
    m=re.match(r'特定第([一二三四五])種住宅',t)
    if m: return '特住'+str(K.index(m[1])+1)
    if re.match('特定商業',t): return '特商'
    if re.match('特定住宅|住宅',t): return '住'
    if '商業' in t: return '商'
    return t[:6]
def boxat(x,y,z=None):
    a=11; ang=0
    if z is not None:
        r=z.minimum_rotated_rectangle; c=list(r.exterior.coords) if r.geom_type=='Polygon' else None
        if c: ang=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0])
    ca,sa=math.cos(ang),math.sin(ang); g=Polygon([(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in((-a,-a*1.25),(a,-a*1.25),(a,a*1.25),(-a,a*1.25))])
    if z is not None:
        q=g.intersection(z); q=max(getattr(q,'geoms',[q]),key=lambda k:k.area) if not q.is_empty else g
        if q.area>180: g=q
    return g
def v(o,k): return o['vr'][k]+o['vp'][k]
WU={'都市丰境':(94,'w'),'和野學':(195,'w'),'鼎宇森花園':(368,'w')}
def ad(a,s):
    a=a.replace('?後街','廍後街').replace('\ue0cd','廍')
    if not s: return a
    a=re.sub(r'\s*(?:v\.?s\.?|VS|Vs)\s*','與',a); a=re.sub(r'[.．,，/&＆]+','、',a); return a.replace('與與','與').strip('、')
def summ(o):
    u,us=o['u'],o['us']
    if o['name'] in WU: u,us=WU[o['name']]
    r={'i':o['id'],'n':o['name'],'k':o['ns'],'a':ad(o['addr'],o['s']),'s':o['s'],'f':o['f'] or 0,'b':o['b'],'t':o['t']//100,'u':u or 0,'us':us,'r':o['vr'],'p':o['vp'],'v':[x or 0 for x in o['pr']],'z':zcode(o['z'][0]) if o['z'] else '','l':o['last']}
    if o['f2']: r['f2']=o['f2']
    return r
def detail(o):
    d={'i':o['id'],'ly':o['ly'],'ln':o['lyn'],'dr':o['doors'],'U':o['U'],'fc':o['fac'],'fn':o['facn'],'pb':o['pub'],'pc':o['pubn'],'z':o['z'],'bd':o['bd'],'lic':o['lic'],'pu':o['pu'],'bs':o['bs'],'f1':o['f1'],'ob':o['obs'],'m':o['m'],'nb':o['nb'],**({'sh':7} if o['name']=='和野學' else {}),'pn':o['pn'],'px':o['px']}
    return d
rows=[]; feet=[]; shards=collections.defaultdict(list); nopos=[]
for o in OUT:
    if o['d'] not in D3: continue
    r=summ(o); r['d']=D3.index(o['d']); d=detail(o); xy=None; q=0
    if o['gi'] is not None and o['gi'] in C: xy=C[o['gi']]['xy']; q=0 if C[o['gi']]['src']!='鄰近門牌' else 1
    else:
        lots=set(o.get('lots') or ()); 
        if o['gi'] is not None: lots={l for x in G[o['gi']]['recs'] for l in x['lots']}
        xy,h=locate(o['d'],lots,o['addr']); q=1
    if o['name']=='義大亞洲帝國大樓': xy=T_ll2tm(120.3062,22.6557)
    if xy is None and o['addr'].startswith('尚武路'):
        from preloc import SP
        a=sorted(SP.get((o['d'],'尚武路'),[])); xy=a[len(a)//2] if a else None
    if xy is None or not Dm[o['d']].buffer(400).contains(Point(xy)): nopos.append((o['d'],o['name'] or o['addr'],xy)); xy=None
    zi=None
    if xy:
        p=Point(xy); j=int(zt.nearest(p)); zi=Z[j]
        if o['s']==1 or q:
            cand=[int(k) for k in zt.query(p.buffer(120)) if Z[int(k)][0] in('res','com')]
            if cand: j=min(cand,key=lambda k:Z[k][2].distance(p)); zi=Z[j]
            if zi[2].distance(p)>0 or zi[2].exterior.distance(p)<12:
                from shapely.ops import nearest_points
                inn=zi[2].buffer(-13); inn=inn if not inn.is_empty else zi[2].buffer(-5)
                if not inn.is_empty: n=nearest_points(inn,p)[0]; xy=(n.x,n.y)
        lon,lat=T_tm2ll(*xy); r['x'],r['y']=round(lon,6),round(lat,6); r['e']=q; d['ev']=env(lon,lat); d['nr']=near(*xy); d['zc']=N.index(zi[0])
        parts=F[o['gi']]['poly'] if o['gi'] in F else [boxat(*xy,zi[2])]
        fs=[]
        for g in parts[:14]:
            g=g.simplify(.9); g=max(getattr(g,'geoms',[g]),key=lambda k:k.area)
            if g.geom_type=='Polygon' and g.area>25: fs.append(ring(g))
        feet.append([o['id'],fs])
    if o['nb']>1 and o['gi'] is not None:
        by=collections.defaultdict(set); [by[b[1]].add(b[2]) for b in G[o['gi']]['bases']]; r['q']=';'.join(f"{k}{','.join(map(str,sorted(x)))}" for k,x in by.items())[:260]
    rows.append(r); d['T']=TR[o['id']]; shards[int(o['id'],16)%64].append(d)
print('no position',nopos)
city=set()
for k in range(3):
    for fn in (lambda o:v(o,k),lambda o:o['vr'][k],lambda o:o['vp'][k]):
        for o in sorted(OUT,key=lambda o:-fn(o))[:120]:
            if fn(o)>0: city.add(o['id'])
ck=[]
for o in OUT:
    if o['id'] in city and o['d'] not in D3:
        r=summ(o); r['d']=o['d'].replace('區',''); ck.append(r); d=detail(o); d['T']=TR[o['id']]; shards[int(o['id'],16)%64].append(d)
rows.sort(key=lambda r:-(r['r'][0]+r['p'][0])); dump('c.json',rows); dump('k.json',ck); dump('f.json',feet)
os.makedirs(S+'t',exist_ok=True); tot=0; mx=0
for f in glob.glob(S+'t/*.json'): os.remove(f)
for k,vv in shards.items():
    p=f'{S}t/{k:02d}.json'; open(p,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in vv)+'\n]\n'); s=os.path.getsize(p); tot+=s; mx=max(mx,s)
print('shards',len(shards),'total KB',tot//1024,'max KB',mx//1024)
dump('z.json',[[N.index(z),D3.index(d) if d else 3]+rings(g.simplify(.5) if g.simplify(.5).geom_type=='Polygon' else g) for z,d,g in Z])
B=pickle.load(open('/home/claude/work/out/bld.pkl','rb')); bb=[]
for g in B:
    g=g.simplify(1.3)
    if g.geom_type=='Polygon' and g.area>60: bb.append(rings(g))
dump('b.json',bb)
pickle.dump((rows,ck,MR,LR),open('/home/claude/work/out/exp.pkl','wb'))
