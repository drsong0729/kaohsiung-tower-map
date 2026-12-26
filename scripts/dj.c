// 多起點最短路：dj graph.bin jobs.bin out.bin  （每個工作：一組起點；輸出各查詢點的 cost/len，必要時輸出路徑）
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct{float d;int v;}H;
static H*h;static int hn;
static void push(float d,int v){int i=hn++;while(i){int p=(i-1)/2;if(h[p].d<=d)break;h[i]=h[p];i=p;}h[i].d=d;h[i].v=v;}
static H pop(void){H t=h[0],x=h[--hn];int i=0;for(;;){int c=2*i+1;if(c>=hn)break;if(c+1<hn&&h[c+1].d<h[c].d)c++;if(h[c].d>=x.d)break;h[i]=h[c];i=c;}h[i]=x;return t;}
#define R(p,n) if(fread(p,sizeof*(p),n,f)!=(size_t)(n)){puts("read");return 1;}
int main(int c,char**a){FILE*f=fopen(a[1],"rb");int n,m;R(&n,1)R(&m,1)int*o=malloc(4*(n+1)),*hd=malloc(4L*m);float*w=malloc(4L*m),*l=malloc(4L*m);R(o,n+1)R(hd,m)R(w,m)R(l,m)fclose(f);
 f=fopen(a[2],"rb");int J,Q;R(&J,1)R(&Q,1)int*qo=malloc(4*(Q+1));R(qo,Q+1)int nq=qo[Q];int*qn=malloc(4L*nq);float*qw=malloc(4L*nq),*ql=malloc(4L*nq);R(qn,nq)R(qw,nq)R(ql,nq)
 FILE*g=fopen(a[3],"wb");float*D=malloc(4L*n),*L=malloc(4L*n);int*P=malloc(4L*n);h=malloc(sizeof(H)*(m+n+64L));
 for(int j=0;j<J;j++){int k,np;R(&k,1)int*sn=malloc(4*k+4);float*sw=malloc(4*k+4),*sl=malloc(4*k+4);R(sn,k)R(sw,k)R(sl,k)R(&np,1)int*pq=malloc(4*np+4);R(pq,np)
  for(int i=0;i<n;i++){D[i]=1e18f;P[i]=-1;}hn=0;for(int i=0;i<k;i++)if(sw[i]<D[sn[i]]){D[sn[i]]=sw[i];L[sn[i]]=sl[i];P[sn[i]]=-1;push(sw[i],sn[i]);}
  while(hn){H t=pop();int u=t.v;if(t.d>D[u])continue;for(int e=o[u];e<o[u+1];e++){float q=t.d+w[e];int v=hd[e];if(q<D[v]){D[v]=q;L[v]=L[u]+l[e];P[v]=u;push(q,v);}}}
  float*B=malloc(8L*Q);int*BI=malloc(4L*Q);for(int q=0;q<Q;q++){float b=1e18f,bl=0;int bi=-1;for(int i=qo[q];i<qo[q+1];i++){float d=D[qn[i]]+qw[i];if(d<b){b=d;bl=L[qn[i]]+ql[i];bi=i;}}B[2*q]=b;B[2*q+1]=bl;BI[q]=bi;}
  fwrite(B,4,2L*Q,g);for(int i=0;i<np;i++){int bi=BI[pq[i]],cnt=0;if(bi>=0&&B[2*pq[i]]<1e17f)for(int v=qn[bi];v>=0;v=P[v])cnt++;fwrite(&cnt,4,1,g);if(cnt)for(int v=qn[bi];v>=0;v=P[v])fwrite(&v,4,1,g);}
  free(B);free(BI);free(sn);free(sw);free(sl);free(pq);}
 fclose(g);return 0;}
