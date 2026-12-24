// Ray-traced planet sprites (orthographic), RGBA output with premultiplied-safe supersampling.
// planet out.rgba W H R tex.rgb tw th  mode(0 moon,1 saturn,2 earth) roll tilt lonOffset rimR rimG rimB rimStrength tintAmt ringOuter
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct {float x,y,z;} V;
static V v(float x,float y,float z){V a={x,y,z};return a;}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)));}
static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static unsigned char*T;static int tw,th;
static float lin(float c){return powf(c,2.2f);}
static V tex(float u,float w){
  u-=floorf(u); if(w<0)w=0; if(w>0.9999f)w=0.9999f;
  float x=u*tw-.5f,y=w*(th-1); int x0=(int)floorf(x),y0=(int)y; float fx=x-x0,fy=y-y0;
  V c=v(0,0,0);
  for(int j=0;j<2;j++)for(int i=0;i<2;i++){int xx=((x0+i)%tw+tw)%tw,yy=y0+j<th?y0+j:th-1;
    float k=(i?fx:1-fx)*(j?fy:1-fy);unsigned char*p=T+3*(yy*tw+xx);
    c=add(c,v(k*lin(p[0]/255.f),k*lin(p[1]/255.f),k*lin(p[2]/255.f)));}
  return c;}
static float hash(int n){n=(n<<13)^n;return 1.f-((n*(n*n*15731+789221)+1376312589)&0x7fffffff)/1073741824.f;}
static float n1(float x){int i=(int)floorf(x);float f=x-i;f=f*f*(3-2*f);return hash(i)*(1-f)+hash(i+1)*f;}
static float ss(float a,float b,float x){x=(x-a)/(b-a);if(x<0)x=0;if(x>1)x=1;return x*x*(3-2*x);}
// ring opacity and colour by radius in planet radii
static float ringA(float r,V*c){
  if(r<1.24f||r>2.28f){return 0;}
  float a=0;
  float fine=.5f+.5f*(.45f*n1(r*60)+.3f*n1(r*140+9)+.25f*n1(r*300+31));
  if(r<1.52f)      a=.10f+.22f*ss(1.24f,1.52f,r)*(.6f+.8f*fine);
  else if(r<1.95f) a=.80f+.18f*fine;
  else if(r<2.03f) a=.07f+.06f*fine;
  else             a=.55f+.22f*fine;
  a*=ss(1.24f,1.27f,r)*(1-ss(2.265f,2.28f,r));
  a*=1-.85f*(ss(2.205f,2.212f,r)*(1-ss(2.219f,2.226f,r)));
  if(r>1.935f&&r<1.965f)a=a*(1-ss(1.935f,1.95f,r))+.09f*ss(1.935f,1.95f,r);
  float b=.55f+.55f*fine; if(r<1.52f)b*=.62f; if(r>2.03f)b*=.80f;
  *c=v(.86f*b,.66f*b,.42f*b);
  return a;}
int main(int ac,char**av){
  int W=atoi(av[2]),H=atoi(av[3]);float R=atof(av[4]);tw=atoi(av[6]);th=atoi(av[7]);int mode=atoi(av[8]);
  float roll=atof(av[9])*M_PI/180,tilt=atof(av[10])*M_PI/180,lon=atof(av[11]);
  V rim=v(atof(av[12]),atof(av[13]),atof(av[14]));float rs=atof(av[15]),tint=atof(av[16]);
  V L=nrm(v(atof(av[17]),atof(av[18]),atof(av[19])));
  T=malloc(3*tw*th);FILE*f=fopen(av[5],"rb");if(fread(T,1,3*tw*th,f)==0)return 1;fclose(f);
  // axis: up, tilted towards the viewer, then rolled counter-clockwise
  V N=v(-sinf(roll)*cosf(tilt),cosf(roll)*cosf(tilt),sinf(tilt));
  V E=nrm(cross(N,v(0,0,1))),F=cross(E,N); // east, and the meridian facing the viewer
  unsigned char*O=malloc(4*W*H);const int S=4;
  float obl=mode==1?.93f:1.f;
  for(int py=0;py<H;py++)for(int px=0;px<W;px++){
    float ar=0,ag=0,ab=0,aa=0;
    for(int s=0;s<S*S;s++){
      float x=(px+(s%S+.5f)/S-W/2.f)/R,y=-(py+(s/S+.5f)/S-H/2.f)/R;
      V col=v(0,0,0);float A=0;
      // sphere (oblate along N): solve |M(p)|=1 with M squashing along N
      // p=(x,y,z); q=p+N*(1/obl-1)*(p.N)
      float k=1/obl-1; V p0=v(x,y,0),d=v(0,0,1);
      V q0=add(p0,mul(N,k*dot(p0,N))),qd=add(d,mul(N,k*dot(d,N)));
      float a=dot(qd,qd),b=dot(q0,qd),c=dot(q0,q0)-1,D=b*b-a*c;
      float zs=-1e9;
      if(D>0){
        float z=(-b+sqrtf(D))/a;zs=z;V p=v(x,y,z);V q=add(p,mul(N,k*dot(p,N)));
        V n=nrm(add(q,mul(N,k*dot(q,N))));
        float la=asinf(fmaxf(-1,fminf(1,dot(q,N))));
        float lo=atan2f(dot(q,E),dot(q,F));
        V t=tex(lo/(2*M_PI)+lon,.5f-la/M_PI);
        float nl=dot(n,L);
        float dif;
        if(mode==0){ // bump from texture luminance
          float e=1.f/tw;V t2=tex(lo/(2*M_PI)+lon+e,.5f-la/M_PI),t3=tex(lo/(2*M_PI)+lon,.5f-la/M_PI+e*2);
          float l0=t.x+t.y+t.z,gx=(t2.x+t2.y+t2.z)-l0,gy=(t3.x+t3.y+t3.z)-l0;
          V tx=nrm(cross(N,n)),ty=cross(n,tx);V nb=nrm(add(n,add(mul(tx,-gx*1.6f),mul(ty,gy*1.6f))));nl=dot(nb,L)*.6f+nl*.4f;
        }
        dif=ss(-.06f,1.05f,nl)*1.15f; if(mode==1)dif=powf(fmaxf(0,nl*.94f+.06f),.85f)*1.05f*ss(-.1f,.1f,nl);
        if(mode==1){ // ring shadow
          float ln=dot(L,N);float tt=-dot(p,N)/ln;
          if(tt>0){V h=add(p,mul(L,tt));float r=sqrtf(dot(h,h));V rc;float ra=ringA(r,&rc);dif*=1-.72f*ra;}
          float mu=n.z;dif*=.55f+.45f*powf(fmaxf(mu,0),.55f); }
        V tc=v(t.x*(1-tint)+tint*(t.x+t.y+t.z)/3*rim.x*2.1f,t.y*(1-tint)+tint*(t.x+t.y+t.z)/3*rim.y*2.1f,t.z*(1-tint)+tint*(t.x+t.y+t.z)/3*rim.z*2.1f);
        float amb=.012f;float gain=mode==0?1.25f:mode==2?1.7f:1.6f; if(mode==1){tc=v(tc.x*1.05f,tc.y*.86f,tc.z*.62f);} if(mode==0){float g=(tc.x+tc.y+tc.z)/3;tc=v(fmaxf(0,g+(tc.x-g)*1.35f),fmaxf(0,g+(tc.y-g)*1.35f),fmaxf(0,g+(tc.z-g)*1.35f));}
        col=add(mul(tc,dif*gain),mul(v(.25f,.4f,.9f),amb*(.3f+tc.y)));
        float fr=powf(1-fmaxf(n.z,0),mode==1?4.f:2.6f);
        col=add(col,mul(rim,rs*fr*ss(-.35f,.7f,dot(n,L))));
        A=1;
      } else if(mode!=1){ // thin atmosphere outside the limb
        float r=sqrtf(x*x+y*y);V n=nrm(v(x,y,0));
        float g=expf(-(r-1)*26)*rs*.55f*ss(-.35f,.8f,dot(n,L));
        col=rim;A=g>1?1:g;
      }
      if(mode==1){
        float z=-(x*N.x+y*N.y)/N.z;V h=v(x,y,z);float r=sqrtf(dot(h,h));V rc;float ra=ringA(r,&rc);
        if(ra>0&&z>zs){
          // planet shadow on ring
          float b2=dot(h,L);V m=add(h,mul(L,-b2));float dd=sqrtf(dot(m,m));
          float sh=b2<0?ss(.93f,1.0f,dd):1;
          V rl=mul(rc,(.95f)*(.03f+.97f*sh));
          col=add(mul(rl,ra),mul(col,1-ra));A=ra+A*(1-ra);
        } else if(A<1) {col=mul(col,A);}
      } else col=mul(col,A);
      ar+=col.x;ag+=col.y;ab+=col.z;aa+=A;
    }
    float n=S*S;aa/=n;unsigned char*o=O+4*(py*W+px);
    if(aa>.002f){float r=ar/n/aa,g=ag/n/aa,b=ab/n/aa;
      // soft shoulder
      #define TM(c) (255.f*powf(fminf(1,(c)<.7f?(c):.7f+.3f*(1-expf(-((c)-.7f)/.3f))),1/2.2f)+.5f)
      o[0]=fminf(255,TM(r));o[1]=fminf(255,TM(g));o[2]=fminf(255,TM(b));o[3]=fminf(255,aa*255+.5f);
    } else o[0]=o[1]=o[2]=o[3]=0;
  }
  f=fopen(av[1],"wb");fwrite(O,1,4*W*H,f);fclose(f);return 0;}
