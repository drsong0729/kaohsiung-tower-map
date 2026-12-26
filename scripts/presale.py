import pickle,collections,re,csv
exec(open('/home/claude/work/scripts/fix_common.py').read())
groups,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb'))
R,P=pickle.load(open('/home/claude/work/out/rec.pkl','rb'))
def nn(s):
    s=re.sub(r'\s','',s); s=s.translate(str.maketrans('（）［］　【】','()[] []'))
    return re.sub(r'[「」『』"\'.．・·、,，\-－—_~～]','',s).strip()
pg=collections.defaultdict(list)
for x in P:
    if x['name']: pg[(x['d'],nn(x['name']))].append(x)
print('presale names',len(pg))
D3=['左營區','鼓山區','三民區']
for d in D3: print(d,sum(k[0]==d for k in pg))
# 完工社區的地號
lot2g=collections.defaultdict(collections.Counter)
for i,g in enumerate(groups):
    for x in g['recs']:
        for l in set(x['lots']): lot2g[l][i]+=1
m={}
for k,v in pg.items():
    c=collections.Counter()
    for x in v:
        for l in set(x['lots']):
            for gi,n in lot2g.get(l,{}).items():
                c[gi]+=1
    if c:
        gi,n=c.most_common(1)[0]; g=groups[gi]
        # 完工需晚於首筆預售
        dn=collections.Counter(x['done'] for x in g['recs'] if x['done']).most_common(1)
        t0=min(x['t'] for x in v)
        ok= dn and dn[0][0]>=t0-20000
        m[k]=(gi,n,len(v),dn[0][0] if dn else 0,t0,ok)
print('matched by lot',len(m),'ok',sum(1 for x in m.values() if x[5]))
for d in D3:
    ks=[k for k in pg if k[0]==d]; print(d,'presale',len(ks),'matched ok',sum(1 for k in ks if k in m and m[k][5]))
for k in sorted([k for k in pg if k[0] in D3],key=lambda k:-len(pg[k]))[:60]:
    g=groups[m[k][0]] if k in m else None
    print(k,len(pg[k]),m.get(k),[f"{b[1]}{b[2]}" for b in g['bases'][:3]] if g else None)
