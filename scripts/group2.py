import pickle,collections,re,statistics as st,datetime
R,P=pickle.load(open('/home/claude/work/out/rec.pkl','rb'))
BT=re.compile('大樓|華廈')
class UF:
    def __init__(s): s.p={}
    def f(s,x):
        s.p.setdefault(x,x); r=x
        while s.p[r]!=r: r=s.p[r]
        while s.p[x]!=r: s.p[x],x=r,s.p[x]
        return r
    def u(s,a,b):
        a,b=s.f(a),s.f(b)
        if a!=b: s.p[b]=a
# 1) 有電梯大樓的門牌
base=lambda x:(x['d'],x['ad'][0],x['ad'][1])
byb=collections.defaultdict(list)
for x in R: byb[base(x)].append(x)
elig={b for b,v in byb.items() if any(BT.search(x['ty']) for x in v)}
print('eligible bases',len(elig))
info={}
for b in elig:
    v=byb[b]; dn=[x['done'] for x in v if x['done']]; tf=[x['tf'] for x in v if x['tf']]
    info[b]=dict(done=collections.Counter(dn).most_common(1)[0][0] if dn else 0, tf=collections.Counter(tf).most_common(1)[0][0] if tf else 0, n=len(v))
yr=lambda d:d//10000+((d//100)%100-1)/12 if d else None
uf=UF()
lb=collections.defaultdict(collections.Counter)
for b in elig:
    uf.f(b); c=collections.Counter()
    for x in byb[b]:
        for l in set(x['lots']): c[l]+=1
    n=len(byb[b])
    for l,k in c.items():
        if k>=2 and k/n>=0.15 or k/n>=0.5: lb[l][b]+=k
info_l={}
for l,c in lb.items():
    bs=sorted(c,key=lambda b:-c[b])
    # 同地號內依完工日分群
    for i,b in enumerate(bs):
        for a in bs[:i]:
            ya,yb=yr(info[a]['done']),yr(info[b]['done'])
            if ya and yb and abs(ya-yb)>1.1: continue
            uf.u(a,b); break
# 2) 同一天完工、同地段、同路名或同樓高
sec=collections.defaultdict(set)
for b in elig:
    s=collections.Counter(l[1] for x in byb[b] for l in x['lots'])
    if s and info[b]['done']: sec[(b[0],s.most_common(1)[0][0],info[b]['done'])].add(b)
for k,bs in sec.items():
    if len(bs)<2 or len(bs)>60: continue
    bs=list(bs)
    for i in range(len(bs)):
        for j in range(i):
            a,b=bs[i],bs[j]
            if a[1]==b[1] and abs(a[2]-b[2])<=60 or info[a]['tf']==info[b]['tf'] and info[a]['tf']>=6: uf.u(a,b)
G=collections.defaultdict(list)
for b in elig: G[uf.f(b)].append(b)
print('groups',len(G))
D3=['左營區','鼓山區','三民區']
groups=[]
for r,bs in G.items():
    recs=[x for b in bs for x in byb[b]]
    groups.append(dict(d=r[0],bases=sorted(bs,key=lambda b:-info[b]['n']),recs=recs))
for d in D3: print(d,sum(g['d']==d for g in groups))
# 完工年分布檢查
bad=[g for g in groups if g['d'] in D3 and len({info[b]['done']//10000 for b in g['bases'] if info[b]['done']})>2]
print('mixed-year groups',len(bad))
pickle.dump((groups,info),open('/home/claude/work/out/groups.pkl','wb'),protocol=5)
big=sorted([g for g in groups if g['d'] in D3],key=lambda g:-len(g['recs']))[:25]
for g in big: print(g['d'],len(g['recs']),[f"{b[1]}{b[2]}" for b in g['bases'][:6]],len(g['bases']),collections.Counter(info[b]['done'] for b in g['bases']).most_common(3),collections.Counter(info[b]['tf'] for b in g['bases']).most_common(3))
