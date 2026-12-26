import math,subprocess,os,sys,time
from concurrent.futures import ThreadPoolExecutor
def ll2t(lon,lat,z):
    n=2**z; r=math.radians(lat); return (lon+180)/360*n, (1-math.asinh(math.tan(r))/math.pi)/2*n
def t2ll(x,y,z):
    n=2**z; return x/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
def path(layer,z,x,y): return f'/home/claude/work/raw/tiles/{layer}/{z}/{x}_{y}.png'
def fetch(layer,z,tiles,workers=4):
    todo=[(x,y) for x,y in tiles if not os.path.exists(path(layer,z,x,y))]
    os.makedirs(f'/home/claude/work/raw/tiles/{layer}/{z}',exist_ok=True)
    # 以 curl 批次（同一連線）下載
    def job(chunk):
        cfg='\n'.join(f'url = "https://wmts.nlsc.gov.tw/wmts/{layer}/default/GoogleMapsCompatible/{z}/{y}/{x}"\noutput = "{path(layer,z,x,y)}"' for x,y in chunk)
        subprocess.run(['curl','-sS','--retry','3','--fail','-m','300','-K','-'],input=cfg,text=True,capture_output=True)
    ch=[todo[i:i+24] for i in range(0,len(todo),24)]
    with ThreadPoolExecutor(workers) as ex: list(ex.map(job,ch))
    return len(todo),sum(not os.path.exists(path(layer,z,x,y)) for x,y in tiles)
