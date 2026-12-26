# 共用：指標計算
import pickle,collections,re,csv,statistics as st,hashlib,json,math
from units import G,info,pn,link,unitinfo,nn,plots
BC,bc2g,LK=pickle.load(open('/home/claude/work/out/bc.pkl','rb'))
_,_,land,park,bld=pickle.load(open('/home/claude/work/out/raw.pkl','rb'))
P=[x for v in pn.values() for x in v]
D3=('左營區','鼓山區','三民區'); T0=(20251211,20241211,20231211); ASOF=20261210; PG=3.305785
SPC=re.compile('親友|員工|共有人|特殊關係|二親等|親等間|關係人|債務|急買|急賣|凶宅|協議價購|夫妻|配偶|兄弟|姊妹|父子|母子|母女|父女|持分移轉|持分買賣')
key=collections.Counter((x['d'],x['t'],int(x['tot'])) for x in P)
CN={c:i for i,c in enumerate('零一二三四五六七八九')}
def cnf(s):
    if not s: return None
    m=re.search(r'地下([一二三四五六七八九十]+)',s)
    if not m: return None
    q=m[1]; return 10+CN.get(q[1:],0) if q[0]=='十' else CN.get(q)
def md(s): return hashlib.md5(s.encode()).hexdigest()[:7]
def special(r): return bool(SPC.search(r['note'] or ''))
def store(r):
    f=(r['ad'][3] if r['ad'] else None) or r['f']
    return f==1 or '店' in (r['ty'] or '') or bool(re.search('商業|店|辦公|工業|事務',r['use'] or '') and not re.search('住',r['use'] or ''))
def unsplit(r): return '車位' in (r['ob'] or '') and not(r['pp']>0 and r['pa']>0)
def hand(r): return r['k']=='a' and '預售' in (r['note'] or '')
def dup(r): return hand(r) and r['t']>=20210701 and key.get((r['d'],r['t'],int(r['tot'])),0)>0
def ok(r): return (r['tot'] or 0)>0 and '透天' not in (r['ty'] or '') and not r.get('cancel') and '建物' in (r['ob'] or '建物') and not re.match(r'^車位$',r['ob'] or '')
def avg(rs):
    v=[r for r in rs if r['up'] and not store(r)]
    if not v: return None,0,0
    s=[r for r in v if not unsplit(r)]; m=0
    if not((len(s)>=3 and len(s)>=.4*len(v)) or (s and len(s)>=.5*len(v))): s=v; m=1
    u=sorted(r['up'] for r in s); md_=u[len(u)//2]; s=[x for x in u if .4*md_<=x<=2.2*md_]
    return round(sum(s)/len(s)*PG/1e4,2),len(s),m
FAC=[('泳池','游泳池|泳池|水療|SPA|戲水'),('健身房','健身|運動|體育|韻律|瑜[珈伽]|有氧|球場|撞球|桌球'),('圖書／閱覽','圖書|閱覽|書房|閱讀'),('交誼廳','交誼|社交|會客|聯誼|接待'),('會議／多功能室','會議|集會|多功能|多目標|多用途'),('兒童遊戲室','兒童|幼兒|親子|遊戲|遊藝'),('視聽／休閒室','視聽|休閒|娛樂|KTV|歌唱|休憩|棋牌|電影'),('廚藝／宴會廳','廚|宴會|餐|吧台'),('景觀花園','花園|庭園|景觀|中庭|露台花|綠化'),('開放空間','開放空間'),('鄰里活動空間','鄰里|里民|活動中心|托育|社區服務'),('公共服務空間','公共服務|公共設施|公共使用|公共空間'),('管委會空間','管委會|管理委員會|管理會'),('管理／警衛室','管理室|管理員|警衛|守衛|保全'),('防災中心','防災中心'),('門廳大廳','門廳|大廳|門廊'),('垃圾／環保室','垃圾|環保|回收|廚餘'),('三溫暖／烤箱','三溫暖|烤箱|蒸氣'),('洗衣／曬衣','洗衣|曬衣'),('裝卸／機車停車','裝卸|機車')]
FR=[(n,re.compile(p)) for n,p in FAC]
def facilities(ids):
    t=[]; 
    for i in ids:
        for b in bld.get(i,()):
            s=b.get('主要用途') or ''
            if len(s)>6 and re.search('共有|防空|水箱|機械室|梯間|管理|游泳',s): t.append(s)
    if not t: return [],0
    j='；'.join(set(t)); return [k for k,(n,p) in enumerate(FR) if p.search(j)],len(t)
def zone_text(ids):
    c=collections.Counter()
    for i in ids:
        for l in land.get(i,()):
            s=(l.get('使用分區或編定') or '').replace('都市：','').replace('其他:','').replace('其他：','').strip()
            s=re.sub(r'[（(].*?[）)]','',s); s=re.sub(r'^非(\S+區) ; 非都市編定[：:]',r'\1',s); s=re.sub(r'[?，]','、',re.sub(r'[。．.，,、;；\s]+$','',s))
            if s and not re.search('道路|園道|鐵路|人行|綠地|^住$|^商$|^其他$|^工$|^農$',s): c[s]+=1
    return c.most_common(3)
def base_floor(ids):
    m=0
    for i in ids:
        for p in park.get(i,()):
            k=cnf(p.get('車位所在樓層'))
            if k and k<=8: m=max(m,k)
    return m
def share_units(rs):
    v=[]
    for r in rs:
        best=None
        for l in land.get(r['id'],()):
            try: a,b=float(l['權利人持分分子']),float(l['權利人持分分母']); ar=float(l['土地移轉面積(平方公尺)'] or 0)
            except: continue
            if b>1 and a>0 and a/b<.2 and not re.search('道路|園道',l.get('使用分區或編定') or ''):
                if best is None or ar>best[0]: best=(ar,a/b)
        if best and '住' in (r['use'] or '住') and not store(r): v.append(best[1])
    if len(v)<4: return None
    return round(1/(sum(v)/len(v)))
def layouts(rs):
    seen={}
    for r in rs:
        if store(r) or r['rm'] is None: continue
        a=(r['area']-r['pa'])/PG
        if a<4 or a>400: continue
        k=(r['ad'] and (r['ad'][1],r['ad'][2],r['ad'][3],r['ad'][4])) or r['id']
        if k not in seen or r['t']>seen[k][0]: seen[k]=(r['t'],min(5,r['rm']),a,r['main']/PG if r['main'] else None,r['lv'],r['ba'])
    by=collections.defaultdict(list)
    for v in seen.values(): by[v[1]].append(v)
    n=sum(map(len,by.values())); out=[]
    for k in sorted(by):
        a=sorted(x[2] for x in by[k]); m=[x[3] for x in by[k] if x[3]]; q=lambda p:a[min(len(a)-1,int(p*len(a)))]
        out.append([k,len(a),round(q(.05),1),round(st.median(a),1),round(q(.95),1),round(st.median(m),1) if m else 0])
    return out,n
def pubratio(rs):
    v=[]
    for r in rs:
        if not r['main'] or store(r): continue
        if '車位' in r['ob'] and not r['pa']: continue
        s=r['area']-r['pa']
        if s<=0: continue
        x=1-(r['main']+r['aux']+r['bal'])/s
        if .02<x<.6: v.append(x)
    return (round(st.median(v)*100,1),len(v)) if len(v)>=2 else ((round(v[0]*100,1),1) if v else (None,0))
def roc_name(b): return re.sub(r'\s','',b or '')
def builder(s):
    s=re.sub(r'\s','',s or ''); s=re.split(r'負責人|代表人|法定代理',s)[0]; return re.sub(r'[：:，,、;；（(].*$','',s)
