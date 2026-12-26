# 分棟建物框（BUILDX）與無文字底圖（EMAPX99），只抓建案周邊
import sys,pickle,time; sys.path.insert(0,'/home/claude/work/scripts')
from tiles import *; from geo_common import *
C=pickle.load(open('/home/claude/work/out/coords.pkl','rb')); z=19; r=75; T=set()
for x,y in {(round(a),round(b)) for c in C.values() for a,b in [p for _,p in c['pts']]+[c['xy']]}:
    x0,y0=ll2t(*T_tm2ll(x-r,y+r),z); x1,y1=ll2t(*T_tm2ll(x+r,y-r),z)
    for a in range(int(x0),int(x1)+1):
        for b in range(int(y0),int(y1)+1): T.add((a,b))
T=sorted(T); pickle.dump(T,open('/home/claude/work/out/bx_T.pkl','wb'))
for l in('BUILDX','EMAPX99'):
    t=time.time(); print(l,len(T),fetch(l,z,T,4),round(time.time()-t),flush=True)
for l in('BUILDX','EMAPX99'): print('retry',l,fetch(l,z,T,3),flush=True)
