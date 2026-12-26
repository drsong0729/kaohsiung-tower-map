import pickle,collections,re
G,info=pickle.load(open('/home/claude/work/out/groups_orig.pkl','rb')); R,P=pickle.load(open('/home/claude/work/out/rec.pkl','rb'))
def nn(s): return re.sub(r'[「」『』"\'.．・·、,，\-－—_~～\s]','',s or '')
def clean(x):
    x=(x or '').replace('\ue0cd','廍').replace('?後街','廍後街'); return re.sub(r'^(?:\d+鄰)?[^\d路街巷]{1,3}里(?:\d+鄰)?(?=[^\d]{2,}[路街巷道])','',x)
for g in G:
    for r in g['recs']:
        if r['ad']: r['ad']=(clean(r['ad'][0]),)+tuple(r['ad'][1:])
    s_=[]; k_=set()
    for b in g['bases']:
        c=(b[0],clean(b[1]))+tuple(b[2:])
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
N=list(out.values()); print('merged',m,len(G),'→',len(N)); pickle.dump((N,info),open('/home/claude/work/out/groups.pkl','wb'),protocol=5)
