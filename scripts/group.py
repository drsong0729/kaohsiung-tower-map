# 門牌＋地號歸戶成「建案／社區」
import pickle,collections,re,datetime,statistics as st,json,sys
A,B,land,park,bld=pickle.load(open('/home/claude/work/out/raw.pkl','rb'))
FW=str.maketrans('０１２３４５６７８９－～（）ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ．','0123456789-~()ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.')
half=lambda s:re.sub(r'\s','',(s or '').translate(FW))
CN={'〇':0,'零':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
def cn(s):
    if not s: return None
    if s.isdigit(): return int(s)
    t=0;c=0
    for ch in s:
        if ch in CN: c=CN[ch]
        elif ch=='十': t+=(c or 1)*10;c=0
        elif ch=='百': t+=(c or 1)*100;c=0
        else: return None
    return t+c
def addr(s,town):
    """回傳 (路段巷弄, 號, 之N(號後), 樓, 之M(樓後))"""
    s=half(s); s=re.sub(r'^(高雄市|高雄縣)','',s); s=re.sub('^'+town,'',s)
    s=re.sub(r'^[^\d路街道巷]{1,4}里(\d+鄰)?','',s) if re.match(r'^[^\d路街道巷]{1,4}里\d+鄰',s) else s
    m=re.match(r'^(.*?)(\d+)(?:[之\-](\d+))?號(?:之(\d+))?(.*)$',s)
    if not m: return None
    street,no,z1,z2,rest=m.groups(); z=z1 or z2 or ''
    fl=None; sub=''
    m2=re.match(r'^(地下)?([一二三四五六七八九十百〇零\d]+)[樓層](?:之([\d一二三四五六七八九十]+))?',rest)
    if m2:
        fl=cn(m2.group(2)); fl=-fl if (m2.group(1) and fl) else fl
        if m2.group(3): sub=str(cn(m2.group(3)) or m2.group(3))
    return street,int(no),z,fl,sub
def roc(s):
    s=re.sub(r'\D','',s or '')
    if len(s)<6: return 0
    y,m,d=int(s[:-4])+1911,int(s[-4:-2]),int(s[-2:])
    if not(1900<y<2030 and 1<=m<=12): return 0
    return y*10000+m*100+max(1,min(d,31))
num=lambda s:float(s) if re.match(r'^-?\d+(\.\d+)?$',(s or '').strip()) else 0.0
SPECIAL=re.compile('親友|員工|共有人|特殊關係|二親等|親等|關係人|債務|急買|急賣|瑕疵|凶宅|受債權|毛胚|政府機關標|協議價購|僅有?車位|拍賣|贈與|父|母|子女|夫妻|配偶|兄|弟|姊|妹|持分|向建商|股東')
SPC=re.compile('親友|員工|共有人|特殊關係|二親等|親等間|關係人|債務|急買|急賣|凶宅|協議價購|夫妻|配偶|兄弟|姊妹|父子|母子|母女|父女|持分移轉|持分買賣')
def zone(rec):
    out=[]
    for l in land.get(rec['編號'],[]):
        z=re.sub(r'^都市[：:]','',l.get('使用分區或編定','')); z=re.sub(r'^其他[：:]','',z).strip('。 -()（）')
        out.append(z)
    return out
def lots(rec):
    o=[]
    for l in land.get(rec['編號'],[]):
        n=l.get('地號','')
        if not n or not n.strip('0'): continue
        z=l.get('使用分區或編定','')
        if re.search('道路|園道|鐵路',z): continue
        o.append((rec['鄉鎮市區'],half(l.get('土地位置','')),n))
    return o
def rec_common(r,kind):
    t=roc(r['交易年月日']); ty=r['建物型態']; ob=r['交易標的']
    if not t or '建物' not in ob and '房地' not in ob: return None
    tot=num(r['總價元']); area=num(r['建物移轉總面積平方公尺']); pa=num(r.get('車位移轉總面積平方公尺') or r.get('車位移轉總面積(平方公尺)')); pp=num(r['車位總價元']); up=num(r['單價元平方公尺'])
    fl=cn(re.sub('層$','',half(r['總樓層數']).replace('層','')))
    tf=half(r['移轉層次']); f=cn(tf.split('層')[0]) if tf and not tf.startswith(('地','見','全','騎','夾','屋','陽')) else None
    return dict(id=r['編號'],mv=r.get('移轉編號',''),k=kind,d=r['鄉鎮市區'],t=t,ty=ty,ob=ob,tot=tot,area=area,pa=pa,pp=pp,up=up,tf=fl,f=f,flr=tf,
      use=r['主要用途'],mat=r['主要建材'],done=roc(r['建築完成年月']),rm=int(num(r['建物現況格局-房'])),lv=int(num(r['建物現況格局-廳'])),ba=int(num(r['建物現況格局-衛'])),
      mg=r['有無管理組織'],pk=r['車位類別'],note=half(r['備註']),main=num(r.get('主建物面積')),aux=num(r.get('附屬建物面積')),bal=num(r.get('陽台面積')),ele=r.get('電梯',''),
      q=r['交易筆棟數'],cancel=bool((r.get('解約情形') or '').strip()),name=(r.get('建案名稱') or '').strip(),bd=half(r.get('棟及號','')),src=r['_src'],raw=half(r['土地位置建物門牌']))
R=[]
for r in A.values():
    x=rec_common(r,'a')
    if not x: continue
    ad=addr(r['土地位置建物門牌'],r['鄉鎮市區'])
    if not ad: continue
    x['ad']=ad; x['lots']=lots(r); R.append(x)
P=[]
for r in B.values():
    x=rec_common(r,'b')
    if not x: continue
    x['ad']=None; x['lots']=lots(r); P.append(x)
print('sale',len(R),'presale',len(P))
pickle.dump((R,P),open('/home/claude/work/out/rec.pkl','wb'),protocol=5)
