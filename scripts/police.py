# 高雄市警察局 111 年防空疏散避難設施（全市版）：建築物名稱 → 建案
import csv,re,pickle,collections,sys,math; sys.path.insert(0,'/home/claude/work/scripts')
from units import G,clean
from geo_common import T_ll2tm
src=open('/home/claude/work/scripts/group.py').read(); ns={'re':re,'collections':collections}
i0=src.index('FW=str.maketrans'); i1=src.index('def roc(s):'); exec(compile(src[i0:i1],'grp','exec'),ns); addr=ns['addr']; half=ns.get('half',lambda x:x)
C=pickle.load(open('/home/claude/work/out/coords.pkl','rb')); D3=('左營區','鼓山區','三民區')
BAD=re.compile(r'一般建築|民宅|透天|^住宅$|住家|公寓$|國小|國中|高中|中學|大學|學校|幼兒|幼稚|醫院|診所|公司$|工廠|銀行|郵局|分局|派出所|市政府|公所|活動中心|旅館|飯店|商旅|汽車旅館|超市|市場|停車場|加油站|教會|寺$|宮$|廟$|圖書館|捷運|車站|營區|海軍|林家|^\d|補習|水利局|公廁|里辦|辦公室|宿舍|餐廳|健身|KTV|商場|百貨|家樂福|大潤發|全聯|銀櫃|好樂迪|體育|游泳|法院|監理|稅|戶政|地政|消防|衛生所|殯|納骨|倉庫|華廈$|大樓$|大廈$')
def ok(n):
    if len(n)<2: return False
    if n in('華廈','大樓','大廈','公寓','社區','集合住宅','住宅大樓','店面','空屋','商業大樓','辦公大樓'): return False
    m=BAD.search(n)
    if m and not(m[0] in('華廈','大樓','大廈') and len(n)>3): return False
    return True
rows=list(csv.DictReader(open('/mnt/user-data/uploads/d18e8989-33753bd9-725f-4292-9bd0-ef769f302e2b.csv',encoding='utf-8-sig')))
own=collections.defaultdict(list)
for i,g in enumerate(G):
    for b in g['bases']: own[(b[0],b[1],b[2])].append(i)
ok_pts=[(i,c['pts']) for i,c in C.items()]; grid=collections.defaultdict(list)
for i,ps in ok_pts:
    for k,a in ps: grid[(int(a[0]//60),int(a[1]//60))].append((i,a))
N=collections.defaultdict(collections.Counter); used=0; un=[]; tot=0
for r in rows:
    d=r['行政區'].strip(); n=re.sub(r'\s+','',r['建築物名稱']).strip()
    if d not in D3 and not d.endswith('區'): continue
    if not n or not ok(n): continue
    a=half(r['地址'].strip()); a=re.sub(r'之底層.*$','',a)
    try: p=addr(a if '號' in a else a+'號',d)
    except Exception: p=None
    if not p: 
        if d in D3: un.append((d,n,a)); tot+=1
        continue
    k=(d,clean(p[0]),p[1]); h=own.get(k,[])
    if d in D3: tot+=1
    if h: 
        for i in h: N[i][n]+=3
        used+=d in D3; continue
    if d not in D3: continue
    # 門牌未直接命中：以坐標找同一棟（≤18 公尺且唯一）
    try: la,lo=[float(x) for x in r['緯經度'].split(',')]; q=T_ll2tm(lo,la)
    except Exception: un.append((d,n,a)); continue
    m=collections.defaultdict(lambda:999)
    for u in(-1,0,1):
        for v in(-1,0,1):
            for i,x in grid[(int(q[0]//60)+u,int(q[1]//60)+v)]: m[i]=min(m[i],math.hypot(x[0]-q[0],x[1]-q[1]))
    s=sorted((v,i) for i,v in m.items() if G[i]['d']==d)
    if s and s[0][0]<=18 and (len(s)<2 or s[1][0]>s[0][0]*1.8+6): N[s[0][1]][n]+=1; used+=1
    else: un.append((d,n,a))
def nice(n):
    n=re.sub(r'[（(].*?[)）]$','',n); n=re.sub(r'(公寓大廈|管理委員會|管委會)$','',n) or n; return n
out={i:nice(c.most_common(1)[0][0]) for i,c in N.items()}
print('三區可用名稱',tot,'對上',used,'建案數',sum(G[i]['d'] in D3 for i in out),'全市',len(out),'未對上',len(un),un[:14])
pickle.dump(out,open('/home/claude/work/out/police.pkl','wb'))
if __name__=='__main__':
    O,_=pickle.load(open('/home/claude/work/out/built.pkl','rb')); q=[(o['name'],o['ns'],out[o['gi']],o['addr']) for o in O if o['gi'] in out and o['name'] and o['d'] in D3]
    f=lambda s:re.sub(r'大樓|大廈|華廈|社區|[\s．・·]','',s).lower(); same=[x for x in q if f(x[0]) in f(x[2]) or f(x[2]) in f(x[0]) or len(set(f(x[0]))&set(f(x[2])))>=.5*min(len(set(f(x[0]))),len(set(f(x[2]))))]
    print('已有名稱可互證',len(q),'一致',len(same)); print([x for x in q if x not in same][:46])
