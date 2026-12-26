/* 地圖 */
const FNT=['PingFang TC','Noto Sans TC','Noto Sans CJK TC','Microsoft JhengHei','sans-serif'],FC=t=>({type:'FeatureCollection',features:t}),pt=(p,q)=>({type:'Feature',properties:q,geometry:{type:'Point',coordinates:p}});
const circ=(x,y,r)=>{const k=1/111320,c=Math.cos(y*Math.PI/180);return close([...Array(72).keys()].map(i=>{const a=i*Math.PI/36;return[x+Math.cos(a)*r*k/c,y+Math.sin(a)*r*k]}))};
let ready=false,zf=[];
const nm=o=>(ED[o.i]&&ED[o.i].name)||o.n||o.a,named=o=>!!((ED[o.i]&&ED[o.i].name)||o.n);
function layers(){const p=PAL(),add=(o,b)=>map.addLayer(o,b),op=ms=>({duration:RM?0:ms}),src=(id,d,x)=>map.addSource(id,{type:'geojson',data:d,...x});
 zf=Z.map((z,i)=>({type:'Feature',id:i,properties:{c:z[0],d:z[1]},geometry:{type:'Polygon',coordinates:z.slice(2).map(r=>close(dec(r)))}}));
 zf.forEach((f,i)=>{const r=f.geometry.coordinates[0];let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const[x,y]of r){a=Math.min(a,x);b=Math.min(b,y);c=Math.max(c,x);d=Math.max(d,y)}f.bb=[a,b,c,d]});
 src('z',FC(zf),{tolerance:.2});src('dist',FC(G.dist.map((d,i)=>({type:'Feature',properties:{d:i},geometry:{type:'Polygon',coordinates:d.map(r=>close(dec(r)))}}))));
 const ln=a=>({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:dec(a)}});
 src('mrt',FC(G.mrt.map(ln)));src('lrt',FC(G.lrt.map(ln)));src('road',FC(G.road.map(([n,w,a])=>({...ln(a),properties:{n,w}}))));
 src('sta',FC(G.sta.map(([n,k,x,y])=>pt([x,y],{n:k=='m'?n+(n.endsWith('車站')?'':'站'):'台鐵'+n+'站',k}))));
 src('dl',FC([[120.3015,22.6865],[120.2795,22.6505],[120.327,22.6525]].map((c,i)=>pt(c,{n:DN[i]+'區',d:i}))));src('pts',FC([]));src('ring',FC([]));src('b',FC([]));
 const N=['match',['get','c'],[4,8,12],p.park,10,p.water,p.block],ZF=['match',['get','c'],...ZC.flatMap((c,i)=>[i,c]),'#ccc'];
 add({id:'zf',type:'fill',source:'z',paint:{'fill-color':N}});
 add({id:'bld',type:'fill',source:'b',minzoom:14,paint:{'fill-color':p.bld,'fill-opacity':['interpolate',['linear'],['zoom'],14,0,14.8,1]}});
 for(const id of['zplan','zpick','zring'])add({id,type:'fill',source:'z',filter:['==',['get','c'],-1],paint:{'fill-color':ZF,'fill-opacity':0,'fill-opacity-transition':op(650)}});
 add({id:'zl',type:'line',source:'z',minzoom:12.6,paint:{'line-color':p.edge,'line-width':['interpolate',['linear'],['zoom'],12.6,.3,16,1]}});
 add({id:'distl',type:'line',source:'dist',paint:{'line-color':p.dist,'line-width':['interpolate',['linear'],['zoom'],11,1,15,2]}});
 add({id:'mrtc',type:'line',source:'mrt',paint:{'line-color':p.halo,'line-width':4.5}});add({id:'mrt',type:'line',source:'mrt',paint:{'line-color':p.rail,'line-width':1.8}});
 add({id:'lrt',type:'line',source:'lrt',paint:{'line-color':p.rail,'line-width':1.4,'line-dasharray':[3,2]}});
 add({id:'ringl',type:'line',source:'ring',paint:{'line-color':p.dist,'line-width':2}});
 add({id:'stad',type:'circle',source:'sta',minzoom:12,paint:{'circle-radius':3.4,'circle-color':p.halo,'circle-stroke-color':p.rail,'circle-stroke-width':1.6}});
 add(TW);const tx=(s,x)=>({'text-font':FNT,'text-size':s,...x}),tp=(c,w=1.4)=>({'text-color':c,'text-halo-color':p.halo,'text-halo-width':w});
 add({id:'roadt',type:'symbol',source:'road',minzoom:13.2,layout:tx(11.5,{'symbol-placement':'line','text-field':['get','n'],'symbol-sort-key':['-',['get','w']],'text-letter-spacing':.12,'symbol-spacing':420,'text-padding':14}),paint:tp(p.rail)});
 add({id:'stat',type:'symbol',source:'sta',minzoom:12.7,layout:tx(12,{'text-field':['get','n'],'text-anchor':'left','text-offset':[.7,0]}),paint:tp(p.ink)});
 add({id:'pta',type:'symbol',source:'pts',minzoom:15.1,filter:['!',['get','a']],layout:tx(12,{'text-field':['get','n'],'symbol-sort-key':['get','k'],'text-anchor':'top','text-offset':[0,.35],'text-max-width':9,'text-padding':6}),paint:tp(p.rail,1.5)});
 add({id:'ptt',type:'symbol',source:'pts',minzoom:12.9,filter:['get','a'],layout:tx(['interpolate',['linear'],['zoom'],13,12,16,14],{'text-field':['get','n'],'symbol-sort-key':['get','k'],'text-anchor':'top','text-offset':[0,.35],'text-max-width':9,'text-padding':5}),paint:tp(p.ink,1.7)});
 add({id:'topt',type:'symbol',source:'pts',maxzoom:12.9,filter:['<=',['get','r'],-1],layout:tx(12.5,{'text-field':['get','n'],'symbol-sort-key':['get','k'],'text-anchor':'top','text-offset':[0,.4],'text-max-width':8,'text-padding':3}),paint:tp(p.ink,1.8)});
 add({id:'dt',type:'symbol',source:'dl',maxzoom:13.2,layout:tx(20,{'text-field':['get','n'],'text-letter-spacing':.18,'text-allow-overlap':true}),paint:tp(p.ink,2)});ready=true;labels()}
function repaint(){if(!ready)return;const p=TW.c=PAL(),s=(l,k,v)=>map.getLayer(l)&&map.setPaintProperty(l,k,v);s('bg','background-color',p.ground);s('zf','fill-color',['match',['get','c'],[4,8,12],p.park,10,p.water,p.block]);s('bld','fill-color',p.bld);s('zl','line-color',p.edge);for(const l of['distl','ringl'])s(l,'line-color',p.dist);s('mrtc','line-color',p.halo);for(const l of['mrt','lrt'])s(l,'line-color',p.rail);s('stad','circle-color',p.halo);s('stad','circle-stroke-color',p.rail);for(const[l,c]of[['roadt',p.rail],['stat',p.ink],['ptt',p.ink],['pta',p.rail],['topt',p.ink],['dt',p.ink]]){s(l,'text-color',c);s(l,'text-halo-color',p.halo)}plan()}
function labels(){if(!ready)return;const m=S.mode,tp=new Map((m?C.filter(o=>o.L&&(S.reg=='all'||o.d===S.reg)).sort((a,b)=>vol(b)-vol(a)).slice(0,9):[]).map((o,i)=>[o,i]));map.setFilter('topt',m?['<',['get','r'],9]:['==',['get','r'],-1]);map.setLayoutProperty('dt','visibility',m?'none':'visible');map.getSource('pts').setData(FC(C.filter(o=>o.L&&(!m||vol(o)>0)&&(S.reg=='all'||o.d===S.reg)).map(o=>pt([o.x,o.y],{n:nm(o)+(m?`\n${vol(o)} 件`:''),a:named(o)||m>0,r:tp.has(o)?tp.get(o):99,k:-(vol(o)*10+o.r[2]+o.p[2])}))))}
function plan(){if(!ready)return;const p=PAL(),on=S.plan&&!S.id;to('pl',on||S.id?1:0,900,io);const c=S.reg=='all'?['!=',['get','c'],0]:['==',['get','d'],S.reg],o=(l,v)=>map.setPaintProperty(l,'fill-opacity',v);
 if(on){map.setFilter('zplan',c);map.setFilter('zpick',S.pc==null?['==',['get','c'],-1]:['all',c,['==',['get','c'],S.pc]])}
 o('zplan',on?(S.pc==null?p.po:.14):0);o('zpick',on&&S.pc!=null?.95:0);$('#bPlan').setAttribute('aria-pressed',S.id?ringOn:S.plan)}
let ringOn=true;
function ring(o){if(!ready)return;const p=PAL();if(!o||!o.L){map.setPaintProperty('zring','fill-opacity',0);map.getSource('ring').setData(FC([]));return}
 const kx=Math.cos(o.y*Math.PI/180)*111320,ky=111320,ids=zf.filter(f=>{const b=f.bb,dx=Math.max(b[0]-o.x,0,o.x-b[2])*kx,dy=Math.max(b[1]-o.y,0,o.y-b[3])*ky;return dx*dx+dy*dy<25e4&&f.properties.c}).map(f=>f.id);
 map.getSource('ring').setData(FC([{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:circ(o.x,o.y,500)}}]));map.setFilter('zring',['in',['id'],['literal',ids]]);map.setPaintProperty('zring','fill-opacity',ringOn?p.po:0)}

/* 面板高度 */
const pn=$('#panel');let snap='half',yN=0;
function snapTo(s){snap=s;document.body.dataset.snap=s;const h=pn.offsetHeight,y=wide()?0:{full:0,half:Math.round(h-Math.min(h,innerHeight*.56)),peek:h-168}[s];yN=y;pn.style.setProperty('--y',y+'px');const v=wide()?0:h-y;document.documentElement.style.setProperty('--sh',v+'px');for(const e of $$('.scr'))e.style.paddingBottom=y+36+'px';if(map)map.setPadding(wide()?{left:430,top:0,right:0,bottom:0}:{left:0,right:0,top:64,bottom:Math.min(v,innerHeight*.58)})}
for(const g of $$('.grab')){let y0=0,b=0,on=0,mv=0,vy=0,ly=0,lt=0;g.addEventListener('pointerdown',e=>{if(wide())return;y0=ly=e.clientY;lt=e.timeStamp;b=yN;on=1;mv=0;vy=0});
 addEventListener('pointermove',e=>{if(!on)return;const d=e.clientY-y0;if(!mv&&Math.abs(d)<7)return;if(!mv){mv=1;pn.classList.add('drag')}vy=(e.clientY-ly)/Math.max(1,e.timeStamp-lt);ly=e.clientY;lt=e.timeStamp;pn.style.setProperty('--y',clamp(b+d,0,pn.offsetHeight-120)+'px')});
 const up=e=>{if(!on)return;on=0;if(!mv)return;pn.classList.remove('drag');const y=clamp(b+(ly-y0),0,pn.offsetHeight-120)+vy*160,h=pn.offsetHeight,a=[['full',0],['half',h-Math.min(h,innerHeight*.56)],['peek',h-168]];snapTo(a.sort((p,q)=>Math.abs(p[1]-y)-Math.abs(q[1]-y))[0][0])};addEventListener('pointerup',up);addEventListener('pointercancel',up);
 g.addEventListener('click',e=>{if(mv){e.stopPropagation();e.preventDefault();mv=0}else if(!e.target.closest('button')&&!wide())snapTo(snap=='full'?'half':'full')},true)}
const cam=(b,o={})=>{const c=map.cameraForBounds([[b[0],b[1]],[b[2],b[3]]],{padding:14});map.easeTo({center:c.center,zoom:c.zoom+(wide()?.12:.2),pitch:wide()?54:48,bearing:-17,duration:RM?0:1500,...o})};
function thumb(sg){const b=$('[aria-pressed=true]',sg),t=$('.th',sg);if(b&&t){t.style.width=b.offsetWidth+'px';t.style.transform=`translateX(${b.offsetLeft}px)`}}
const under=()=>{const b=$('#tabs [aria-selected=true]'),u=$('#tabs .ul');u.style.width=b.offsetWidth+'px';u.style.transform=`translateX(${b.offsetLeft}px)`};

/* 排行 */
const RN=()=>S.reg=='all'?'高雄':DN[S.reg]+'區',btn=(k,v,t,c)=>`<button data-k="${k}" data-v="${v}" aria-pressed="${String(c)==String(v)}">${t}</button>`;
const age=o=>{const y=Math.floor((202612-o.t)/100);return o.s?'預售':o.t?(y<1?'新成屋':`屋齡 ${y} 年`):''};
const regBar=()=>`<div class="reg">${btn('reg','all','全高雄',S.reg)}${DN.map((d,i)=>btn('reg',i,d,S.reg)).join('')}</div>`;
function pool(){let a=S.reg=='all'?ALL:C.filter(o=>o.d===S.reg);const s=S.reg=='all'?'v':S.sort,w=S.win;if(s=='v'){a=a.filter(o=>S.reg!='all'||vol(o)>0).sort((p,q)=>vol(q)-vol(p)||q.r[2]+q.p[2]-p.r[2]-p.p[2]||q.l-p.l);return S.reg=='all'?a.slice(0,100):S.ty=='p'?a.filter(o=>o.p[2]||o.s):a}
 return[...a].sort({pr:(p,q)=>q.v[w]-p.v[w],t:(p,q)=>(q.s-p.s)||q.t-p.t,u:(p,q)=>q.u-p.u,f:(p,q)=>q.f-p.f}[s])}
const rows=new Map();
function rowEl(o){let e=rows.get(o.i);if(!e){e=document.createElement('li');e.innerHTML='<button class="row" data-id><span class="no"></span><span class="nm"></span><span class="ct"></span><span class="sb"></span><span class="pr"></span><span class="br"><i></i><i class="p"></i></span></button>';$('button',e).dataset.id=o.i;rows.set(o.i,e)}return e}
function rank(){const box=$('#sList'),st=G.stat[S.reg=='all'?'高雄':RN()],w=S.win,cnt=S.ty=='r'?st.r[w]:S.ty=='p'?st.p[w]:st.r[w]+st.p[w];let h=$('#rk');
 if(!h){box.innerHTML='<div id="rk"></div><ol class="rank" id="ol"></ol><button class="more" id="more"></button><p class="cap" id="rc"></p>';h=$('#rk')}
 const mm=Math.max(...st.m.map(m=>m[1]+m[2])),n0=[12,24,36][w],L=st.m.length;
 h.innerHTML=regBar()+`<div class="opt"><div>${WN.slice(0,3).map((t,i)=>btn('win',i,t,w)).join('')}</div><div>${Object.entries(TYN).map(([k,t])=>btn('ty',k,t,S.ty)).join('')}</div></div>
 <div class="kpi"><div class="big">${fmt(cnt)}<small>件</small></div><div class="sd">${S.reg=='all'?'全高雄大樓':RN()+'大樓'}${WN[w]}成交<br>${S.ty!='p'?`中古新成屋均價 ${num(st.ra[w],1)} 萬/坪`:''}${S.ty=='all'?'，':''}${S.ty!='r'?`預售 ${num(st.pa[w],1)}${S.ty=='p'?' 萬/坪':''}`:''}</div></div>
 <div class="mon" role="img" aria-label="近三年每月成交件數">${st.m.map((m,i)=>{const v=S.ty=='r'?m[1]:S.ty=='p'?m[2]:m[1]+m[2];return`<i class="${i>=L-1-n0?'on':''}${i>=L-2?' late':''}" style="height:${Math.max(2,v/mm*100)}%" title="${m[0]/100|0} 年 ${m[0]%100} 月：${v} 件"></i>`}).join('')}</div><div class="mx"><span class="n">2023.12</span><span>每月件數，斜線為申報中</span><span class="n">2026.12</span></div><div class="lg"><span class="key" style="--c:var(--foam)">中古新成屋</span><span class="key" style="--c:var(--deep)">預售</span>${S.reg=='all'?'':`<select id="sort" aria-label="排序方式">${[['v','依成交量'],['pr','依均價'],['t','依屋齡，新到舊'],['u','依戶數'],['f','依樓高']].map(([k,t])=>`<option value="${k}"${S.sort==k?' selected':''}>${t}</option>`).join('')}</select>`}</div>`;
 const a=pool(),ol=$('#ol'),v0=Math.max(1,...a.slice(0,S.show).map(o=>vol(o))),old=new Map($$('li',ol).map(e=>[e,e.getBoundingClientRect().top])),keep=new Set;
 a.slice(0,S.show).forEach((o,i)=>{const e=rowEl(o),q=s=>$(s,e),v=vol(o),r=S.ty=='p'?0:o.r[w],p=S.ty=='r'?0:o.p[w];q('.no').textContent=i+1;q('.nm').textContent=nm(o);q('.nm').className='nm'+(named(o)?'':' ad');
  q('.ct').innerHTML=`${v}<small>件</small>`;q('.sb').textContent=[(typeof o.d=='string'?o.d+'區':S.reg=='all'?DN[o.d]+'區':'')+(named(o)?o.a:''),age(o),o.f?o.f+' 樓':''].filter(Boolean).join('，');
  q('.pr').innerHTML=S.sort=='u'&&S.reg!='all'?`${num(o.u)} 戶`:o.v[w]?`${num(o.v[w],1)} 萬/坪`:'';const b=$$('.br i',e);b[0].style.width=r/v0*100+'%';b[1].style.left=r/v0*100+'%';b[1].style.width=p/v0*100+'%';ol.appendChild(e);keep.add(e)});
 for(const e of[...ol.children])if(!keep.has(e))e.remove();
 if(!RM)for(const e of keep){const t=old.get(e);if(t!=null){const d=t-e.getBoundingClientRect().top;if(Math.abs(d)>2&&Math.abs(d)<1400)e.animate([{transform:`translateY(${d}px)`},{transform:'none'}],{duration:520,easing:'cubic-bezier(.2,.75,.2,1)'})}else if(old.size)e.animate([{opacity:0},{opacity:1}],{duration:420})}
 const m=$('#more'),left=a.length-S.show;m.hidden=left<=0;m.textContent=`再看 ${Math.min(50,left)} 個（共 ${a.length} 個建案）`;
 $('#rc').innerHTML=`${S.reg=='all'?'全高雄列出前 100 名，涵蓋各行政區。':'列出內政部自 101 年起有登記成交的全部大樓與華廈。'}不計親友、員工等特殊交易；預售屋交屋時的重複登記已扣除。`}

/* 都市計畫 */
const DOC=[[['左營地區細部計畫','第四次通盤檢討（第一階段），115 年 2 月。範圍為縱貫鐵路以西、海軍區以東、北至楠梓區、南接鼓山區；依 109 年檢討資料，計畫面積 542.52 公頃、計畫人口 8 萬人。','https://urbangis.kcg.gov.tw/UBA//web_upload/PlanFile/11170/11170_電子建檔_都市計畫書.pdf'],['凹子底地區細部計畫','第五次通盤檢討，113 年 9 月至 10 月公開展覽，涵蓋高鐵左營站與捷運紅線周邊。','https://urban-web.kcg.gov.tw/KDA/web_upload/KDA05/KDA0501/本次通盤檢討內容摘要20240912173902-7.pdf']],
 [['凹子底地區細部計畫','第五次通盤檢討，113 年 9 月至 10 月公開展覽，公告地點含鼓山區公所。','https://urban-web.kcg.gov.tw/KDA/web_upload/KDA05/KDA0501/本次通盤檢討內容摘要20240912173902-7.pdf'],['原高雄市主要計畫','第三次通盤檢討，106 年 9 月 23 日發布，是各細部計畫的上位計畫。','https://urban-web.kcg.gov.tw/KDA/web_upload/KDA05/KDA0501/20180723174707-7.pdf']],
 [['灣子內、凹子底地區細部計畫','三民區分屬灣子內與凹子底等細部計畫；凹子底地區第五次通盤檢討於 113 年公開展覽，公告地點含三民區公所。','https://urban-web.kcg.gov.tw/KDA/web_upload/KDA05/KDA0501/20180723174707-7.pdf'],['原高雄市主要計畫','第三次通盤檢討，106 年 9 月 23 日發布，是各細部計畫的上位計畫。','https://urban-web.kcg.gov.tw/KDA/web_upload/KDA05/KDA0501/20180723174707-7.pdf']]];
const KY=['road','res','com','sch','park','ind','pub','sq','agr','mkt','riv','util','tomb'];
function planV(){if(S.reg=='all'){S.reg=0;goReg()}const A=G.area[RN()],L=KY.map((k,i)=>[i,A[k]||0]).filter(x=>x[0]&&x[1]>=.5).sort((a,b)=>b[1]-a[1]),T=L.reduce((s,x)=>s+x[1],0),m=L[0][1];
 $('#sList').innerHTML=`<div class="reg">${DN.map((d,i)=>btn('reg',i,d,S.reg)).join('')}</div><div class="strip" aria-hidden="true">${L.map(([i,v])=>`<i style="flex-grow:${v};background:${ZC[i]}"></i>`).join('')}</div>
 <ul class="zn${S.pc!=null?' pick':''}">${L.map(([i,v])=>`<li><button data-z="${i}" aria-pressed="${S.pc==i}"><span class="sw" style="background:${ZC[i]}"></span><span>${ZN[i]}</span><span class="ha">${num(v,v<10?1:0)} 公頃</span><span class="n">${fmt(v/T*100,1)}%</span><span class="br"><i style="width:${v/m*100}%;background:${ZC[i]}"></i></span></button></li>`).join('')}</ul>
 <p class="cap">點任一分區，地圖只留下該分區；再點一次還原。面積由國土管理署分區圖在行政區界內量測，不含計畫道路，僅供參考。${S.reg===0?'左營的機關用地以海軍軍區為主。':''}</p>
 <h2>住宅區與商業區的容許強度</h2><table><thead><tr><th>分區</th><th>建蔽率</th><th>容積率</th></tr></thead><tbody>${Object.entries(FAR).map(([k,v])=>`<tr><td>${fullZ(k)}</td><td class="n">${v[0]}%</td><td class="n">${v[1]}%</td></tr>`).join('')}</tbody></table>
 <p class="cap">依都市計畫法高雄市施行細則第 20 條附表二（115 年 6 月 1 日修正發布）。細部計畫另有規定時從其規定。</p>
 <h2>${RN()}適用的主要計畫案</h2><ul class="doc">${DOC[S.reg].map(([a,b,u])=>`<li><b>${a}</b>${b} <a href="${encodeURI(u)}" target="_blank" rel="noopener">計畫文件</a></li>`).join('')}</ul>`}
function info(){$('#sList').innerHTML=`<h2 style="margin-top:20px">資料從哪裡來</h2><ul class="doc">
 <li><b>成交、樓層、格局、坪數、公設、使用分區</b>內政部不動產交易實價查詢服務網開放資料，101 年第 3 季至 115 年 12 月 21 日發布批次；買賣登記到 115 年 12 月 10 日。</li>
 <li><b>預售建案、建商、總戶數</b>內政部預售屋備查資料。沒有備查的建案不顯示建商。</li>
 <li><b>都市計畫分區</b>內政部國土管理署全國土地使用分區資料查詢系統。圖面為參考，申請建築請以都發局核發的分區證明為準。</li>
 <li><b>底圖、建物輪廓、門牌位置</b>內政部國土測繪中心。</li><li><b>地下樓層</b>高雄市防空疏散避難設施清冊（111 年）與實價登錄車位樓層，取較深者。</li>
 <li><b>社區名稱</b>依序採用預售登記案名、內政部查詢網簡稱、高雄市警察局防空避難設施清冊（111 年）的建築物名稱、© OpenStreetMap 貢獻者（ODbL），少數以公開網頁查證。查不到名稱的以門牌顯示，可自行補上。</li></ul>
 <h2>數字怎麼算</h2><ul class="doc"><li><b>成交量</b>買賣加預售，按交易日計。親友、員工等特殊關係交易與解約案不計；預售屋交屋時會再登記一次，已逐筆比對日期與總價後扣除。</li>
 <li><b>均價</b>內政部單價換算成每坪，取平均。店面、特殊交易不計；含車位但沒拆出車位價的案件會讓單價偏低，只在沒有其他案件時才採用。</li>
 <li><b>總戶數與每層戶數</b>有備查的用官方數字，其餘由歷年成交門牌與土地持分推估。以 285 個有官方戶數的建案驗證，中位誤差 0.4%，八成落在正負 20% 內。</li>
 <li><b>電梯數</b>沒有官方開放資料，點進建案後按「補充資料」填入，梯戶比會自動算出。</li><li><b>最近一兩個月</b>買賣登記後 30 日內才申報，件數會再增加。</li></ul>
 <p class="cap">本站整理公開資料供參考，實際情形以政府登記與現場為準。</p>`}
function list(){if(S.tab!='rank')rows.clear();S.tab=='rank'?rank():S.tab=='plan'?planV():info()}
