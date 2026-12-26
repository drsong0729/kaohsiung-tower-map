import sys; sys.path.insert(0,'/home/claude/work/scripts')
from tiles import *
z=17; x0,y0=map(int,ll2t(120.238,22.7205,z)); x1,y1=map(int,ll2t(120.362,22.600,z))
T=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
print(x0,y0,x1,y1,len(T),flush=True); t=time.time(); print('EMAPX99',fetch('EMAPX99',z,T,4),round(time.time()-t),flush=True)
z=15; x0,y0=map(int,ll2t(120.238,22.7205,z)); x1,y1=map(int,ll2t(120.362,22.600,z)); T=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
print('TOWN',len(T),fetch('TOWN',z,T,3),flush=True)
z=16; x0,y0=map(int,ll2t(120.238,22.7205,z)); x1,y1=map(int,ll2t(120.362,22.600,z)); T=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
print('TOWN16',len(T),fetch('TOWN',z,T,3),flush=True)
