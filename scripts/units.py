import pickle,collections,re,csv,statistics as st
G,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb')); pn,link,g2n=pickle.load(open('/home/claude/work/out/link.pkl','rb'))
exec(open('/home/claude/work/scripts/link.py').read().split('def nn(s):')[1].join(['def nn(s):','']).split('key=')[0]) if False else None
import importlib.util
def clean(x):
    x=(x or '').replace('\ue0cd','廍').replace('?後街','廍後街'); x=re.sub(r'^(?:\d+鄰)?[^\d路街巷]{1,3}里(?:\d+鄰)?(?=[^\d]{2,}[路街巷道])','',x); return x
for _g in G:
    for _r in _g['recs']:
        if _r['ad']: _r['ad']=(clean(_r['ad'][0]),)+tuple(_r['ad'][1:])
    _s=[]; _k=set()
    for _b in _g['bases']:
        _c=(_b[0],clean(_b[1]))+tuple(_b[2:])
        if _c not in _k: _k.add(_c); _s.append(_c)
    _g['bases']=_s
def nn(s):
    s=re.sub(r'\s','',s or ''); s=s.translate(str.maketrans('（）［］【】ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ０１２３４５６７８９','()[][]ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'))
    return re.sub(r'[「」『』"\'.．・·、,，\-－—_~～]','',s).strip()
D3=('左營區','鼓山區','三民區')
def lotno(a):
    m=re.match(r'(\d+)(?:[-－之](\d+))?',a); return f"{int(m[1]):04d}{int(m[2] or 0):04d}" if m else None
def plots(d,s):
    s=re.sub(r'\s','',s or ''); out=set(); seg=None
    for m in re.finditer(r'([^\d,，、;；~～]*?段[^\d,，、;；~～]*?小段|[^\d,，、;；~～]*?段)|(\d+(?:[-－]\d+)?)',s):
        if m[1]: seg=re.sub(r'^(?:.*?區|及|與|等|地號)*','',m[1])
        elif seg and m[2]: 
            n=lotno(m[2]); 
            if n: out.add((d,seg,n))
    return out
bl=collections.defaultdict(set)
for r in csv.DictReader(open('/home/claude/work/raw/buildcase/e_lvr_buildingland.csv',encoding='utf-8-sig')): bl[r['編號']].add(r['土地位置'])
BC=[]
for b in csv.DictReader(open('/home/claude/work/raw/buildcase/e_lvr_buildcase.csv',encoding='utf-8-sig')):
    d=b['鄉鎮市區']
    if not d.endswith('區'): continue
    L=plots(d,b['坐落基地'])
    for t in bl.get(b['編號'],()): L|=plots(d,t)
    b['lots']=L; b['d']=d; b['n']=nn(b['建案名稱']); b['u']=int(b['層棟戶數']) if b['層棟戶數'].isdigit() else None; BC.append(b)
lot2g=collections.defaultdict(collections.Counter)
for i,g in enumerate(G):
    for x in g['recs']:
        for l in set(x['lots']): lot2g[l][i]+=1
def good(k):
    gi,s,n=link[k]; return s>=max(3,.3*n)
LK={k:v for k,v in link.items() if good(k)}
bc2g={}
for j,b in enumerate(BC):
    k=(b['d'],b['n']); c=collections.Counter()
    if k in LK: c[LK[k][0]]+=1000
    for l in b['lots']:
        for gi,n in lot2g.get(l,()).items() if l in lot2g else (): c[gi]+=n
    ap=re.sub(r'\D','',b['申報備查日期'] or '') ; 
    for gi,n in c.most_common(4):
        dn=collections.Counter(x['done'] for x in G[gi]['recs'] if x['done']).most_common(1)
        if dn and dn[0][0]>=20210601: bc2g[j]=gi; break
def unitinfo(g):
    """回傳 每層戶別集合、已觀測戶、推估戶數"""
    tfc=collections.Counter(r['tf'] for r in g['recs'] if r['tf']); fl=collections.defaultdict(set); f1=set()
    if not tfc: return None
    for r in g['recs']:
        a=r['ad']
        if not a or not a[1]: continue
        f=a[3] or r['f']; 
        if not f: continue
        u=(a[0],a[1],a[2],a[4])
        if f==1: f1.add(u)
        elif f>1 and f<60: fl[f].add(u)
    if not fl: return dict(U=0,obs=0,est=0,f1=len(f1),tf=tfc.most_common(1)[0][0],fl={},doors={})
    # 每門牌（棟）樓高
    core=collections.defaultdict(lambda:collections.defaultdict(set)); top=collections.defaultdict(collections.Counter)
    for r in g['recs']:
        a=r['ad']
        if not a or not a[1]: continue
        f=a[3] or r['f']
        if f and f>1 and f<60: core[(a[0],a[1],a[2])][f].add(a[4])
        if r['tf']: top[(a[0],a[1],a[2])][r['tf']]+=1
    est=0; doors={}
    for k,ff in core.items():
        t=top[k].most_common(1)[0][0] if top[k] else tfc.most_common(1)[0][0]
        allu=set().union(*ff.values()); typ=collections.Counter(u for s in ff.values() for u in s)
        # 出現於 ≥2 樓層（或樣本少時全算）者視為標準層戶別
        nfl=len(ff); tu={u for u,c in typ.items() if c>=2 or nfl<=4}; tu=tu or allu
        n=max(len(tu),max(len(s) for s in ff.values())); doors[k]=(n,t,nfl)
        est+=max(sum(len(s) for s in ff.values()), n*(t-1)*0.985 if nfl<t-1 else sum(len(s) for s in ff.values()))
    return dict(U=sum(v[0] for v in doors.values()),obs=sum(len(s) for s in fl.values()),est=round(est),f1=len(f1),tf=tfc.most_common(1)[0][0],doors=doors)
if __name__=='__main__':
    print('good links',len(LK),'bc→g',len(bc2g)); 
    rows=[]
    for j,gi in bc2g.items():
        b=BC[j]; 
        if not b['u'] or b['u']<8: continue
        x=unitinfo(G[gi]); 
        if x: rows.append((b['建案名稱'],b['u'],x['est']+x['f1'],x['obs']+x['f1'],x['f1'],x['U'],x['tf'],len(G[gi]['recs']),G[gi]['d']))
    er=[r[2]/r[1]-1 for r in rows]; print('n',len(rows),'median err',round(st.median(er),3),'|err|<5%',round(sum(abs(e)<.05 for e in er)/len(er),2),'<10%',round(sum(abs(e)<.1 for e in er)/len(er),2),'<20%',round(sum(abs(e)<.2 for e in er)/len(er),2))
    sub=[r for r in rows if r[3]>=.5*r[2]]; er=[r[2]/r[1]-1 for r in sub]; print('well observed',len(sub),'<5%',round(sum(abs(e)<.05 for e in er)/len(er),2),'<10%',round(sum(abs(e)<.1 for e in er)/len(er),2))
    for r in [r for r in rows if r[-1] in D3][:26]: print(r)
    pickle.dump((BC,bc2g,LK),open('/home/claude/work/out/bc.pkl','wb'))
