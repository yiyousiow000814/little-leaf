#include <math.h>
#include <stdlib.h>
// tris: n*3*3 (x,y pixels; z depth, bigger = nearer). zcut: drop everything nearer than this.
void ras(const float*t,int n,int W,int H,float zcut,float*zb,int*ib,float*ub,float*vb){
 for(int k=0;k<n;k++){const float*p=t+9*k;float x0=p[0],y0=p[1],x1=p[3],y1=p[4],x2=p[6],y2=p[7];
  float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9f)continue;
  float a=fminf(x0,fminf(x1,x2)),b=fmaxf(x0,fmaxf(x1,x2)),c=fminf(y0,fminf(y1,y2)),e=fmaxf(y0,fmaxf(y1,y2));
  int X0=(int)ceilf(a-.5f),X1=(int)floorf(b-.5f),Y0=(int)ceilf(c-.5f),Y1=(int)floorf(e-.5f);
  if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>=W)X1=W-1;if(Y1>=H)Y1=H-1;
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f;
   float u=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,v=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d;
   if(u<-1e-5f||v<-1e-5f||u+v>1.00001f)continue;float z=p[2]+u*(p[5]-p[2])+v*(p[8]-p[2]);
   if(z>zcut)continue;int i=y*W+x;if(z>zb[i]){zb[i]=z;ib[i]=k;ub[i]=u;vb[i]=v;}}}}
