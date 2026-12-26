# 學校配色：相鄰學區用不同顏色（寫入 p.json 的 c）
import pickle,json,collections
from shapely.ops import unary_union
def run():
    SZ=pickle.load(open('/home/claude/work/out/szone.pkl','rb')); p='/home/claude/work/site/data/p.json'; d=json.load(open(p)); nm={(f[0],f[1]):i for i,f in enumerate(d['f'])}; col={}
    for lv in 'ej':
        A=collections.defaultdict(list)
        for names,gs in SZ[lv]:
            for n in names: A[n]+=gs
        G={n:unary_union([g.buffer(12) for g in v]) for n,v in A.items()}; N=sorted(G,key=lambda n:-G[n].area); c={}
        for n in N:
            used=collections.Counter(c[m] for m in c if G[n].intersects(G[m])); free=[k for k in range(8) if k not in used] or [min(range(8),key=lambda k:used[k])]; tot=collections.Counter(c.values()); c[n]=min(free,key=lambda k:(tot[k],k))
        for n,k in c.items(): col[nm[(lv,n)]]=k
    d['c']=col; json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
if __name__=='__main__': run()
