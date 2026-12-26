import json,glob,re,collections,pickle,statistics as st,sys
sys.path.insert(0,'/home/claude/work/scripts')
exec(open('/home/claude/work/scripts/group.py',encoding='utf-8').read().split("num=lambda")[0].split("A,B,land,park,bld=")[0])
src=open('/home/claude/work/scripts/group.py',encoding='utf-8').read()
i=src.index('FW='); j=src.index('def roc'); exec(src[i:j])
D3=['左營區','鼓山區','三民區']
def load():
    pts=collections.defaultdict(list)
    for f in glob.glob('/home/claude/work/raw/corp/*.json')+glob.glob('/home/claude/work/raw/corp2/*.json'):
        for x in json.load(open(f)):
            a=half(x['addr']); a=re.sub(r'^\[\d+\]','',a); m=re.match(r'^(?:高雄市|高雄縣)?(.{2,3}區)(.*)$',a)
            if not m: continue
            d=m.group(1); r=re.sub(r'^[^\d路街道]{1,4}里(\d+鄰)?','',m.group(2)) if re.match(r'^[^\d路街道]{1,4}里',m.group(2)) else m.group(2)
            p=addr(r,d)
            if p: pts[(d,p[0],p[1])].append((x['lon'],x['lat']))
    return {k:(st.median(a for a,b in v),st.median(b for a,b in v)) for k,v in pts.items()}
if __name__=='__main__':
    P=load(); print('unique door plates',len(P))
    groups,info=pickle.load(open('/home/claude/work/out/groups.pkl','rb'))
    streets=collections.defaultdict(list)
    for (d,s,n),xy in P.items(): streets[(d,s)].append((n,xy))
    ex=0;near=0;none=[]
    for g in groups:
        if g['d'] not in D3: continue
        h=[b for b in g['bases'] if b in P]
        if h: ex+=1; continue
        ok=False
        for b in g['bases']:
            c=[(abs(n-b[2]),n) for n,_ in streets.get((b[0],b[1]),[]) if n%2==b[2]%2]
            if c and min(c)[0]<=12: ok=True;break
        if ok: near+=1
        else: none.append(g)
    print('exact',ex,'near',near,'none',len(none))
    print([f"{g['d']}{g['bases'][0][1]}{g['bases'][0][2]}" for g in none[:60]])
