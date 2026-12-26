# PDF 專用字型：只留網站資料用到的字與常用字
import json,glob,os; from fontTools import subset; from fontTools.ttLib import TTFont
S='/home/claude/work/site/data/'; N='/home/claude/work/npm/node_modules/@expo-google-fonts/'
def walk(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
used=set(); names=set()
for f in [S+x+'.json' for x in('c','k','g','p')]+glob.glob(S+'t/*.json'):
    for s in walk(json.load(open(f))): used|=set(s)
src=''.join(open(f).read() for f in glob.glob('/home/claude/work/src/*')); used|=set(src)
big5=set()
for a in range(0xA4,0xC7):
    for b in list(range(0x40,0x7F))+list(range(0xA1,0xFF)):
        try: big5.add(bytes([a,b]).decode('big5'))
        except UnicodeDecodeError: pass
asc={chr(i) for i in range(32,127)}|set('·、，。；：？！（）「」『』《》—…～％＋－／°²€“”‘’①②③④⑤⑥⑦⑧⑨⑩▲▼●○■□→←')
for r in json.load(open(S+'c.json'))+json.load(open(S+'k.json')): names|=set(r['n'] or '')|set(r['a'])
def make(src_,out,chars):
    o=subset.Options(); o.layout_features=[]; o.hinting=False; o.name_IDs=[0,1,2,13,14]; o.notdef_outline=True; o.glyph_names=False; o.drop_tables+=['GSUB','GPOS','GDEF','BASE','VORG','vhea','vmtx','STAT','gasp','DSIG','meta']
    f=TTFont(src_); s=subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in chars]); s.subset(f); f.save(out); g=TTFont(out); print(os.path.basename(out),len(g.getGlyphOrder()),os.path.getsize(out)//1024,'KB',g['head'].unitsPerEm,[t for t in g.keys()]); cm=g.getBestCmap(); return [c for c in chars if ord(c) not in cm and c.isprintable()]
os.makedirs(S+'font',exist_ok=True)
A={c for c in used|big5|asc if ord(c)>=32}
print('缺字(黑體)',make(N+'noto-sans-tc/400Regular/NotoSansTC_400Regular.ttf',S+'font/sans.ttf',A)[:60])
HD_=set('全高雄市左營鼓山三民區大樓成交報告建案排行各行政近一兩年均價走勢建築格局與坪數學區生活圈公共設施土地使用周邊都市計畫明細每月件數行政區一覽住宅店面標準層配置完整清單資料來源計算方式學校使用分區容許強度預售中古新成屋說明新興苓雅前鎮鳳山楠梓仁武鳥松橋頭岡山小港')
print('缺字(宋體)',make(N+'noto-serif-tc/600SemiBold/NotoSerifTC_600SemiBold.ttf',S+'font/serif.ttf',names|asc|HD_)[:60])
make(N+'barlow-semi-condensed/500Medium/BarlowSemiCondensed_500Medium.ttf',S+'font/num.ttf',asc-set('·、，。；：？！（）「」『』《》～％＋－／①②③④⑤⑥⑦⑧⑨⑩▲▼●○■□'))
