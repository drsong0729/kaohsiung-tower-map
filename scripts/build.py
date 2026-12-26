import sys,os; sys.path.insert(0,'/home/claude/work/scripts')
from core import *
C=pickle.load(open('/home/claude/work/out/coords.pkl','rb')); ON=pickle.load(open('/home/claude/work/out/osm_names.pkl','rb')); PO=pickle.load(open('/home/claude/work/out/police.pkl','rb')); SH=collections.defaultdict(int); F3=pickle.load(open('/home/claude/work/out/foot3.pkl','rb'))
for s in pickle.load(open('/home/claude/work/out/shelter.pkl','rb')):
    if s.get('ad') and s.get('fl'): k=(s['d'],s['ad'][0],s['ad'][1]); SH[k]=max(SH[k],int(s['fl']))
FIX={'美術1?院':'美術1号院','美術1號院':'美術1号院','鑫?':'鑫悅','鉑愛?':'鉑愛悦','鉑愛悅':'鉑愛悦','祥城祥城':'祥城','?閣':'龍騰丽閣','?讀時代':'悦讀時代','?埕':'滙埕','?揚?光河':'銳揚悅光河','森?':'森悅','仰德?':'仰德喆','淞\uf6e2曜':'淞の曜','常?':'常悅','中山鉑?':'中山鉑悅','築?':'築悅','幸福居華?':'幸福居華廈'}
seed={}
for part in open('/home/claude/work/raw/seed.txt').read().split('\n'):
    if '::' in part:
        d,rest=part.split('::',1)
        for x in rest.split(';'):
            if '|' in x: a,n=x.split('|',1); seed[(d.strip(),a.strip().rstrip('號'))]=n.strip()
LV={('左營區','果峰街4巷9'):'果貿聯合',('左營區','翠華路581'):'果貿聯合',('三民區','民族一路1112'):'美麗夏威夷',('左營區','民族一路1112'):'美麗夏威夷',('左營區','大中二路715'):'開遠諾金',('左營區','勵志中街22'):'NeXT21',('左營區','重化街98'):'歐洲香榭',('左營區','文強路316'):'捷運純品',('左營區','博愛四路255'):'鉑愛悦',('左營區','博愛四路261'):'鉑愛悦',('左營區','緯六路185'):'合群新城愛區',('左營區','菜公一路90巷11'):'自由捷境'}
WEB={}
if os.path.exists('/home/claude/work/raw/webnames.json'): WEB={tuple(k.split('::')):v for k,v in json.load(open('/home/claude/work/raw/webnames.json')).items()}
ALIAS_EARLY=1
g2k=collections.defaultdict(list)
for k,v in LK.items(): g2k[v[0]].append(k)
g2bc=collections.defaultdict(list)
for j,gi in bc2g.items(): g2bc[gi].append(j)
raw_name={}
for k,v in pn.items(): raw_name[k]=collections.Counter(re.sub(r'\s+',' ',x['name']).strip() for x in v).most_common(1)[0][0]
def nice(n):
    n=FIX.get(nn(n),n); n=FIX.get(n,n); n=re.sub(r'^[?鋭]揚','銳揚',n); return re.sub(r'^["「『]|["」』]$','',n).strip()
def tl(x):
    m=re.search(r'(\d+)[~～](\d+)號',x); return x if not m else x.replace(m[0],f"{m[1]}{'之' if int(m[2])<int(m[1]) else '至'}{m[2]}號")
def dlabel(b): return tl(f"{b[1]}{b[2]}號" if not (len(b)>3 and b[3]) else f"{b[1]}{b[2]}之{b[3]}號")
def windows(rs,ps):
    a=[r for r in rs if ok(r) and not special(r) and not dup(r)]; p=[r for r in ps if ok(r) and not special(r)]
    vr=[sum(r['t']>=t for r in a) for t in T0]; vp=[sum(r['t']>=t for r in p) for t in T0]
    pr=[avg([r for r in a+p if r['t']>=t]) for t in T0]; return vr,vp,pr
ALIAS={('三民區','FOCUS'):('三民區','郡都FOCUS'),('左營區','鑫高鐵3'):('左營區','鑫高鐵Ⅲ'),('三民區','開遠MAX'):('三民區','MAX'),('三民區','城揚KS1'):('三民區','KS1')}
for a,b in ALIAS.items():
    if a in pn and b in pn: pn[b]=pn[b]+pn.pop(a); LK.pop(a,None)
BC=[b for b in BC]
for b in BC:
    if (b['d'],b['n']) in ALIAS: b['n']=ALIAS[(b['d'],b['n'])][1]
OUT=[]; TR={}
def notes(r):
    n=re.sub(r'\s+','',r['note'] or ''); n=re.sub('預售屋、或土地及建物分件登記案件[;；]?','',n); return n.strip(';；,，、')[:42]
def tx(rs,ps,bases):
    dl=[]; di={}; nt=[]; ni={}; rows=[]
    def D(r):
        a=r['ad']
        if not a: return -1
        l=tl(f"{a[0]}{a[1]}{'之'+str(a[2]) if a[2] else ''}號")
        if l not in di: di[l]=len(dl); dl.append(l)
        return di[l]
    for r in sorted(rs+ps,key=lambda r:-r['t']):
        if not ok(r) or dup(r): continue
        n=notes(r); x=-1
        if n and r['t']>=20210101:
            if n not in ni: ni[n]=len(nt); nt.append(n)
            x=ni[n]
        fl=(1 if special(r) else 0)|(2 if r['k']=='b' else 0)|(4 if hand(r) else 0)|(8 if unsplit(r) else 0)|(16 if store(r) else 0)
        sub=(r['ad'][4] if r['ad'] else '') or (r['bd'] if r['k']=='b' else '') or ''
        rows.append([r['t']-19110000,D(r),(r['ad'][3] if r['ad'] else None) or r['f'] or 0,str(sub)[:12],r['rm'] or 0,r['lv'] or 0,r['ba'] or 0,round(r['area']/PG*100),round((r['pa'] or 0)/PG*100),round(r['tot']/1e4,1) if r['tot']%1e4 else int(r['tot']/1e4),round((r['pp'] or 0)/1e4),round((r['up'] or 0)*PG/100),fl,x])
    return {'d':dl,'n':nt,'r':rows}
ST={'鋼骨鋼筋混凝土':'SRC','鋼筋混凝土':'RC','鋼骨':'SC','加強磚':'加強磚造'}
def mat(rs):
    c=collections.Counter()
    for r in rs:
        for k,v in ST.items():
            if k in (r['mat'] or ''): c[v]+=1; break
    return c.most_common(1)[0][0] if c else ''
def finish(o,rs,ps,ids):
    vr,vp,pr=windows(rs,ps); allr=[r for r in rs+ps if ok(r)]
    o.update(vr=vr,vp=vp,pr=[x[0] for x in pr],pn=[x[1] for x in pr],px=[x[2] for x in pr])
    ly,n=layouts([r for r in rs if ok(r)] if len(rs)>=8 or not ps else allr); o['ly']=ly; o['lyn']=n
    p,c=pubratio([r for r in rs if ok(r)] or allr); o['pub']=p; o['pubn']=c
    o['fac'],o['facn']=facilities(ids); z=zone_text(ids); o['z']=[a for a,b in z if b>=.15*z[0][1]] if z else []
    o['last']=max((r['t'] for r in allr),default=0); o['n']=len([r for r in allr if not dup(r)])
def make_group(i,g):
    bc=[BC[j] for j in g2bc.get(i,())]; ks=g2k.get(i,[]); ps=[x for k in ks for x in pn[k]]; rs=g['recs']; ids=[r['id'] for r in rs]
    cnt=collections.Counter((r['ad'][0],r['ad'][1],r['ad'][2]) for r in rs if r['ad']); mb=max(g['bases'],key=lambda b:(cnt.get((b[1],b[2],b[3] if len(b)>3 else ''),0),-b[2]))
    o={'id':md(f"{g['d']}{mb[1]}{mb[2]}"),'d':g['d'],'addr':dlabel(mb),'nb':len(g['bases']),'s':0,'gi':i}
    name=src=''
    for b in g['bases']:
        k=(b[0],f'{b[1]}{b[2]}')
        if k in WEB: name,src=WEB[k],'w'; break
    if not name and ks: k=max(ks,key=lambda k:len(pn[k])); name,src=nice(raw_name[k]),'r'
    if not name and bc: name,src=nice(bc[0]['建案名稱']),'r'
    if not name:
        for b in g['bases']:
            if (b[0],f'{b[1]}{b[2]}') in LV: name,src=LV[(b[0],f'{b[1]}{b[2]}')],'m'; break
    if not name:
        for b in g['bases']:
            if (b[0],f'{b[1]}{b[2]}') in seed: name,src=seed[(b[0],f'{b[1]}{b[2]}')],'s'; break
    if not name and i in PO: name,src=PO[i],'p'
    if not name and i in ON: name,src=ON[i][0],'o'
    o['name']=name; o['ns']=src
    x=unitinfo(g); tfs=collections.Counter(r['tf'] for r in rs if r['tf']); o['f']=tfs.most_common(1)[0][0] if tfs else None; o['f2']=[k for k,v in tfs.items() if v>=max(3,.12*len(rs)) and k!=o['f']]
    sb=max([SH.get((b[0],b[1],b[2]),0) for b in g['bases']]+[0]); pb=base_floor(ids); o['b']=max(sb,pb); o['bs']='避難' if sb>=pb and sb else ('車位' if pb else '')
    dn=collections.Counter(r['done'] for r in rs if r['done']); o['t']=dn.most_common(1)[0][0] if dn else 0
    o['m']=mat(rs); own=[b for b in bc if b['u']]
    su=share_units(rs)
    if own: o['u']=sum(b['u'] for b in own) if len({b['n'] for b in own})==len(own) and len(own)<3 else own[0]['u']; o['us']='o'
    elif x and x['est']:
        e=x['est']+x['f1']; o['u']=e if x['obs']/max(1,x['est'])>.6 or not su or not .5<su/e<2 else round((e+su)/2); o['us']='e'
    else: o['u']=su; o['us']='e'
    o['obs']=(x['obs'] if x else 0); o['f1']=x['f1'] if x else 0; o['U']=x['U'] if x else 0
    o['doors']=[[tl(f"{k[0]}{k[1]}{'之'+str(k[2]) if k[2] else ''}號"),v[0],v[1]] for k,v in sorted(x['doors'].items(),key=lambda z:(z[0][0],z[0][1]))][:60] if x else []
    fr=F3.get(i); ob=(x['obs']+x['f1']) if x else 0; o['dn']=o['n1']=0
    if fr and fr['units']>=max(4,.85*ob):       # 官方門牌（115 年）：戶數、一樓門牌、各棟每層戶數
        o['dn']=fr['units']; o['n1']=fr['n1']
        if o['us']!='o': o['u']=fr['units']; o['us']='d'
        if fr['tw'] and sum(t[1] for t in fr['tw']): o['U']=sum(t[1] for t in fr['tw']); o['doors']=[[f"{t[0][0][0]}{t[0][0][1]}號"+(f"等 {t[3]} 個門牌" if t[3]>1 else ''),t[1],t[2]] for t in sorted(fr['tw'],key=lambda t:-t[4])][:40]; o['obs']=-1
    o['bd']=builder(bc[0]['起造人']) if bc else ''; o['pu']=(bc[0]['主要用途'] if bc else '')[:40]; o['lic']=bc[0]['建造執照'] if bc else ''
    finish(o,rs,ps,ids+[p['id'] for p in ps]); return o,tx(rs,ps,g['bases'])
def make_pre(k,ps,bc):
    o={'id':md(k[0]+k[1]),'d':k[0],'s':1,'name':nice(raw_name.get(k) or bc[0]['建案名稱']),'ns':'r','nb':0,'gi':None}
    st_=bc[0]['坐落街道'] if bc else (collections.Counter(re.sub(r'\d.*$','',(x['raw'] or '').replace('高雄市','').replace(k[0],'')) for x in ps).most_common(1)[0][0] if ps else ''); o['addr']=re.sub(r'\s','',st_)[:24]
    tfs=collections.Counter(x['tf'] for x in ps if x['tf']); o['f']=tfs.most_common(1)[0][0] if tfs else None; o['f2']=[]; ids=[p['id'] for p in ps]
    o['b']=base_floor(ids); o['bs']='車位' if o['b'] else ''; o['t']=0; o['m']=mat(ps) or (mat([{'mat':bc[0]['主要建材']}]) if bc else '')
    o['u']=next((b['u'] for b in bc if b['u']),None); o['us']='o' if o['u'] else ''; o['obs']=0; o['f1']=0
    fl=collections.defaultdict(set)
    for x in ps:
        f=x['f']; 
        if f and f>1: fl[f].add(re.sub(r'\s|\d+[樓F]','',x['bd'] or '') or x['id'])
    o['U']=max((len(v) for v in fl.values()),default=0) if all(x['bd'] for x in ps) else 0; o['doors']=[]
    o['bd']=builder(bc[0]['起造人']) if bc else ''; o['pu']=(bc[0]['主要用途'] if bc else '')[:40]; o['lic']=bc[0]['建造執照'] if bc else ''; o['lots']=sorted({l for x in ps for l in x['lots']}|{l for b in bc for l in b['lots']})
    finish(o,[],ps,ids)
    if not o['z'] and bc: o['z']=[x.strip() for x in re.split(r'[，,?？、;；。]',bc[0]['使用分區']) if x.strip()][:3]
    return o,tx([],ps,[])
if __name__=='__main__':
    bcn=collections.defaultdict(list)
    for j,b in enumerate(BC): bcn[(b['d'],b['n'])].append(b)
    seen=set()
    for i,g in enumerate(G):
        o,t=make_group(i,g)
        while o['id'] in seen: o['id']=md(o['id']+str(o['t']))
        seen.add(o['id']); OUT.append(o); TR[o['id']]=t
    used=set(LK); 
    done_names={(o['d'],nn(o['name'])) for o in OUT if o['name']}
    for k,ps in pn.items():
        nk=(k[0],nn(nice(k[1]))); t0=min(x['t'] for x in ps)
        if k in used: continue
        if nk in done_names:
            q=[o for o in OUT if o['d']==k[0] and o['name'] and nn(o['name'])==nk[1]]
            if any(o['t']>=t0-10000 or o['s'] for o in q): continue
            print('同名不同案',k,t0,[(o['addr'],o['t']) for o in q])
        ty=collections.Counter(re.sub(r'\(.*','',x['ty']) for x in ps).most_common(1)[0][0]
        if ty not in('住宅大樓','華廈'): continue
        o,t=make_pre(k,ps,bcn.get(k,[])); OUT.append(o); TR[o['id']]=t; used.add(k)
    for j,b in enumerate(BC):
        k=(b['d'],b['n'])
        if k in pn or j in bc2g or k[0] not in D3 or (b['u'] or 0)<12: continue
        o,t=make_pre(k,[],[b]); OUT.append(o); TR[o['id']]=t
    ids=collections.Counter(o['id'] for o in OUT); print('total',len(OUT),'dup ids',[k for k,v in ids.items() if v>1][:5])
    d3=[o for o in OUT if o['d'] in D3]; print('三區',len(d3),collections.Counter((o['d'],o['s']) for o in d3)); print('named',sum(bool(o['name']) for o in d3),collections.Counter(o['ns'] for o in d3)); act=[o for o in d3 if o['vr'][2]+o['vp'][2]>0]; print('3年有成交',len(act),'named',sum(bool(o['name']) for o in act)); act=[o for o in d3 if o['vr'][0]+o['vp'][0]>0]; print('1年有成交',len(act),'named',sum(bool(o['name']) for o in act))
    print('地下層有值',sum(o['b']>0 for o in d3),'公設比',sum(o['pub'] is not None for o in d3),'設施',sum(bool(o['fac']) for o in d3),'分區',sum(bool(o['z']) for o in d3),'戶數',sum(bool(o['u']) for o in d3),'建商',sum(bool(o['bd']) for o in d3))
    pickle.dump((OUT,TR),open('/home/claude/work/out/built.pkl','wb'),protocol=5)
