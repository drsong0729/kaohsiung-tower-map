import csv,collections,re
from urllib.parse import urlparse
csv.field_size_limit(10**9)
c=collections.Counter()
with open('raw/datagov_all.csv',encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        for u in set(row['資料下載網址'].split(';')):
            h=urlparse(u.strip()).netloc
            if re.search('moi|nlsc|nlma|tcd|cpami|land|npa|kcg|tgos|freeway|motc|geo',h): c[h]+=1
for h,n in c.most_common(80): print(n,h)
