# 高雄市 115 年門牌坐標（民政局開放資料，三區）→ out/doors.pkl
# 每個門牌號：(x,y,里,鄰,門牌數,一樓門牌數,最高樓層,標準層戶數)；戶數以每一筆門牌計
import pickle
L=open('/home/claude/work/raw/web/doors.txt',encoding='utf-8').read().split('\n'); VL=L[0].split('|')[1].split(',')
D={'2':'鼓山區','3':'左營區','5':'三民區'}; P={}
for l in L[1:]:
    d,s,r=l.split('|'); px=py=0
    for q in r.split(';'):
        n,x,y,v,ln,k,g,mf,ty=q.split(','); px+=int(x); py+=int(y); a=n.split('-')
        P[(D[d],s,int(a[0]),a[1] if len(a)>1 else '')]=(px/2,py/2,VL[int(v)][1:],int(ln),int(k),int(g),int(mf),int(ty))
pickle.dump((P,VL),open('/home/claude/work/out/doors.pkl','wb')); print('doors',len(P))
