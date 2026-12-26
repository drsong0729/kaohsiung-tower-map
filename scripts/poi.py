# 設施點：學校（校門）、市場、捷運（出入口）、輕軌、台鐵、高鐵、國道入口
import sys,json,pickle,re,collections,math; sys.path.insert(0,'/home/claude/work/scripts')
from geo_common import *; from shapely import STRtree; import school
E=json.load(open('/home/claude/work/raw/web/poi.json')); P,VL=pickle.load(open('/home/claude/work/out/doors.pkl','rb'))
for e in E: e['p']=T_ll2tm(e['x'],e['y'])
dK=list(P); dT=STRtree([Point(P[k][0],P[k][1]) for k in dK]); d_=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
def door(addr):
    m=re.match(r'(.{2}區)(?:[^\d路街巷]{2,3}里)?(.+?)(\d+)(?:之(\d+))?號(?:之(\d+))?',addr)
    if not m: return None
    k=(m[1],m[2].replace('号',''),int(m[3]))
    for z in (m[4] or m[5] or '','','1'):
        if (*k,z) in P: v=P[(*k,z)]; return (v[0],v[1])
    c=[(abs(q[2]-k[2]),P[q][:2]) for q in dK if q[:2]==k[:2] and abs(q[2]-k[2])<=8]
    return min(c)[1] if c else None
# 學校
Z=pickle.load(open('/home/claude/work/out/zones.pkl','rb')); sz=[z[2] for z in Z if z[0]=='sch']; sT=STRtree(sz)
AL={'新興高中國中部':'新興高級中學','鼓山高中國中部':'鼓山高級中學','國光高中國中部':'國光高級中學'}
def osm_school(n):
    if n in AL: t=AL[n]
    elif n.endswith('國小'): t=n[:-2]
    else: t=n[:-2]
    c=[]
    for e in E:
        g=e['g'].get('name') or ''
        if e['g'].get('amenity')!='school': continue
        if n in AL: ok=t in g
        elif n.endswith('國小'): ok=re.search(r'(?:區|^|市立)'+t+r'(?:國民小學|國小)',g)
        else: ok=re.search(r'(?:市立|^|區)'+t+r'(?:國民中學|國中)',g)
        if ok: c.append(e)
    return c
SC=[]; miss=[]; by=collections.defaultdict(list)
for lv in 'ej':
    for n in sorted({r[0] for v in school.R[lv].values() for r in v}):
        c=osm_school(n)
        if n=='中山國小': c=[e for e in c if '鼓山' in e['g']['name']]
        if n=='七賢國小': c=[e for e in c if '新興' in e['g']['name']]
        if not c: miss.append((lv,n)); continue
        e=c[0]; p=Point(e['p']); j=int(sT.nearest(p)); s_=dict(k=lv,n=n,c=e['p'],p=e['p'],how='中心',cap=n in school.CAP[lv],op=n in school.OPEN[lv],m=len(c)); SC.append(s_)
        if sz[j].distance(p)<25: by[j].append(s_)
others=[e['p'] for e in E if e['g'].get('amenity')=='school']
for j,ss in by.items():
    z=sz[j].buffer(3); q=[dK[int(i)] for i in dT.query(z) if z.contains(Point(P[dK[int(i)]][:2]))]; q=[k for k in q if P[k][4]<=6]
    for s_ in ss:
        mine=[k for k in q if min(others,key=lambda o:d_(o,P[k][:2]))==s_['c'] and d_(P[k][:2],s_['c'])<230]
        if mine: g=min(mine,key=lambda k:(P[k][6],-P[k][5],d_(P[k][:2],s_['c']))); s_['p']=P[g][:2]; s_['how']=f'{g[1]}{g[2]}號'
print('schools',len(SC),'missing',miss); print([(s['n'],s['how'],round(d_(s['c'],s['p']))) for s in SC])
# 市場
OFF='''公|哈囉|左營區左營下路262號
公|果貿|左營區中華一路9號
公|龍華|左營區富國路60號
公|鼓山第一|鼓山區延平街87之13號
公|鼓山第三|鼓山區九如四路1460巷45號
公|三民第一|三民區中華三路285號
公|三民第二|三民區建工路852巷26之1號
民|建工市場|三民區建工路384巷6號
民|新生市場|三民區新民路170巷7號
民|正忠市場|三民區正忠路148號
民|建興市場|三民區建德路161號
民|十全市場|三民區遼寧二街188巷14號
民|博愛市場|三民區漢口街306號
民|民生市場|三民區瀋陽街145巷14號
民|中都市場|三民區中都街16號
民|順盛市場|三民區臥龍路52號
民|民族市場|三民區懷安街128巷11號
民|大眾市場|左營區重安路1巷18號
民|國泰市場|鼓山區九如四路725巷5號
民|永祥市場|鼓山區大榮街186巷2弄8號
民|瑞豐市場|鼓山區華榮路543號'''
M=[]
for l in OFF.split('\n'):
    t,n,ad=l.split('|'); p=door(ad); nm=n if n.endswith('市場') else n+('公有市場' if t=='公' else '市場')
    near=[(round(d_(p,e['p'])),e['g'].get('name'),e['t']) for e in E if p and (e['g'].get('amenity')=='marketplace' or re.search('市場',e['g'].get('name') or '')) and d_(p,e['p'])<220] if p else None
    M.append([nm,t,p,ad]); print(nm,ad,p and [round(v) for v in p],near)
# 民間黃昏市場與傳統市場（OpenStreetMap）
for n,la,lo,t in(('自由黃昏市場',22.67336,120.3113,'黃'),('天天新黃昏市場',22.66062,120.3214,'黃'),('大順黃昏市場',22.65182,120.32063,'黃'),('榮佑大市場',22.68054,120.32147,'黃'),('澄和黃昏市場',22.64519,120.34336,'黃'),('陽明市場',22.64762,120.34327,'民'),('富國路早市',22.66827,120.30837,'民'),('八德市場',22.63494,120.30806,'民'),('鹽埕第一公有市場',22.62492,120.28227,'公'),('鹽埕示範公有市場',22.62629,120.28179,'公'),('中正市場',22.62984,120.31214,'民'),('武廟公有市場',22.62947,120.33231,'公'),('右昌市場',22.71205,120.28855,'民'),('瑞豐夜市',22.66625,120.29937,'夜'),('內惟夜市',22.66015,120.28089,'夜'),('六合夜市',22.6324,120.30006,'夜')): M.append([n,t,T_ll2tm(lo,la),''])
# 站點
st=lambda f:[e for e in E if f(e['g']) and e['t']=='n']
sub=st(lambda g:g.get('railway')=='station' and g.get('station')=='subway'); lr=st(lambda g:g.get('railway')=='station' and g.get('station')=='light_rail'); tra=st(lambda g:g.get('railway')=='station' and g.get('network')=='臺鐵'); ent=st(lambda g:g.get('railway')=='subway_entrance')
X=collections.defaultdict(list); lost=[]
for e in ent:
    n=min(sub,key=lambda s:d_(s['p'],e['p'])); q=d_(n['p'],e['p'])
    if q<330: X[n['g']['name']].append((e['g'].get('ref') or '',e['p'],round(q)))
    else: lost.append((e['g'].get('name'),e['g'].get('ref'),round(q),n['g']['name']))
print('捷運站',len(sub),'出入口',sum(map(len,X.values())),'無出入口站',[s['g']['name'] for s in sub if s['g']['name'] not in X],'遠離車站',lost[:12])
MRT=[dict(n=s['g']['name'],ref=s['g'].get('ref'),c=s['p'],x=X.get(s['g']['name']) or [('',s['p'],0)]) for s in sub]
LRT=[dict(n=re.sub(r'^輕軌(?=鼓山站)|站$','',s['g']['name']) if s['g']['name']!='輕軌鼓山站' else '鼓山',ref=s['g'].get('ref'),c=s['p']) for s in lr]
TRA=[dict(n=s['g']['name'].replace('左營(舊城)','左營（舊城）'),c=s['p']) for s in tra]; HSR=dict(n='左營',c=T_ll2tm(120.30767,22.68724))
pickle.dump(dict(SC=SC,M=M,MRT=MRT,LRT=LRT,TRA=TRA,HSR=HSR),open('/home/claude/work/out/poi.pkl','wb')); print(len(SC),len(M),len(MRT),len(LRT),len(TRA)); print(sorted(l['ref'] for l in LRT))
