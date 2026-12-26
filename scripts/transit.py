import struct,glob,re,collections,json,shapefile,math,pickle
from pyproj import Transformer
T=Transformer.from_crs(3826,4326,always_xy=True)
def pts(f):
    b=open(f,'rb').read(); n=(len(b)-100); out=[]; pos=100
    for p in range(100,len(b)-27,44):
        t,=struct.unpack('<i',b[p+8:p+12]); assert t==11,(p,t)
        out.append(struct.unpack('<dd',b[p+12:p+28]))
    return out
def load(z):
    f=glob.glob(f'/home/claude/work/raw/gis/{z}/*.shp')[0]; r=shapefile.Reader(f,encoding='utf-8'); return [x.as_dict() for x in r.records()],pts(f)
if __name__=='__main__':
    rec,p=load('mrt_sta'); print(len(rec),len(p)); S=collections.defaultdict(list)
    for r,q in zip(rec,p):
        n=r['MARKNAME1']
        if '高雄' in n or '高捷' in n:
            m=re.sub(r'^(高雄捷運|高捷|高雄環狀輕軌|高雄輕軌|環狀輕軌)','',n); m=re.split(r'[_\-－]|出入口|出口',m)[0].strip(); S[m].append([round(v,6) for v in T.transform(*q)])
    ST={k:[sum(a[0] for a in v)/len(v),sum(a[1] for a in v)/len(v),len(v)] for k,v in S.items()}; print(len(ST),{k:[round(v[0],4),round(v[1],4),v[2]] for k,v in ST.items()})
    rec,p=load('tra_sta'); TR={re.sub('臺鐵|車站|站','',r['MARKNAME1']):[round(v,6) for v in T.transform(*q)] for r,q in zip(rec,p) if '高雄' in r['ADDRESS']}; print(TR)
    json.dump({'mrt':ST,'tra':TR,'exits':{k:v for k,v in S.items()}},open('/home/claude/work/out/stations.json','w'),ensure_ascii=False)
