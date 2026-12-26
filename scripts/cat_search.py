import csv,sys,re
csv.field_size_limit(10**9)
pats=[re.compile(p) for p in sys.argv[2:]]
prov=re.compile(sys.argv[1]) if sys.argv[1]!='-' else None
with open('raw/datagov_all.csv',encoding='utf-8-sig',newline='') as f:
    r=csv.DictReader(f)
    for row in r:
        if prov and not (prov.search(row['提供機關']) or prov.search(row['資料集名稱'])): continue
        t=row['資料集名稱']+' '+row['資料集描述']
        if any(p.search(t) for p in pats):
            u=row['資料下載網址'].split(';')
            print('#',row['資料集識別碼'],'|',row['資料集名稱'],'|',row['提供機關'],'|',row['檔案格式'][:40],'|',row['更新頻率'],'|',row['詮釋資料更新時間'])
            print('   ',(row['資料集描述'] or '')[:160].replace('\n',' '))
            print('   F:',(row['主要欄位說明'] or '')[:300].replace('\n',' '))
            for x in u[:3]: print('   ',x[:220])
