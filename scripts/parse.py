import csv,glob,os,re,collections,pickle,sys
import pandas as pd
csv.field_size_limit(10**9)
ROOT='/home/claude/work/raw/plvr'
def order(d):
    if d=='current': return (9999,9)
    if 'S' in d: y,s=d.split('S'); return (int(y),int(s))
    return (2000,int(d))
dirs=sorted(os.listdir(ROOT),key=order)
def rd(p):
    if not os.path.exists(p): return []
    t=open(p,encoding='utf-8-sig',errors='replace',newline='').read()
    r=list(csv.reader(t.splitlines()))
    if not r: return []
    h=[re.sub(r'\s','',x) for x in r[0]]
    body=r[1:]
    if body and re.match(r'[A-Za-z ]{8,}',body[0][0] or ''): body=body[1:]
    return h,body
FW=str.maketrans('０１２３４５６７８９－～（）ＡＢＣＤＥＦＧＨ　','0123456789-~()ABCDEFGH ')
def half(s): return (s or '').translate(FW).replace(' ','')
A={};B={};land=collections.defaultdict(list);park=collections.defaultdict(list);bld=collections.defaultdict(list)
heads=set()
for d in dirs:
    for kind,store in (('a',A),('b',B)):
        x=rd(f'{ROOT}/{d}/e_lvr_land_{kind}.csv')
        if not x: continue
        h,body=x; heads.add((kind,tuple(h)))
        ix={n:i for i,n in enumerate(h)}
        for r in body:
            if len(r)<len(h)-3: continue
            rec={n:(r[i] if i<len(r) else '') for n,i in ix.items()}
            k=rec.get('編號','') or None
            if k is None: continue
            mv=rec.get('移轉編號','')
            rec['_src']=d; store[(k,mv) if kind=='a' else (k,'')]=rec
        for sub,st in (('land',land),('park',park),('build',bld)):
            y=rd(f'{ROOT}/{d}/e_lvr_land_{kind}_{sub}.csv')
            if not y: continue
            hh,bb=y; seen=set()
            for r in bb:
                if len(r)<3: continue
                t=(kind,sub)+tuple(r)
                st[r[0]].append(dict(zip(hh,r)))
print('A',len(A),'B',len(B),'land',len(land),'park',len(park),'build',len(bld))
for k,h in heads: print(k,len(h),h)
# 子表去重（同一案件可能重複出現在不同期）
def dd(st):
    for k,v in st.items():
        s=set(); o=[]
        for r in v:
            t=tuple(sorted(r.items()))
            if t in s: continue
            s.add(t); o.append(r)
        st[k]=o
for st in (land,park,bld): dd(st)
pickle.dump((A,B,dict(land),dict(park),dict(bld)),open('/home/claude/work/out/raw.pkl','wb'),protocol=5)
