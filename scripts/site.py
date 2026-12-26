import os,json,re
S='/home/claude/work/src/'; D='/home/claude/work/site/'
sz={k:os.path.getsize(D+f'data/{k}.json') for k in 'gcfzkp'}
css=open(S+'style.css').read(); body=open(S+'body.html').read(); js=''.join(open(S+f'{i}.js').read()+'\n' for i in('app1','app2','app4','pdf','report','app3')).replace('__SIZES__',json.dumps(sz))
h=f'''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><title>高雄大樓地圖</title>
<meta name="claude:search" content="高雄左營、鼓山、三民三區大樓建案的立體地圖與實價登錄查詢。可看全高雄與各區成交量排行，點進建案看樓層、格局坪數、公設比、戶數、均價走勢、成交明細，並疊上都市計畫分區、國小國中學區；每個建案算出到學校、市場、捷運、輕軌、台鐵、高鐵與國道入口的步行與開車距離時間。可切換深色淺色、旋轉俯仰，並輸出 PDF 報告。白色建築模型風格，大樓依完工年份長出。又名社區成交排行、實價登錄地圖、建案圖鑑。">
<script>try{{const t=localStorage.getItem('kh-th');if(t)document.documentElement.dataset.theme=t}}catch{{}}</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@300;500;600&family=Chiron+Sung+HK:wght@500..700&display=swap">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/maplibre-gl@5.24.1/dist/maplibre-gl.css">
<style>
{css}</style></head><body>
{body}
<script src="https://cdn.jsdelivr.net/npm/maplibre-gl@5.24.1/dist/maplibre-gl.js"></script>
<script>
{{
{js}}}
</script></body></html>
'''
open(D+'index.html','w').write(h); print('index.html',len(h.encode())//1024,'KB',sz)
