#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 1024
static float H[N*N],M[N*N],O[N*N],T[N*N]; static float C=3400.f/N;
static unsigned rs=12345; static float rn(){rs=rs*1664525u+1013904223u;return (rs>>8)/16777216.f;}
static float hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*982451653u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65535.f;}
static float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);return (hs(i,j,s)*(1-u)+hs(i+1,j,s)*u)*(1-v)+(hs(i,j+1,s)*(1-u)+hs(i+1,j+1,s)*u)*v;}
static float rdg(float x,float y,int s){float a=0,w=.55,f=1;for(int o=0;o<4;o++){a+=w*(1-fabsf(2*vn(x*f,y*f,s+o)-1));f*=2.03;w*=.5;}return a;}
static float S(float a,float b,float x){x=(x-a)/(b-a);if(x<0)x=0;if(x>1)x=1;return x*x*(3-2*x);}
static float hv(float*A,float x,float y){int i=x,j=y;float u=x-i,v=y-j;return (A[j*N+i]*(1-u)+A[j*N+i+1]*u)*(1-v)+(A[j*N+N+i]*(1-u)+A[j*N+N+i+1]*u)*v;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");fread(H,4,N*N,f);fread(M,4,N*N,f);fclose(f);memcpy(O,H,sizeof H);
 // buttresses and gullies running down the walls
 for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int k=j*N+i;float m=M[k];if(m<=0){T[k]=H[k];continue;}float x=i*C,y=j*C,wx=x+26*vn(x/70,y/70,3),wy=y+26*vn(x/70,y/70,7);
  float r=rdg(wx/62,wy/62,11)-.62f,r2=rdg(wx/21,wy/21,31)-.62f; float h=H[k]+m*(r*24+r2*7);
  T[k]=h;}
 for(int i=0;i<N;i++){T[i]=H[i];T[(N-1)*N+i]=H[(N-1)*N+i];T[i*N]=H[i*N];T[i*N+N-1]=H[i*N+N-1];} memcpy(H,T,sizeof H);
 // running water
 int D=900000;for(int d=0;d<D;d++){float x=1+rn()*(N-3),y=1+rn()*(N-3),dx=0,dy=0,w=1,sp=1,sd=0;if(M[(int)y*N+(int)x]<.05)continue;for(int s=0;s<46;s++){int i=x,j=y,k=j*N+i;float u=x-i,q=y-j;float gx=(H[k+1]-H[k])*(1-q)+(H[k+N+1]-H[k+N])*q,gy=(H[k+N]-H[k])*(1-u)+(H[k+N+1]-H[k+1])*u,h0=hv(H,x,y);dx=dx*.12f-gx*.88f;dy=dy*.12f-gy*.88f;float l=hypotf(dx,dy);if(l<1e-5)break;dx/=l;dy/=l;float nx=x+dx,ny=y+dy;if(nx<1||ny<1||nx>=N-2||ny>=N-2)break;float dh=hv(H,nx,ny)-h0,cp=fmaxf(-dh/C,.02f)*sp*w*2.6f;float a;if(sd>cp||dh>0){a=dh>0?fminf(dh,sd):(sd-cp)*.25f;sd-=a;}else{a=-fminf((cp-sd)*.28f,-dh);sd-=a;}
   float mm=M[k];if(a<0)a*=mm;else a*=fmaxf(mm,.0f);H[k]+=a*(1-u)*(1-q);H[k+1]+=a*u*(1-q)*(M[k+1]>0);H[k+N]+=a*(1-u)*q*(M[k+N]>0);H[k+N+1]+=a*u*q*(M[k+N+1]>0);sp=sqrtf(fmaxf(0,sp*sp-dh*.35f));if(sp>4)sp=4;w*=.965f;x=nx;y=ny;}}
 // hard and soft layers: ledges on the steep walls
 for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int k=j*N+i;float sl=hypotf(H[k+1]-H[k-1],H[k+N]-H[k-N])/(2*C);float m=M[k]*S(.75f,1.5f,sl);float x=i*C,y=j*C;float L=13+5*vn(x/300,y/300,51),w=H[k]+5*vn(x/90,y/90,61),b=w/L,fr=b-floorf(b),t=S(.18f,.82f,fr);T[k]=H[k]+m*.72f*(t-fr)*L;}
 for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++)H[j*N+i]=T[j*N+i];
 // nothing thinner than the grid can show
 for(int it=0;it<1;it++){memcpy(T,H,sizeof H);for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int k=j*N+i;if(M[k]<=0)continue;float a=(T[k-1]+T[k+1]+T[k-N]+T[k+N])/4;H[k]=T[k]+(a-T[k])*.30f*M[k];}}
 f=fopen(v[2],"wb");fwrite(H,4,N*N,f);
 // light: how much sun reaches each point, how much sky it sees
 float sx=atof(v[3]),sy=atof(v[4]),sz=atof(v[5]);static float V[N*N],A[N*N];for(int j=0;j<N;j++)for(int i=0;i<N;i++){int k=j*N+i;float hl=hypotf(sx,sz),gx=sx/hl,gy=-sz/hl,tn=sy/hl,vis=1;for(float s=1.5;s<330;s*=1.035f){float x=i+gx*s,y=j+gy*s;if(x<0||y<0||x>=N-1||y>=N-1)break;float e=(H[k]+1.2f+tn*s*C)-hv(H,x,y);float w=1+s*C*.012f;float q=e/w+.5f;if(q<vis)vis=q;if(vis<=0)break;}V[k]=vis<0?0:vis;
  float o=0;for(int d=0;d<12;d++){float a=d*.5236f,cx=cosf(a),cy=sinf(a),mx=0;for(float s=1;s<70;s*=1.35f){float x=i+cx*s,y=j+cy*s;if(x<0||y<0||x>=N-1||y>=N-1)break;float t=(hv(H,x,y)-H[k]-.3f)/(s*C);if(t>mx)mx=t;}float sn=mx/sqrtf(1+mx*mx);o+=1-sn*sn*.5f-sn*.5f;}A[k]=o/12;}
 fwrite(V,4,N*N,f);fwrite(A,4,N*N,f);fclose(f);return 0;}
