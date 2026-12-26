import csv,re,collections,sys,pickle,math,statistics as st
sys.path.insert(0,'/home/claude/work/scripts')
src=open('/home/claude/work/scripts/group.py',encoding='utf-8').read(); i=src.index('FW='); j=src.index('def roc'); exec(src[i:j])
F=['/mnt/user-data/uploads/e569a1c7-8343630d-1584-47b4-8b9e-eaf66755bc20_1.csv','/mnt/user-data/uploads/42db8676-089dd229-2085-4e39-b5a8-7b33bb2544a6.csv','/mnt/user-data/uploads/1e140b12-27bbaf84-8668-408e-826f-bbeb3154438d.csv']
AC={'64000020':'鼓山區','64000030':'左營區','64000050':'三民區'}
def load():
    out=[]
    for f in F:
        t=open(f,'rb').read()
        for e in('utf-8-sig','cp950'):
            try: s=t.decode(e);break
            except UnicodeDecodeError: pass
        for r in csv.DictReader(s.splitlines()):
            r={ (k or '').strip():(v or '').strip() if isinstance(v,str) else v for k,v in r.items()}
            m=re.match(r'^\s*([\d.]+)\s*[,，]\s*([\d.]+)',r.get('緯經度','')); 
            fl=[int(x) for x in re.findall(r'\d+',r.get('地下樓層數',''))]
            d=AC.get(r['AreaCode'],r['AreaCode']); a=half(r['StreetDoorPlate']); p=addr(a,d)
            out.append(dict(d=d,v=r['Village'],a=a,ad=p,lat=float(m.group(1)) if m else None,lon=float(m.group(2)) if m else None,fl=max(fl) if fl else None,raw=r.get('地下樓層數',''),cat=r['類別'],cap=r.get('可容納人數','')))
    return out
if __name__=='__main__':
    S=load(); print(len(S),collections.Counter(x['d'] for x in S)); print('no addr',[x['a'] for x in S if not x['ad']][:20]); print('no coord',sum(x['lat'] is None for x in S))
    print(collections.Counter(x['raw'] for x in S).most_common(40)); print(collections.Counter(x['cat'] for x in S).most_common(12))
    import geocode as G
    P=G.load(); D=[]
    KX=111320*math.cos(math.radians(22.66)); KY=110750
    for x in S:
        if x['ad'] and x['lat']:
            k=(x['d'],x['ad'][0],x['ad'][1])
            if k in P: D.append((math.hypot((P[k][0]-x['lon'])*KX,(P[k][1]-x['lat'])*KY),x['a'],x['d']))
    D.sort(); print('compare with NLSC',len(D),'median m',D[len(D)//2][0],'p90',D[int(len(D)*.9)][0],D[-8:])
    pickle.dump(S,open('/home/claude/work/out/shelter.pkl','wb'))
