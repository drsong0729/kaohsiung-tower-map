import pickle,collections,re
G,info=pickle.load(open('/home/claude/work/out/groups_orig.pkl','rb')); R,P=pickle.load(open('/home/claude/work/out/rec.pkl','rb'))
def nn(s): return re.sub(r'[「」『』"\'.．・·、,，\-－—_~～\s]','',s or '')
# 內政部開放資料裡變成造字或問號的路名，依官方門牌與實際路名還原
RARE=(('\ue0cd','廍'),('葆禎\uf31e','葆禎'),('葆\uf31e','葆禎'),('\ue032埔','鹽埔'),('\ue234門街','廈門街'),('新鎮?路','新鎮路'),('新\ue675路','新鎮路'),('新?路','新鎮路'),('\ue675南街','鎮南街'),('本\ue121路','本館路'),('本?路','本館路'),('公\ue121路','公館路'),('半?p路','半廍路'),('半?路','半廍路'),('林園區半','半'),('?楊東街','褒揚東街'),('?忠街','褒忠街'),('?v後街','廍後街'),('?後街','廍後街'),('\ue279林三路','鳳林三路'),('?林三路','鳳林三路'),('\ueb01','○'))
DP=re.compile(r'^(?:高雄市)?([^\d路街巷]{1,2}區)(?=(?:[^\d路街巷]{1,3}里(?:\d+鄰)?)?[^\d]{2,}[路街巷道])')
def clean(x,d,own=()):
    x=x or ''; m=DP.match(x)
    if m and (m[1]==d or d in('左營區','鼓山區','三民區') or x[m.end():] in own): x=x[m.end():]  # 門牌欄誤植的行政區
    for a,b in RARE: x=x.replace(a,b)
    x=re.sub(r'^([^\d]{1,5}[路街])\1',r'\1',x)
    return re.sub(r'^(?:\d+鄰)?[^\d路街巷]{1,3}里(?:\d+鄰)?(?=[^\d]{2,}[路街巷道])','',x)
for g in G:
    ow={b[1] for b in g['bases']}
    for r in g['recs']:
        if r['ad']: r['ad']=(clean(r['ad'][0],g['d'],ow),)+tuple(r['ad'][1:])
    s_=[]; k_=set()
    for b in g['bases']:
        c=(b[0],clean(b[1],g['d'],ow))+tuple(b[2:])
        if c not in k_: k_.add(c); s_.append(c)
    g['bases']=s_
key=collections.defaultdict(set)
for x in P:
    if x['name']: key[(x['d'],x['t'],int(x['tot']))].add(nn(x['name']))
v=collections.defaultdict(collections.Counter)
for i,g in enumerate(G):
    for r in g['recs']:
        if '預售' in (r['note'] or '') and r['t']>=20210701:
            for n in key.get((r['d'],r['t'],int(r['tot'])),()): v[(g['d'],n)][i]+=1
par=list(range(len(G)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
done=lambda i:collections.Counter(r['done'] for r in G[i]['recs'] if r['done']).most_common(1)[0][0]
m=0
for (d,n),c in v.items():
    top=c.most_common(1)[0][0]; tot=sum(c.values())
    L=[i for i,k in c.items() if i==top or (k>=4 and k>=.5*len(G[i]['recs'])*.6)]
    for i in L:
        if i!=top and abs(done(i)//100-done(top)//100)<=2: 
            if f(i)!=f(top): par[f(i)]=f(top); m+=1; 
            if d in('左營區','鼓山區','三民區'): print('合併',d,n,[(G[j]['bases'][0][1:],c[j],len(G[j]['recs']),done(j)) for j in (top,i)])
        elif i!=top and d in('左營區','鼓山區','三民區'): print('  同名不同期',d,n,[(G[j]['bases'][0][1:],c[j],len(G[j]['recs']),done(j)) for j in (top,i)])
own=collections.defaultdict(list)
for i,g in enumerate(G):
    for b in g['bases']: own[b].append(i)
def dd(i):
    c=collections.Counter(r['done'] for r in G[i]['recs'] if r['done']).most_common(1); return c[0][0] if c else 0
k2=0; no=[]
for b,L in own.items():
    for i in L[1:]:
        a=L[0]
        if f(i)==f(a): continue
        x,y=dd(a),dd(i)
        if not x or not y or abs(x//10000-y//10000)<=1: par[f(i)]=f(a); k2+=1
        elif b[0] in('左營區','鼓山區','三民區'): no.append((b[1:],x,y,len(G[a]['recs']),len(G[i]['recs'])))
print('同門牌合併',k2,'同門牌不同完工',len(no),no[:8])
out=collections.defaultdict(lambda:{'d':None,'bases':[],'recs':[]})
for i,g in enumerate(G):
    o=out[f(i)]; o['d']=o['d'] or g['d']; o['bases']+=[b for b in g['bases'] if b not in o['bases']]; o['recs']+=g['recs']
N=list(out.values()); print('merged',m,len(G),'→',len(N))
# 同一張執照：完工日、樓高完全相同，官方門牌距離 70 公尺內者視為同一社區
import math
DO,_=pickle.load(open('/home/claude/work/out/doors.pkl','rb')); HD=collections.defaultdict(list)
for k,v in DO.items(): HD[k[:3]].append(v)
XY={}; by=collections.defaultdict(list)
for i,g in enumerate(N):
    if g['d'] not in('左營區','鼓山區','三民區'): continue
    q=[(v[0],v[1]) for b in g['bases'] for v in HD.get(tuple(b[:3]),[])]; t=collections.Counter(r['done'] for r in g['recs'] if r['done']).most_common(1); fl=collections.Counter(r['tf'] for r in g['recs'] if r['tf']).most_common(1)
    if q and t and fl and t[0][0]%100: XY[i]=q; by[(g['d'],t[0][0],fl[0][0])].append(i)
q2={i:i for i in XY}
def h(x):
    while q2[x]!=x: x=q2[x]
    return x
for L in by.values():
    e=sorted((min(math.hypot(a[0]-b[0],a[1]-b[1]) for a in XY[i] for b in XY[j]),i,j) for x,i in enumerate(L) for j in L[:x])
    for d,i,j in e:
        if d<=70 and h(i)!=h(j): q2[h(i)]=h(j)
mg=collections.defaultdict(list)
for i in XY: mg[h(i)].append(i)
drop=set(); n3=0
for L in mg.values():
    if len(L)<2: continue
    L.sort(key=lambda i:-len(N[i]['recs'])); a=N[L[0]]; n3+=1
    for i in L[1:]: a['bases']+=[b for b in N[i]['bases'] if b not in a['bases']]; a['recs']+=N[i]['recs']; drop.add(i)
N=[g for i,g in enumerate(N) if i not in drop]; print('同執照合併',n3,'組，併掉',len(drop),'→',len(N)); pickle.dump((N,info),open('/home/claude/work/out/groups.pkl','wb'),protocol=5)
