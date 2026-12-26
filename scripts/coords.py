import sys,pickle,re,math,collections,statistics as st; sys.path.insert(0,'/home/claude/work/scripts')
import geocode
from geocode2 import fix
from geo_common import T_ll2tm,T_tm2ll
E=geocode.load(); G,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb')); geo2=pickle.load(open('/home/claude/work/out/geo2.pkl','rb')); sh=pickle.load(open('/home/claude/work/out/shelter.pkl','rb'))
D3=('左營區','鼓山區','三民區')
def T(p): return T_ll2tm(p[0],p[1])
SH=collections.defaultdict(list)
for s in sh:
    if s.get('ad') and s.get('lat'): a=s['ad']; SH[(s['d'],a[0],a[1])].append((s['lon'],s['lat'],s.get('fl')))
ST=collections.defaultdict(list)
for (d,s,n),p in E.items(): ST[(d,s)].append((n,p))
for (d,s,n),v in SH.items(): ST[(d,s)].append((n,(v[0][0],v[0][1])))
DO,_v=pickle.load(open('/home/claude/work/out/doors.pkl','rb')); HD=collections.defaultdict(list)
for k,v in DO.items(): HD[k[:3]].append((k,v))
out={}; how=collections.Counter(); miss=[]
for i,g in enumerate(G):
    if g['d'] not in D3: continue
    pts=[]; tm=[]
    for b in g['bases']:
        for kk in dict.fromkeys((tuple(b[:3]),tuple(fix(b)[:3]))):
            v=HD.get(kk)
            if v: tm+=[(kk,(x[0],x[1])) for _,x in v]; break
    if tm:
        mx,my=st.median(a[0] for _,a in tm),st.median(a[1] for _,a in tm); ok=[(k,a) for k,a in tm if math.hypot(a[0]-mx,a[1]-my)<260] or tm
        cx,cy=st.mean(a[0] for _,a in ok),st.mean(a[1] for _,a in ok); out[i]={'xy':(cx,cy),'ll':T_tm2ll(cx,cy),'pts':ok,'src':'門牌','drop':len(tm)-len(ok)}; how['官方門牌']+=1; continue
    for b in g['bases']:
        k=fix(b) if callable(fix) else b
        for kk in (b,k):
            p=E.get(tuple(kk))
            if p: pts.append((kk,p)); break
    src='門牌'
    if not pts:
        r=geo2.get(tuple(g['bases'][0]))
        if r: pts=[(g['bases'][0],(r[0],r[1]))]; src='門牌圖'
    if not pts:
        for b in g['bases']:
            v=SH.get(tuple(b)) or SH.get(tuple(fix(b)))
            if v: pts.append((b,(v[0][0],v[0][1]))); src='避難設施'
    if not pts:
        best=None
        for b in g['bases']:
            for kk in (b,fix(b)):
                for n,p in ST.get((kk[0],kk[1]),[]):
                    dd=abs(n-kk[2])+(0 if (n-kk[2])%2==0 else 6)
                    if best is None or dd<best[0]: best=(dd,p,b,n)
        if best and best[0]<=40: pts=[(best[2],best[1])]; src='鄰近門牌'
    if not pts: miss.append((g['d'],g['bases'][:2],len(g['recs']))); continue
    q=[T(p) for _,p in pts]; mx,my=st.median(a for a,_ in q),st.median(b for _,b in q)
    # 剔除離群
    ok=[(k,p,a) for (k,p),a in zip(pts,q) if math.hypot(a[0]-mx,a[1]-my)<220] or [(k,p,a) for (k,p),a in zip(pts,q)]
    cx,cy=st.mean(a[0] for _,_,a in ok),st.mean(a[1] for _,_,a in ok)
    out[i]={'xy':(cx,cy),'ll':T_tm2ll(cx,cy),'pts':[(tuple(k),a) for k,_,a in ok],'src':src,'drop':len(pts)-len(ok)}; how[src]+=1
print(len(out),how,'missing',len(miss)); print(miss[:12]); print('drop',sum(v['drop']>0 for v in out.values()))
pickle.dump(out,open('/home/claude/work/out/coords.pkl','wb'))
