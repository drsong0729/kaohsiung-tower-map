'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches,wide=()=>innerWidth>860;
const fmt=(n,d=0)=>Number(n||0).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const num=(n,d=0)=>`<span class="n">${fmt(n,d)}</span>`,clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const DN=['左營','鼓山','三民'],WN=['近一年','近兩年','近三年','全部'],TYN={all:'全部',r:'中古新成屋',p:'預售'};
const ZN=['道路及其他','住宅區','商業區','學校文教','公園綠地','工業倉儲','機關用地','廣場交通','農業及保護','市場停車','河川水利','鐵路公用','殯葬用地'];
const ZC=['#e6e6e3','#f6df86','#ee8f8f','#c9b3e6','#a9d6a0','#c9a98c','#90b9e9','#e7a4d6','#d2e4a2','#f4b185','#a9dde8','#c4c7c9','#e6e1bf'];
const FAC=['泳池','健身房','圖書閱覽','交誼廳','會議或多功能室','兒童遊戲室','視聽休閒室','廚藝或宴會廳','景觀花園','開放空間','鄰里活動空間','公共服務空間','管委會空間','管理警衛室','防災中心','門廳','垃圾環保室','三溫暖烤箱','洗曬衣空間','裝卸或機車停車'];
const FAR={住1:[40,80],住2:[50,150],住3:[50,240],住4:[50,300],住5:[60,420],商1:[40,240],商2:[50,300],商3:[60,490],商4:[60,630],商5:[70,840]};
const KN='一二三四五',fullZ=z=>{const m=/^(住|商|特住|特商)(\d)$/.exec(z);if(!m)return{住:'住宅區',商:'商業區',特商:'特定商業專用區'}[z]||z;const k=KN[m[2]-1];return{住:`第${k}種住宅區`,商:`第${k}種商業區`,特住:`特定第${k}種住宅區`,特商:`第${k}種特定商業專用區`}[m[1]]};
const BB={all:[120.262,22.622,120.35,22.704],0:[120.272,22.657,120.328,22.706],1:[120.264,22.618,120.306,22.668],2:[120.284,22.631,120.352,22.679]};
const S={reg:'all',win:0,ty:'all',sort:'v',tab:'rank',mode:0,plan:false,off:false,pc:null,id:null,dw:0,show:30,ds:20,sz:'',lv:'j',sc:null,sm:8,rt:null,fa:new Set(['r','t','f','m','s'])};
let G,C,K,ALL,F,Z,P,map,ED={},db=null,byId=new Map(),PRT=0;
const dec=(a,k=5e-6)=>{let x=0,y=0,o=[];for(let i=0;i<a.length;i+=2){x+=a[i];y+=a[i+1];o.push([120.2+x*k,22.6+y*k])}return o};
const close=r=>(r.push(r[0]),r);

/* 顏色 */
const dark=()=>{if(PRT)return false;const t=document.documentElement.dataset.theme;return t?t=='dark':matchMedia('(prefers-color-scheme:dark)').matches};
const PAL=()=>dark()?{ground:'#0f1113',block:'#1c2023',edge:'#2a2f33',park:'#1d2a23',water:'#162733',bld:'#24292d',ink:'#e6e8e9',halo:'#0f1113',rail:'#7c858c',dist:'#f4cd3b',po:.5,rt:'#9cc5f7',fwy:'#4d8a6b',
  T:[78,85,91],L:[62,68,73],D:[38,42,46],E:[112,121,128],F:[88,150,226],X:[156,197,247],Sh:[8,9,11],Gd:[28,32,35]}
 :{ground:'#e6e7e4',block:'#f7f7f5',edge:'#dcdddA',park:'#dfe8db',water:'#d3e3ea',bld:'#ecece9',ink:'#000',halo:'#fff',rail:'#8b9095',dist:'#e3b91d',po:.82,rt:'#114f9c',fwy:'#8fbfa5',
  T:[255,255,255],L:[238,239,237],D:[190,194,196],E:[150,155,158],F:[64,140,226],X:[17,79,156],Sh:[206,209,208],Gd:[247,247,245]};

/* 補間 */
const U={yr:1973,md:0,vt:1,foc:0,pl:0,rg:1},tk={},io=p=>p<.5?2*p*p:1-(-2*p+2)**2/2,eo=p=>1-(1-p)**3;
function to(k,v,ms,e=eo){if(RM||INST)ms=0;const a=U[k],t0=performance.now(),id=tk[k]={};return new Promise(r=>{const f=t=>{if(tk[k]!==id)return r(0);const p=ms?clamp((t-t0)/ms,0,1):1;U[k]=a+(v-a)*e(p);map&&map.triggerRepaint();p<1?requestAnimationFrame(f):r(1)};f(t0)})}

/* 載入 */
const SZ=__SIZES__;
async function load(){let got=0;const all=Object.values(SZ).reduce((a,b)=>a+b),out={},bar=()=>$('#ldB').style.width=Math.min(100,got/all*100)+'%';
 await Promise.all(Object.keys(SZ).map(async k=>{const r=await fetch(`data/${k}.json`);if(!r.ok)throw Error(k+' '+r.status);let tx;
  if(r.body&&r.body.getReader){const rd=r.body.getReader(),ch=[];for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);got+=value.length;bar()}tx=await new Blob(ch).text()}else{tx=await r.text();got+=SZ[k];bar()}
  out[k]=JSON.parse(tx)}));return out}

/* 白模量體 */
const O=[120.3,22.66],mx=l=>(180+l)/360,my=l=>(180-180/Math.PI*Math.log(Math.tan(Math.PI/4+l*Math.PI/360)))/360,OX=mx(O[0]),OY=my(O[1]),MS=1/(2*Math.PI*6371008.8*Math.cos(O[1]*Math.PI/180));
const loc=(a,b)=>[(mx(a)-OX)/MS,-(my(b)-OY)/MS];
function ears(p){const v=[...p.keys()],o=[],cr=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);let g=0;
 while(v.length>3&&g++<400){let cut=0;for(let i=0;i<v.length;i++){const n=v.length,a=v[(i+n-1)%n],b=v[i],c=v[(i+1)%n],A=p[a],B=p[b],D=p[c];if(cr(A,B,D)<=0)continue;
  if(v.every(k=>k===a||k===b||k===c||!(cr(A,B,p[k])>=0&&cr(B,D,p[k])>=0&&cr(D,A,p[k])>=0))){o.push(a,b,c);v.splice(i,1);cut=1;break}}if(!cut)break}
 if(v.length>=3)for(let i=1;i<v.length-1;i++)o.push(v[0],v[i],v[i+1]);return o}
const VS=`#version 300 es
precision highp float;precision highp int;
layout(location=0) in vec4 a;layout(location=1) in vec2 n;
uniform mat4 M;uniform highp sampler2D T;uniform float yr,md,vt,ex,wd,sel,rg;uniform vec2 ld,rr;uniform int ps;
out vec2 vN;out float vZ,vU,vC,vS,vX,vQ;
void main(){int i=int(a.w+.5);ivec2 q=ivec2(i%512,(i/512)*3);vec4 A=texelFetch(T,q,0),B=texelFetch(T,q+ivec2(0,1),0),P=texelFetch(T,q+ivec2(0,2),0);
float g=clamp((yr-A.x)/1.3,0.,1.);g=1.-pow(1.-g,3.);float f0=rr.x<0.||abs(rr.x-B.w)<.5?1.:.0,f1=rr.y<0.||abs(rr.y-B.w)<.5?1.:.0,fr=mix(f0,f1,rg);float h=mix(A.y,mix(A.z,A.w,vt),md)*g*max(fr,.012);vX=abs(a.w-sel)<.5?1.:0.;vQ=smoothstep(2.,14.,h);
vec2 p=P.xy+a.xy*wd*step(.001,g);float z=h*a.z*ex;vN=n;vZ=h*a.z;vU=a.z;vS=B.z*(1.-md);vC=max(mix(B.x,B.y,vt)*md,vS*.38);
gl_Position=ps==1?M*vec4(p+ld*z,.1,1.):M*vec4(p,z,1.);}`;
const FS=`#version 300 es
precision highp float;precision highp int;
in vec2 vN;in float vZ,vU,vC,vS,vX,vQ;uniform vec3 cT,cL,cD,cE,cF,cX,cS,cG;uniform float foc,fl;uniform vec2 lt;uniform int ps;out vec4 o;
void main(){if(vS>.5&&vX<.5&&vU<.998&&fract(vZ/9.9)>.46)discard;
if(ps==1){o=vec4(cS,1.);return;}
bool roof=dot(vN,vN)<.1;float l=roof?1.:clamp(dot(vN,lt)*.5+.5,0.,1.);float k=clamp(max(vC,0.),0.,1.);
if(ps==2){vec3 e=mix(cE,cF*.72,k);e=mix(e,cX*.8,vX);e=mix(cG*.93,e,vQ);e=mix(e,cG,foc*(1.-vX)*.62);o=vec4(e,1.);return;}
vec3 b=roof?cT:mix(cD,cL,l)*mix(.93,1.,vU);vec3 f=cF*(roof?1.1:mix(.68,1.,l));vec3 c=mix(b,f,k);
vec3 x=cX*(roof?1.25:mix(.78,1.12,l));c=mix(c,x,vX);
if(fl>0.&&!roof){float z=vZ/3.3,w=fwidth(z),s=1.-smoothstep(0.,w*1.3,abs(fract(z+.5)-.5));c=mix(c,mix(cE,vec3(1.),vX*.55),s*fl*.55*(1.-smoothstep(.3,.7,w)));}
c=mix(c,cG,foc*(1.-vX)*.5);o=vec4(c,1.);}`;
const TW={id:'tower',type:'custom',renderingMode:'3d',r0:-1,r1:-1,
 region(r){r=r=='all'?-1:r;if(r===this.r1)return;this.r0=U.rg>.5?this.r1:this.r0;this.r1=r;U.rg=0;to('rg',1,1100,io)},
 onAdd(m,gl){if(!(gl instanceof WebGL2RenderingContext)){this.bad=1;return}this.gl=gl;const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x};
  const p=this.p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  this.u={};for(const k of'M T yr md vt ex wd sel rg rr ld ps cT cL cD cE cF cX cS cG foc fl lt'.split(' '))this.u[k]=gl.getUniformLocation(p,k);
  const v=[],e=[];for(const o of C){if(!o.L)continue;for(let ri=0;ri<o.fp.length;ri++){const r=o.fp[ri],sc=o.fh?o.fh[ri]/100:1;let q=r.map(([a,b])=>{const t=loc(a,b);return[t[0]-o.L[0],t[1]-o.L[1]]}),s=0;const n=q.length;for(let i=0;i<n;i++){const b=q[(i+1)%n];s+=q[i][0]*b[1]-b[0]*q[i][1]}if(s<0)q.reverse();
    for(let i=0;i<n;i++){const A=q[i],B=q[(i+1)%n],Y=q[(i+n-1)%n],dx=B[0]-A[0],dy=B[1]-A[1],l=Math.hypot(dx,dy)||1,nx=dy/l,ny=-dx/l,w=(P,u)=>v.push(P[0],P[1],u,o.ix,nx,ny);
     w(A,0);w(B,0);w(B,sc);w(A,0);w(B,sc);w(A,sc);e.push(A[0],A[1],sc,o.ix,0,0,B[0],B[1],sc,o.ix,0,0);
     const px=A[0]-Y[0],py=A[1]-Y[1],pl=Math.hypot(px,py)||1;if(Math.abs(px*dy-py*dx)/(pl*l)>.6)e.push(A[0],A[1],0,o.ix,0,0,A[0],A[1],sc,o.ix,0,0)}
    for(const i of ears(q))v.push(q[i][0],q[i][1],sc,o.ix,0,0)}}
  const mk=d=>{const a=gl.createVertexArray(),b=gl.createBuffer();gl.bindVertexArray(a);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(d),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,24,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.FLOAT,false,24,16);gl.bindVertexArray(null);return{a,n:d.length/6}};
  this.s=mk(v);this.e=mk(e);this.tx=gl.createTexture();this.dirty=1},
 put(gl){gl.bindTexture(gl.TEXTURE_2D,this.tx);for(const k of[gl.UNPACK_FLIP_Y_WEBGL,gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL])gl.pixelStorei(k,false);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,512,TX.length/2048,0,gl.RGBA,gl.FLOAT,TX);for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);this.dirty=0},
 render(gl,ar){if(this.bad)return;const P=ar.defaultProjectionData.mainMatrix,M=this.M=new Float32Array(16),z=map.getZoom(),e0=clamp(2**((14.9-z)*.8),1,6),w0=clamp(2**(13.8-z),1,3.4),ex=this.ex=e0+(Math.max(1,e0*.36)-e0)*U.pl*(1-U.md),wd=this.wd=w0+(Math.max(1,w0*.55)-w0)*U.pl,c=this.c||(this.c=PAL()),u=this.u,f=a=>a.map(v=>v/255);
  for(let i=0;i<4;i++){M[i]=P[i]*MS;M[4+i]=-P[4+i]*MS;M[8+i]=P[8+i]*MS;M[12+i]=P[i]*OX+P[4+i]*OY+P[12+i]}
  gl.useProgram(this.p);gl.activeTexture(gl.TEXTURE0);if(this.dirty)this.put(gl);gl.bindTexture(gl.TEXTURE_2D,this.tx);gl.uniform1i(u.T,0);gl.uniformMatrix4fv(u.M,false,M);
  gl.uniform1f(u.yr,U.yr);gl.uniform1f(u.md,U.md);gl.uniform1f(u.vt,U.vt);gl.uniform1f(u.ex,ex);gl.uniform1f(u.wd,wd);gl.uniform1f(u.foc,U.foc);gl.uniform1f(u.rg,U.rg);gl.uniform2f(u.rr,this.r0,this.r1);gl.uniform1f(u.sel,S.id&&byId.get(S.id).L?byId.get(S.id).ix:-9);
  gl.uniform1f(u.fl,clamp((z-14.6)/1.2,0,1)*(1-U.md));gl.uniform2f(u.ld,.42,-.3);gl.uniform2f(u.lt,-.82,.57);
  for(const[k,v]of[['cT',c.T],['cL',c.L],['cD',c.D],['cE',c.E],['cF',c.F],['cX',c.X],['cS',c.Sh],['cG',c.Gd]])gl.uniform3fv(u[k],f(v));
  gl.disable(gl.CULL_FACE);gl.disable(gl.STENCIL_TEST);
  gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendEquation(gl.MIN);gl.uniform1i(u.ps,1);gl.bindVertexArray(this.s.a);gl.drawArrays(gl.TRIANGLES,0,this.s.n);
  gl.blendEquation(gl.FUNC_ADD);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.depthFunc(gl.LEQUAL);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1);gl.uniform1i(u.ps,0);gl.drawArrays(gl.TRIANGLES,0,this.s.n);gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.uniform1i(u.ps,2);gl.bindVertexArray(this.e.a);gl.drawArrays(gl.LINES,0,this.e.n);gl.bindVertexArray(null)}};
let TX;
const hgt=o=>(o.f||14)*3.3+1.5;
function texInit(){TX=new Float32Array(2048*3*Math.ceil(C.length/512));for(const o of C){const c=4*(o.ix%512),r=2048*3*(o.ix/512|0),yr=o.s?2026.2+(o.ix%50)/70:o.t?(o.t/100|0)+(o.t%100-1)/12:1985;TX.set([yr,hgt(o),2,2],r+c);TX.set([0,0,o.s,o.d],r+2048+c);TX.set([...(o.L||[0,-9e5]),0,0],r+4096+c)}}
const vol=(o,w=S.win)=>S.ty=='r'?o.r[w]:S.ty=='p'?o.p[w]:o.r[w]+o.p[w];
function texVol(){const inR=o=>S.reg=='all'||o.d===S.reg,top=Math.max(1,...C.filter(inR).map(o=>vol(o))),mxv=U.vt;for(const o of C){const c=4*(o.ix%512),r=2048*3*(o.ix/512|0),v=inR(o)?vol(o):0,i=r+c,j=r+2048+c;TX[i+2]+=(TX[i+3]-TX[i+2])*mxv;TX[i+3]=v?6+v/top*300:1.5;TX[j]+=(TX[j+1]-TX[j])*mxv;TX[j+1]=v?.18+.82*(v/top)**.6:0}U.vt=0;TW.dirty=1;to('vt',1,900)}
function pick(x,y,rad){const M=TW.M;if(!M)return null;const cv=map.getCanvas(),W=cv.clientWidth,H=cv.clientHeight,mpp=156543.03*Math.cos(.3955)/2**(map.getZoom()+1),wd=TW.wd;let hit=null,nr=null;
 const pr=(a,c,z)=>{const w=M[3]*a+M[7]*c+M[11]*z+M[15];return w>0?[(1+(M[0]*a+M[4]*c+M[8]*z+M[12])/w)*W/2,(1-(M[1]*a+M[5]*c+M[9]*z+M[13])/w)*H/2,w]:null};
 const seg=(p,q)=>{const dx=q[0]-p[0],dy=q[1]-p[1],t=clamp(((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy||1),0,1);return Math.hypot(x-p[0]-dx*t,y-p[1]-dy*t)};
 const inn=a=>{let c=false;for(let i=0,j=a.length-1;i<a.length;j=i++){const p=a[i],q=a[j];if((p[1]>y)!=(q[1]>y)&&x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0])c=!c}return c};
 for(const o of C){if(!o.L||(TW.r1>=0&&o.d!==TW.r1))continue;const ti=2048*3*(o.ix/512|0)+4*(o.ix%512),h=(S.mode?TX[ti+3]:TX[ti+1])*TW.ex;
  for(const g of o.rg){const cx=o.L[0]+(g.c[0]-o.L[0])*wd,cy=o.L[1]+(g.c[1]-o.L[1])*wd,p=pr(cx,cy,0);if(!p||p[0]<-200||p[0]>W+200||p[1]<-200||p[1]>H+600)continue;const q=pr(cx,cy,h*g.s);if(!q)continue;const R=g.r*wd/mpp*1.7+4;if(seg(p,q)>R+rad)continue;
   const B=[],T=[];let ok=1;for(const v of g.p){const a=o.L[0]+(v[0]-o.L[0])*wd,b=o.L[1]+(v[1]-o.L[1])*wd,m=pr(a,b,0),n=pr(a,b,h*g.s);if(!m||!n){ok=0;break}B.push(m);T.push(n)}if(!ok)continue;
   let w=inn(T)?T.reduce((s,t)=>s+t[2],0)/T.length:1e9;for(let i=0,j=T.length-1;i<T.length;j=i++)if(inn([B[j],B[i],T[i],T[j]]))w=Math.min(w,(B[i][2]+B[j][2])/2);
   if(w<1e9){if(!hit||w<hit.w)hit={w,o,q}}else if(!hit){let d=1e9;for(let i=0,j=T.length-1;i<T.length;j=i++)d=Math.min(d,seg(B[i],T[i]),seg(T[j],T[i]),seg(B[j],B[i]));if(d<=rad&&(!nr||d<nr.d))nr={d,o,q}}}}
 return hit||nr}
