# 預售建案 ↔ 完工社區：以交屋登記逐筆比對（日期+總價）與地號比對；輸出 link.pkl
import pickle,collections,re,csv
G,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb')); R,P=pickle.load(open('/home/claude/work/out/rec.pkl','rb'))
def nn(s):
    s=re.sub(r'\s','',s or ''); s=s.translate(str.maketrans('（）［］【】ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ０１２３４５６７８９','()[][]ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'))
    return re.sub(r'[「」『』"\'.．・·、,，\-－—_~～]','',s).strip()
key=collections.defaultdict(list)
for x in P:
    if x['name']: key[(x['d'],x['t'],int(x['tot']))].append(x)
lot2g=collections.defaultdict(collections.Counter)
for i,g in enumerate(G):
    for x in g['recs']:
        for l in set(x['lots']): lot2g[l][i]+=1
pn=collections.defaultdict(list)
for x in P:
    if x['name']: pn[(x['d'],nn(x['name']))].append(x)
vote=collections.defaultdict(collections.Counter)     # group -> name votes（交屋逐筆）
nh=nhm=0
for i,g in enumerate(G):
    for r in g['recs']:
        if '預售' in (r['note'] or '') and r['t']>=20210701:
            nh+=1; c=key.get((r['d'],r['t'],int(r['tot'])))
            if c:
                nhm+=1
                for n in {nn(x['name']) for x in c}: vote[i][n]+=1
print('交屋登記',nh,'逐筆對到預售',nhm)
lotv=collections.defaultdict(collections.Counter)
for (d,n),v in pn.items():
    for x in v:
        for l in set(x['lots']):
            for gi in lot2g.get(l,()): lotv[(d,n)][gi]+=1
link={}  # (d,name)->group idx
for (d,n),v in pn.items():
    t0=min(x['t'] for x in v); cand=collections.Counter()
    for gi,c in vote.items():
        if G[gi]['d']==d and c.get(n): cand[gi]+=c[n]*5
    for gi,c in lotv.get((d,n),{}).items():
        dn=collections.Counter(x['done'] for x in G[gi]['recs'] if x['done']).most_common(1)
        if dn and dn[0][0]>=t0-20000: cand[gi]+=c
    if cand:
        gi,s=cand.most_common(1)[0]; link[(d,n)]=(gi,s,len(v))
g2n=collections.defaultdict(list)
for k,(gi,s,n) in link.items(): g2n[gi].append((n,k[1],s))
D3=('左營區','鼓山區','三民區')
print('names',len(pn),'linked',len(link),{d:(sum(k[0]==d for k in pn),sum(k[0]==d for k in link)) for d in D3})
mult={gi:v for gi,v in g2n.items() if len(v)>1}; print('一社區多案名',len(mult),[(G[gi]['d'],v) for gi,v in mult.items() if G[gi]['d'] in D3][:12])
# 交屋登記多但沒案名的社區
un=[(sum('預售' in (r['note'] or '') and r['t']>=20210701 for r in g['recs']),g['d'],g['bases'][0][1:]) for i,g in enumerate(G) if i not in g2n]; print('有交屋但無案名',sorted(un,reverse=True)[:8])
pickle.dump((dict(pn),link,dict(g2n)),open('/home/claude/work/out/link.pkl','wb'))
# 預售備查
bc=list(csv.DictReader(open('/home/claude/work/raw/buildcase/e_lvr_buildcase.csv',encoding='utf-8-sig')))
bc=[b for b in bc if b['鄉鎮市區'] in D3 or b['鄉鎮市區'].endswith('區')]
print('備查',len(bc)); nb=0; un=[]
for b in bc:
    k=(b['鄉鎮市區'],nn(b['建案名稱']))
    if k in pn: nb+=1
    elif b['鄉鎮市區'] in D3: un.append((k,b['層棟戶數'],b['坐落街道'],b['坐落基地'],b['申報備查日期'],b['第1次登記日期']))
print('備查案名與預售交易同名',nb,'三區未同名',len(un)); [print(u) for u in un]
