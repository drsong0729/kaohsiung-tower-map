/* 地圖 */
const FNT=['PingFang TC','Noto Sans TC','Noto Sans CJK TC','Microsoft JhengHei','sans-serif'],FC=t=>({type:'FeatureCollection',features:t}),pt=(p,q)=>({type:'Feature',properties:q,geometry:{type:'Point',coordinates:p}});
const circ=(x,y,r)=>{const k=1/111320,c=Math.cos(y*Math.PI/180);return close([...Array(72).keys()].map(i=>{const a=i*Math.PI/36;return[x+Math.cos(a)*r*k/c,y+Math.sin(a)*r*k]}))};
let ready=false,zf=[],sf=[];
const nm=o=>(ED[o.i]&&ED[o.i].name)||o.n||o.a,named=o=>!!((ED[o.i]&&ED[o.i].name)||o.n);
/* 設施標記：字、淺色、深色 */
const BK={e:['小','#0f7f89','#63c6ce'],j:['中','#6a4fb3','#b7a6ef'],m:['市','#9a6700','#e0b04f'],n:['夜','#8a5a7a','#d6a8c7'],r:['捷','#c8352f','#f29089'],o:['捷','#cf7a1f','#f2b36f'],l:['輕','#3a8a4b','#8fd19c'],t:['鐵','#1f4e8c','#8fb9ea'],h:['高','#c25c17','#f2a56d'],f:['國','#1c7a4d','#74c99e']},GP={r:['r','l'],t:['t','h'],f:['f'],m:['m','n'],s:['e','j']};
const SCL=[['#f7cfae','#7a5236'],['#bfe2cb','#3c6b50'],['#cbd0f4','#4a5190'],['#f5d3e2','#7d4a63'],['#f6e7a6','#7a6a2e'],['#b6dfe8','#33687a'],['#dfcdb6','#6c5a43'],['#e3e7c0','#5d6a3a']];
const bk=(k,e)=>k=='r'&&/^O/.test(e||'')?'o':k,sc=i=>SCL[(P.c&&P.c[i])||0][dark()?1:0];
function icons(){const D=dark(),put=(n,d,o)=>map.hasImage(n)?map.updateImage(n,d):map.addImage(n,d,o);for(const k in BK)for(const s of[0,1]){const c=document.createElement('canvas');c.width=c.height=44;const x=c.getContext('2d'),col=BK[k][D?2:1],pa=D?'#171a1d':'#fff';x.beginPath();x.arc(22,22,19,0,7);x.fillStyle=s?col:pa;x.fill();x.lineWidth=3;x.strokeStyle=s?pa:col;x.stroke();x.fillStyle=s?pa:col;x.font='600 23px -apple-system,"PingFang TC","Noto Sans TC","Noto Sans CJK TC","Microsoft JhengHei",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(BK[k][0],22,23.5);put((s?'s-':'b-')+k,x.getImageData(0,0,44,44),{pixelRatio:2})}
 for(const f of sf){const q=f.q;if(q.length<2)continue;const w=q.length*12,d=new ImageData(w,w),cs=q.map(i=>[1,3,5].map(j=>parseInt(sc(i).substr(j,2),16)));for(let y=0;y<w;y++)for(let x=0;x<w;x++){const c=cs[Math.floor((x+y)%w/12)],i=(y*w+x)*4;d.data.set([...c,255],i)}put('st-'+f.id,d,{pixelRatio:2})}}
const fn=i=>{const f=P.f[i],k=f[0];return k=='r'?`捷運${f[1]}${/車站$/.test(f[1])?'':'站'}`:k=='l'?`輕軌${f[1]}站`:k=='t'?(/（/.test(f[1])?`台鐵${f[1].replace('（','站（')}`:`台鐵${f[1]}站`):f[1]};
function layers(){const p=PAL(),add=(o,b)=>map.addLayer(o,b),op=ms=>({duration:RM?0:ms}),src=(id,d,x)=>map.addSource(id,{type:'geojson',data:d,...x});
 zf=Z.map((z,i)=>({type:'Feature',id:i,properties:{c:z[0],d:z[1]},geometry:{type:'Polygon',coordinates:z.slice(2).map(r=>close(dec(r)))}}));
 zf.forEach((f,i)=>{const r=f.geometry.coordinates[0];let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const[x,y]of r){a=Math.min(a,x);b=Math.min(b,y);c=Math.max(c,x);d=Math.max(d,y)}f.bb=[a,b,c,d]});
 sf=['e','j'].flatMap(l=>P[l].map(z=>({l,q:z[0],g:z[1]}))).map((z,i)=>({type:'Feature',id:i,q:z.q,properties:{l:z.l,i,k:z.q[0],s:','+z.q.join(',')+',',m:z.q.length},geometry:{type:'MultiPolygon',coordinates:z.g.map(g=>g.map(r=>close(dec(r))))}}));icons();
 src('z',FC(zf),{tolerance:.2});src('sz',FC(sf),{tolerance:.2});src('dist',FC(G.dist.map((d,i)=>({type:'Feature',properties:{d:i},geometry:{type:'Polygon',coordinates:d.map(r=>close(dec(r)))}}))));
 const ln=a=>({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:dec(a)}});
 for(const k of['mrt','lrt','tra'])src(k,FC(G[k].map(ln)));src('fwy',FC(G.fwy.map(([n,a])=>({...ln(a),properties:{n:n=='快速'?'高雄都會快速道路':'國道'+n+'號'}}))));src('road',FC(G.road.map(([n,w,a])=>({...ln(a),properties:{n,w}}))));
 src('fac',FC(P.f.map((f,i)=>pt([f[2],f[3]],{i,k:f[0],b:bk(f[0],f[4]),n:fn(i).replace(/^國道(\d+)號 /,'國道 $1 號\n'),o:'hrtflmnej'.indexOf(f[0])}))));src('rt',FC([]),{lineMetrics:true});
 src('dl',FC([[120.3015,22.6865],[120.2795,22.6505],[120.327,22.6525]].map((c,i)=>pt(c,{n:DN[i]+'區',d:i}))));src('pts',FC([]));src('sel',FC([]));src('ring',FC([]));src('b',FC([]));
 const N=['match',['get','c'],[4,8,12],p.park,10,p.water,p.block],ZF=['match',['get','c'],...ZC.flatMap((c,i)=>[i,c]),'#ccc'];
 add({id:'zf',type:'fill',source:'z',paint:{'fill-color':N}});
 add({id:'bld',type:'fill',source:'b',minzoom:14,paint:{'fill-color':p.bld,'fill-opacity':['interpolate',['linear'],['zoom'],14,0,14.8,1]}});
 for(const id of['zplan','zpick','zring'])add({id,type:'fill',source:'z',filter:['==',['get','c'],-1],paint:{'fill-color':ZF,'fill-opacity':0,'fill-opacity-transition':op(650)}});
 add({id:'sza',type:'fill',source:'sz',filter:['==',['get','l'],'-'],paint:{'fill-color':zcol(),'fill-opacity':0,'fill-opacity-transition':op(500)}});
 add({id:'szb',type:'fill',source:'sz',filter:['==',['get','l'],'-'],paint:{'fill-pattern':['concat','st-',['get','i']],'fill-opacity':0,'fill-opacity-transition':op(500)}});
 add({id:'szl',type:'line',source:'sz',filter:['==',['get','l'],'-'],layout:{'line-join':'round'},paint:{'line-color':p.halo,'line-width':['interpolate',['linear'],['zoom'],11,1,15,2.6]}});
 add({id:'szh',type:'line',source:'sz',filter:['==',['get','l'],'-'],layout:{'line-join':'round'},paint:{'line-color':p.rt,'line-width':['interpolate',['linear'],['zoom'],11,1.4,15,2.6]}});
 add({id:'zl',type:'line',source:'z',minzoom:12.6,paint:{'line-color':p.edge,'line-width':['interpolate',['linear'],['zoom'],12.6,.3,16,1]}});
 add({id:'distl',type:'line',source:'dist',paint:{'line-color':p.dist,'line-width':['interpolate',['linear'],['zoom'],11,1,15,2]}});
 const lj={'line-join':'round','line-cap':'round'};
 add({id:'fwyc',type:'line',source:'fwy',layout:lj,paint:{'line-color':p.halo,'line-width':['interpolate',['linear'],['zoom'],11,3.4,15,9]}});add({id:'fwy',type:'line',source:'fwy',layout:lj,paint:{'line-color':p.fwy,'line-width':['interpolate',['linear'],['zoom'],11,1.6,15,6]}});
 add({id:'trac',type:'line',source:'tra',paint:{'line-color':p.halo,'line-width':3.6}});add({id:'tra',type:'line',source:'tra',paint:{'line-color':p.rail,'line-width':1.6,'line-dasharray':[5,2]}});
 add({id:'mrtc',type:'line',source:'mrt',paint:{'line-color':p.halo,'line-width':4.5}});add({id:'mrt',type:'line',source:'mrt',paint:{'line-color':p.rail,'line-width':1.8}});
 add({id:'lrt',type:'line',source:'lrt',paint:{'line-color':p.rail,'line-width':1.4,'line-dasharray':[3,2]}});
 add({id:'ringl',type:'line',source:'ring',paint:{'line-color':p.dist,'line-width':2}});
 add(TW);add({id:'rtc',type:'line',source:'rt',layout:lj,paint:{'line-color':p.halo,'line-width':8,'line-opacity':.9}});add({id:'rt',type:'line',source:'rt',layout:lj,paint:{'line-width':4.4,'line-gradient':['step',['line-progress'],p.rt,1,p.rt]}});
 const tx=(s,x)=>({'text-font':FNT,'text-size':s,...x}),tp=(c,w=1.4)=>({'text-color':c,'text-halo-color':p.halo,'text-halo-width':w});
 add({id:'roadt',type:'symbol',source:'road',minzoom:13.2,layout:tx(11.5,{'symbol-placement':'line','text-field':['get','n'],'symbol-sort-key':['-',['get','w']],'text-letter-spacing':.12,'symbol-spacing':420,'text-padding':14}),paint:tp(p.rail)});
 add({id:'fwyt',type:'symbol',source:'fwy',minzoom:12,layout:tx(12,{'symbol-placement':'line','text-field':['get','n'],'text-letter-spacing':.08,'symbol-spacing':520,'text-padding':10}),paint:tp(BK.f[dark()?2:1],2)});
 add({id:'pta',type:'symbol',source:'pts',minzoom:15.1,filter:['!',['get','a']],layout:tx(12,{'text-field':['get','n'],'symbol-sort-key':['get','k'],'text-anchor':'top','text-offset':[0,.35],'text-max-width':9,'text-padding':6}),paint:tp(p.rail,1.5)});
 add({id:'ptt',type:'symbol',source:'pts',minzoom:12.9,filter:['get','a'],layout:tx(['interpolate',['linear'],['zoom'],13,12,16,14],{'text-field':['get','n'],'symbol-sort-key':['get','k'],'text-anchor':'top','text-offset':[0,.35],'text-max-width':9,'text-padding':5}),paint:tp(p.ink,1.7)});
 add({id:'topt',type:'symbol',source:'pts',maxzoom:12.9,filter:['<=',['get','r'],-1],layout:tx(12.5,{'text-field':['get','n'],'symbol-sort-key':['get','k'],'text-anchor':'top','text-offset':[0,.4],'text-max-width':8,'text-padding':3}),paint:tp(p.ink,1.8)});
 const fl=(x,z)=>tx(12,{'icon-image':['concat','b-',['get','b']],'icon-size':['interpolate',['linear'],['zoom'],11,.62,14,.84,16.5,1],'icon-padding':1,'symbol-sort-key':['get','o'],'text-field':['step',['zoom'],'',z,['get','n']],'text-optional':true,'text-variable-anchor':['left','right','top','bottom'],'text-radial-offset':1.05,'text-justify':'auto','text-max-width':8,...x});
 add({id:'fb',type:'symbol',source:'fac',minzoom:13.1,filter:['==',['get','k'],'-'],layout:fl({},14.4),paint:tp(p.ink,1.7)});add({id:'fa',type:'symbol',source:'fac',minzoom:11.3,filter:['==',['get','k'],'-'],layout:fl({},13.2),paint:tp(p.ink,1.7)});
 add({id:'fs',type:'symbol',source:'fac',filter:['==',['get','k'],'-'],layout:fl({'icon-image':['concat','s-',['get','b']],'icon-size':['interpolate',['linear'],['zoom'],11,.8,15,1.12],'icon-allow-overlap':true,'text-field':['get','n'],'text-size':12.5},0),paint:tp(p.ink,1.9)});
 add({id:'dt',type:'symbol',source:'dl',maxzoom:13.2,layout:tx(20,{'text-field':['get','n'],'text-letter-spacing':.18,'text-allow-overlap':true}),paint:tp(p.ink,2)});
 add({id:'selt',type:'symbol',source:'sel',layout:tx(['interpolate',['linear'],['zoom'],13,13,16,15],{'text-field':['get','n'],'text-anchor':'top','text-offset':[0,.35],'text-max-width':10,'text-allow-overlap':true}),paint:tp(p.ink,2)});ready=true;labels();facs()}
const zcol=()=>['match',['get','k'],...(P?[...new Set(sf.map(f=>f.q[0]))]:[]).flatMap(i=>[i,sc(i)]),'#ccc'];
function repaint(){if(!ready)return;const p=TW.c=PAL(),s=(l,k,v)=>map.getLayer(l)&&map.setPaintProperty(l,k,v);icons();s('bg','background-color',p.ground);s('zf','fill-color',['match',['get','c'],[4,8,12],p.park,10,p.water,p.block]);s('bld','fill-color',p.bld);s('zl','line-color',p.edge);s('sza','fill-color',zcol());s('szh','line-color',p.rt);s('rt','line-gradient',['step',['line-progress'],p.rt,1,p.rt]);s('fwy','line-color',p.fwy);for(const l of['distl','ringl'])s(l,'line-color',p.dist);for(const l of['mrtc','trac','fwyc','rtc','szl'])s(l,'line-color',p.halo);for(const l of['mrt','lrt','tra'])s(l,'line-color',p.rail);for(const[l,c]of[['roadt',p.rail],['fwyt',BK.f[dark()?2:1]],['fa',p.ink],['fb',p.ink],['fs',p.ink],['ptt',p.ink],['selt',p.ink],['pta',p.rail],['topt',p.ink],['dt',p.ink]]){s(l,'text-color',c);s(l,'text-halo-color',p.halo)}plan();map.triggerRepaint()}
function labels(){if(!ready)return;const m=S.mode||PRT==2,tp=new Map((m?C.filter(o=>o.L&&(S.reg=='all'||o.d===S.reg)).sort((a,b)=>vol(b)-vol(a)).slice(0,9):[]).map((o,i)=>[o,i]));map.setFilter('topt',m?['<',['get','r'],9]:['==',['get','r'],-1]);map.setLayoutProperty('dt','visibility',m||PRT?'none':'visible');map.getSource('pts').setData(FC(C.filter(o=>o.L&&(!m||vol(o)>0)&&(S.reg=='all'||o.d===S.reg)).map(o=>pt([o.x,o.y],{i:o.i,n:nm(o)+(m?`\n${vol(o)} 件`:''),a:named(o)||m>0,r:tp.has(o)?tp.get(o):99,k:-(vol(o)*10+o.r[2]+o.p[2])}))))}
/* 設施顯示：未選建案時依圖層開關，選了建案則突顯它用到的 */
function facs(){if(!ready)return;const on=[...S.fa].flatMap(g=>GP[g]);if(S.sz&&!on.includes(S.sz))on.push(S.sz);const L=S.id&&cur&&cur.d.lf?[...new Set(cur.d.lf.L.map(a=>a[1]))]:[],k=['get','k'],lit=a=>['literal',a],no=['!',['in',['get','i'],lit(L)]];
 map.setFilter('fa',['all',['in',k,lit(on.filter(x=>'rlthf'.includes(x)||x==S.sz))],no]);map.setFilter('fb',['all',['in',k,lit(on.filter(x=>'mnej'.includes(x)&&x!=S.sz))],no]);map.setFilter('fs',['in',['get','i'],lit(S.sc!=null&&!S.id?[S.sc]:L)]);const o=S.id&&L.length?.4:1;for(const l of['fa','fb']){map.setPaintProperty(l,'icon-opacity',o);map.setPaintProperty(l,'text-opacity',o)}}
const inR=(r,x,y)=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const p=r[i],q=r[j];if((p[1]>y)!=(q[1]>y)&&x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0])c=!c}return c};
const zoneOf=(o,l)=>{const w=o[l=='e'?'se':'sj']||[],h=sf.filter(f=>f.properties.l==l);return h.find(f=>f.geometry.coordinates.some(g=>inR(g[0],o.x,o.y)))||h.find(f=>f.q.join()==w.join())};
function plan(){if(!ready)return;const p=PAL(),id=S.id,on=S.plan&&!id&&!S.sz;to('pl',on||id||S.sz?1:0,900,io);const c=S.reg=='all'?['!=',['get','c'],0]:['==',['get','d'],S.reg],o=(l,v)=>map.setPaintProperty(l,'fill-opacity',v);
 if(on){map.setFilter('zplan',c);map.setFilter('zpick',S.pc==null?['==',['get','c'],-1]:['all',c,['==',['get','c'],S.pc]])}
 o('zplan',on?(S.pc==null?p.po:.14):0);o('zpick',on&&S.pc!=null?.95:0);
 const lv=S.sz,z=id&&lv?zoneOf(byId.get(id),lv):null,f=z?['==',['get','i'],z.id]:['==',['get','l'],id?'-':lv||'-'],q=dark()?.62:.8,h=S.sc!=null&&!id?['case',['in',','+S.sc+',',['get','s']],q,.13]:z?q*.8:q;
 if(lv){map.setFilter('sza',['all',f,['==',['get','m'],1]]);map.setFilter('szb',['all',f,['>',['get','m'],1]])}map.setFilter('szl',lv?f:['==',['get','l'],'-']);map.setFilter('szh',!lv?['==',['get','l'],'-']:z?f:S.sc!=null&&!id?['all',f,['in',','+S.sc+',',['get','s']]]:['==',['get','l'],'-']);o('sza',lv?h:0);o('szb',lv?h:0);
 const cur_=id?(S.sz||(ringOn?'plan':'')):S.sz||(S.plan?'plan':'');for(const b of $$('#lay [data-fill]'))b.setAttribute('aria-pressed',b.dataset.fill==cur_);$('#bLay').classList.toggle('on',!!cur_);facs()}
let ringOn=true;
function ring(o){if(!ready)return;const p=PAL(),id=o&&o.L?o.i:'';map.getSource('sel').setData(FC(id?[pt([o.x,o.y],{n:nm(o)})]:[]));map.setFilter('ptt',['all',['get','a'],['!=',['get','i'],id]]);map.setFilter('pta',['all',['!',['get','a']],['!=',['get','i'],id]]);if(!o||!o.L){map.setPaintProperty('zring','fill-opacity',0);map.getSource('ring').setData(FC([]));return}
 const kx=Math.cos(o.y*Math.PI/180)*111320,ky=111320,ids=zf.filter(f=>{const b=f.bb,dx=Math.max(b[0]-o.x,0,o.x-b[2])*kx,dy=Math.max(b[1]-o.y,0,o.y-b[3])*ky;return dx*dx+dy*dy<25e4&&f.properties.c}).map(f=>f.id),on=ringOn&&!S.sz;
 map.getSource('ring').setData(FC(on?[{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:circ(o.x,o.y,500)}}]:[]));map.setFilter('zring',['in',['id'],['literal',ids]]);map.setPaintProperty('zring','fill-opacity',on?p.po:0)}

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
 return[...a].sort({w:(p,q)=>(p.w||9e9)-(q.w||9e9),pr:(p,q)=>q.v[w]-p.v[w],t:(p,q)=>(q.s-p.s)||q.t-p.t,u:(p,q)=>q.u-p.u,f:(p,q)=>q.f-p.f}[s])}
const rows=new Map();
function rowEl(o){let e=rows.get(o.i);if(!e){e=document.createElement('li');e.innerHTML='<button class="row" data-id><span class="no"></span><span class="nm"></span><span class="ct"></span><span class="sb"></span><span class="pr"></span><span class="br"><i></i><i class="p"></i></span></button>';$('button',e).dataset.id=o.i;rows.set(o.i,e)}return e}
function rank(){const box=$('#sList'),st=G.stat[S.reg=='all'?'高雄':RN()],w=S.win,cnt=S.ty=='r'?st.r[w]:S.ty=='p'?st.p[w]:st.r[w]+st.p[w];let h=$('#rk');
 if(!h){box.innerHTML='<div id="rk"></div><ol class="rank" id="ol"></ol><button class="more" id="more"></button><p class="cap" id="rc"></p>';h=$('#rk')}
 const mm=Math.max(...st.m.map(m=>m[1]+m[2])),n0=[12,24,36][w],L=st.m.length;
 h.innerHTML=regBar()+`<div class="opt"><div>${WN.slice(0,3).map((t,i)=>btn('win',i,t,w)).join('')}</div><div>${Object.entries(TYN).map(([k,t])=>btn('ty',k,t,S.ty)).join('')}</div></div>
 <div class="kpi"><div class="big">${fmt(cnt)}<small>件</small></div><div class="sd">${S.reg=='all'?'全高雄大樓':RN()+'大樓'}${WN[w]}成交<br>${S.ty!='p'?`中古新成屋均價 ${num(st.ra[w],1)} 萬/坪`:''}${S.ty=='all'?'，':''}${S.ty!='r'?`預售 ${num(st.pa[w],1)}${S.ty=='p'?' 萬/坪':''}`:''}</div></div>
 <div class="mon" role="img" aria-label="近三年每月成交件數">${st.m.map((m,i)=>{const v=S.ty=='r'?m[1]:S.ty=='p'?m[2]:m[1]+m[2];return`<i class="${i>=L-1-n0?'on':''}${i>=L-2?' late':''}" style="height:${Math.max(2,v/mm*100)}%" title="${m[0]/100|0} 年 ${m[0]%100} 月：${v} 件"></i>`}).join('')}</div><div class="mx"><span class="n">2023.12</span><span>每月件數，斜線為申報中</span><span class="n">2026.12</span></div><div class="lg"><span class="key" style="--c:var(--foam)">中古新成屋</span><span class="key" style="--c:var(--deep)">預售</span>${S.reg=='all'?'':`<select id="sort" aria-label="排序方式">${[['v','依成交量'],['pr','依均價'],['t','依屋齡，新到舊'],['u','依戶數'],['f','依樓高'],['w','依捷運步行距離']].map(([k,t])=>`<option value="${k}"${S.sort==k?' selected':''}>${t}</option>`).join('')}</select>`}</div>`;
 const a=pool(),ol=$('#ol'),v0=Math.max(1,...a.slice(0,S.show).map(o=>vol(o))),old=new Map($$('li',ol).map(e=>[e,e.getBoundingClientRect().top])),keep=new Set;
 a.slice(0,S.show).forEach((o,i)=>{const e=rowEl(o),q=s=>$(s,e),v=vol(o),r=S.ty=='p'?0:o.r[w],p=S.ty=='r'?0:o.p[w];q('.no').textContent=i+1;q('.nm').textContent=nm(o);q('.nm').className='nm'+(named(o)?'':' ad');
  q('.ct').innerHTML=`${v}<small>件</small>`;q('.sb').textContent=[(typeof o.d=='string'?o.d+'區':S.reg=='all'?DN[o.d]+'區':'')+(named(o)?o.a:''),age(o),o.f?o.f+' 樓':''].filter(Boolean).join('，');
  q('.pr').innerHTML=S.sort=='u'&&S.reg!='all'?`${num(o.u)} 戶`:S.sort=='w'&&S.reg!='all'?(o.w?`捷運 ${dm(o.w)}`:''):o.v[w]?`${num(o.v[w],1)} 萬/坪`:'';const b=$$('.br i',e);b[0].style.width=r/v0*100+'%';b[1].style.left=r/v0*100+'%';b[1].style.width=p/v0*100+'%';ol.appendChild(e);keep.add(e)});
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
 <li><b>底圖、分棟建物輪廓</b>內政部國土測繪中心通用版電子地圖與加值分棟建物框。圖資還沒畫到的新大樓，以門牌位置推估外形。</li><li><b>門牌位置、里鄰、戶數</b>高雄市政府民政局 115 年門牌坐標資料。</li><li><b>學區</b>高雄市政府教育局 115 學年度國民小學、國民中學學區劃分一覽表。</li><li><b>市場</b>高雄市政府經濟發展局公有、民有零售市場名冊，黃昏市場與夜市取自 OpenStreetMap。</li><li><b>車站、出入口、路網、國道匝道</b>© OpenStreetMap 貢獻者（ODbL）。</li><li><b>地下樓層</b>高雄市防空疏散避難設施清冊（111 年）與實價登錄車位樓層，取較深者。</li>
 <li><b>社區名稱</b>依序採用預售登記案名、內政部查詢網簡稱、高雄市警察局防空避難設施清冊（111 年）的建築物名稱、© OpenStreetMap 貢獻者（ODbL），少數以公開網頁查證。查不到名稱的以門牌顯示，可自行補上。</li></ul>
 <h2>數字怎麼算</h2><ul class="doc"><li><b>成交量</b>買賣加預售，按交易日計。親友、員工等特殊關係交易與解約案不計；預售屋交屋時會再登記一次，已逐筆比對日期與總價後扣除。</li>
 <li><b>均價</b>內政部單價換算成每坪，取平均。店面、特殊交易不計；含車位但沒拆出車位價的案件會讓單價偏低，只在沒有其他案件時才採用。</li>
 <li><b>總戶數與每層戶數</b>有預售備查的用備查數字，其餘用民政局的門牌數，一個門牌算一戶。以 48 個有備查戶數的建案核對，九成誤差在 5% 內。查不到門牌的才用成交資料推估。</li><li><b>大樓高度</b>以樓層數換算。同一社區內樓高不同的棟，依門牌的最高樓層分別呈現。</li><li><b>步行與開車</b>從建案主要門牌出發，沿實際道路計算。步行每分鐘 80 公尺；開車考慮單行道，主要道路約時速 25 至 30 公里、巷道 10 至 17 公里，不含塞車。捷運算到最近的出入口，學校算到校門（查不到門牌的用校區中心），國道算到最近可以上國道的匝道入口。</li>
 <li><b>電梯數</b>沒有官方開放資料，點進建案後按「補充資料」填入，梯戶比會自動算出。</li><li><b>PDF</b>在瀏覽器內產生，字型為 Noto Sans TC、Noto Serif TC 與 Barlow（SIL OFL）。</li><li><b>最近一兩個月</b>買賣登記後 30 日內才申報，件數會再增加。</li></ul>
 <p class="cap">本站整理公開資料供參考，實際情形以政府登記與現場為準。</p>`}
function list(){if(S.tab!='rank')rows.clear();S.tab=='rank'?rank():S.tab=='plan'?planV():S.tab=='school'?schoolV():info()}
