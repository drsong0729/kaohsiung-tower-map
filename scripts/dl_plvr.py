import subprocess,zipfile,os,sys,time
OUT='/home/claude/work/raw/plvr'; os.makedirs(OUT,exist_ok=True)
jobs=[]
for y in range(115,100,-1):
    for s in (4,3,2,1):
        if y==115 and s==4: continue
        jobs.append((f'{y}S{s}',f'https://plvr.land.moi.gov.tw/DownloadSeason?season={y}S{s}&type=zip&fileName=lvr_landcsv.zip'))
hist=['20261001','20261011','20261021','20261101','20261111','20261121','20261201','20261211']
H=[(h,f'https://plvr.land.moi.gov.tw/DownloadHistory?type=history&fileName={h}') for h in hist]
H.append(('current','https://plvr.land.moi.gov.tw/Download?type=zip&fileName=lvr_landcsv.zip'))
jobs=H+jobs
for name,u in jobs:
    d=f'{OUT}/{name}'
    if os.path.exists(d+'/.ok'): continue
    os.makedirs(d,exist_ok=True); z=f'/tmp/{name}.zip'
    for att in range(4):
        r=subprocess.run(['curl','-sS','-L','-m','280','-o',z,'-w','%{http_code}',u],capture_output=True,text=True)
        try:
            zf=zipfile.ZipFile(z); names=[n for n in zf.namelist() if os.path.basename(n).lower().startswith('e_lvr_land') and '_c' not in os.path.basename(n).lower()]
            for n in names:
                open(f'{d}/{os.path.basename(n).lower()}','wb').write(zf.read(n))
            open(d+'/.ok','w').write(str(len(names)))
            print(name,'ok',len(names),os.path.getsize(z),flush=True); break
        except Exception as e:
            print(name,'retry',r.stdout,r.stderr[:100],repr(e)[:100],flush=True); time.sleep(5)
    if os.path.exists(z): os.remove(z)
    time.sleep(0.6)
print('DONE',flush=True)
