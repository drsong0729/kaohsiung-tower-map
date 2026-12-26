import sys; sys.path.insert(0,'/home/claude/work/scripts')
from tiles import *
z=19; x0,y0=ll2t(120.2785,22.6685,z); x1,y1=ll2t(120.3005,22.6445,z)
T=[(x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)]
t=time.time(); print(len(T),fetch('EMAP98',z,T,5),round(time.time()-t))
