# 把瀏覽器讀回的分段（base64）組回原檔：python3 webget.py out.bin [gz] file1 file2 ...
import sys,json,base64,re,gzip
out,*fs=sys.argv[1:]; gz=fs[0]=='gz'; fs=fs[1:] if gz else fs; s=''
for f in fs:
    t=json.load(open(f))[0]['text']; m=re.match(r'^"(.*?)"\s*(?:\n|$)',t,re.S); assert m,(f,t[:80],t[-200:]); s+=m.group(1).split('@')[0]
b=base64.b64decode(s); b=gzip.decompress(b) if gz else b; open(out,'wb').write(b); print(out,len(s),'->',len(b))
