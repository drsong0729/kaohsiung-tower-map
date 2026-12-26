import pickle,collections,re,csv,json
groups,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb'))
R,P=pickle.load(open('/home/claude/work/out/rec.pkl','rb'))
seed={}
for l in open('/tmp/seed.txt',encoding='utf-8'):
    d,b=l.strip().split('::')
    for s in b.split(';'):
        a,n=s.split('|'); m=re.match(r'(.+?)(\d+)號',a); seed[(d,m.group(1),int(m.group(2)))]=n
T1=20251211; T3=20231211
isb=lambda x:'建物' in x['ob'] or '房地' in x['ob']
tot=collections.Counter(); rows=[]
b2g={b:i for i,g in enumerate(groups) for b in g['bases']}
hit=sum(1 for k in seed if k in b2g); print('seed',len(seed),'hit',hit,[k for k in seed if k not in b2g][:20])
for i,g in enumerate(groups):
    n1=sum(1 for x in g['recs'] if x['t']>=T1); n3=sum(1 for x in g['recs'] if x['t']>=T3)
    nm=[seed[b] for b in g['bases'] if b in seed]
    rows.append((g['d'],n1,n3,len(g['recs']),i,nm[0] if nm else ''))
D3=['左營區','鼓山區','三民區']
for d in D3:
    r=[x for x in rows if x[0]==d]; print(d,'groups',len(r),'n1>0',sum(x[1]>0 for x in r),'n1>=5',sum(x[1]>=5 for x in r),'n3>0',sum(x[2]>0 for x in r),'n3>=10',sum(x[2]>=10 for x in r),'sum n1',sum(x[1] for x in r),'sum n3',sum(x[2] for x in r))
r=sorted(rows,key=lambda x:-x[1])
print('citywide top 40 resale'); 
for x in r[:40]:
    g=groups[x[4]]; print(x[0],x[1],x[2],x[3],f"{g['bases'][0][1]}{g['bases'][0][2]}",x[5],info[g['bases'][0]])
