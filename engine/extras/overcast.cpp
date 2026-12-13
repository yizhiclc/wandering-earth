// Standalone planetary sky baker. Distances are km. Single and approximate multiple scattering.
#include <cstdio>
#include <memory>
#include <cmath>
#include <algorithm>
#include <vector>
#include <random>
#include <string>
#include <cstdint>
#include <omp.h>
using namespace std;
float clamp1(float x){return std::clamp(x,0.f,1.f);}
float sstep(float a,float b,float x){
    float u=clamp1((x-a)/(b-a));return u*u*(3.f-2.f*u);
}
float mix(float a,float b,float f){return a+f*(b-a);}
const float pi=3.14159265359f;
struct V{
 float x,y,z;
 V operator+(const V& b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(const V& b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(const float b)const{return {x*b,y*b,z*b};}
 V operator*(const V& b)const{return {x*b.x,y*b.y,z*b.z};}
 float dot(const V& b)const{return x*b.x+y*b.y+z*b.z;}
};
V mix(V a,V b,float f){return a+(b-a)*f;}
V spherical(float az,float el){return {cosf(el)*cosf(az),cosf(el)*sinf(az),sinf(el)};}
static float rnd[256*256];
inline float noise(V p){
    int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z);
    float a=p.x-x,b=p.y-y,c=p.z-z;
    a=a*a*(3.f-2.f*a);b=b*b*(3.f-2.f*b);c=c*c*(3.f-2.f*c);
    int j=(x+z*53)+(y+z*97)*256; int k=j+53+97*256;
    return mix(mix(mix(rnd[j&65535],rnd[(j+1)&65535],a),mix(rnd[(j+256)&65535],rnd[(j+257)&65535],a),b),
        mix(mix(rnd[k&65535],rnd[(k+1)&65535],a),mix(rnd[(k+256)&65535],rnd[(k+257)&65535],a),b),c);
}
V octave(V p){
    return {1.856f*p.z-.778f*p.y,1.889f*p.x+.661f*p.y+.267f*p.z,-.73f*p.x+1.743f*p.y+.715f*p.z};
}
float fbm(V p, int n){
 float h=0.,w=.391;
 for(int i=0;i<n;i++){h+=noise(p)*w;w*=.619;p=octave(p);}
 return h;
}
static V ss;
float layer(V p,int quality){
    float z=p.z + .0000722f*(p.x*p.x+p.y*p.y);
    if(z<.85f||z>9.65f)return 0;
    float flow=noise({p.x*.042f,p.y*.064f,p.z*.19f});
    float h=z+flow*.96f;
    float cover=.223f+.663f*noise(V{p.x*.027f+7,p.y*.038f+20,5.32f})+.148f*noise({p.x*.006f,p.y*.006f,5.8f});
    float warp=fbm({p.x*.28f,p.y*.39f,p.z*.5f},5);
    float billow=1.07f*abs(warp-.498f)-.05f;
    h+=billow+.28f*noise({p.x*.72f,p.y*.87f,p.z*1.28f});
    float floorlevel=2.18f+flow*.59f+warp*.43f;
    // Undulating shelves of stratocumulus with deeply eroded flanks.
    float rim=sstep(floorlevel-1.05f,floorlevel+1.f,h)*(1.f-sstep(4.82f,9.f,h));
    if(rim<.0001f)return 0.f;
    V po={p.x*.254f+0.14f*z+warp*1.27f,p.y*.253f+warp,p.z*.548f+flow*.23f+billow*.81f};
    float t=fbm(po,quality); t=.53f*t+.61f*abs(t-.432f)+.152f+billow*.29f;
    float cav=clamp1((t-.55f+(.57f-cover)*.64f+.13f*rim)*7.01f);
    return rim*cav*(.64f+.28f*flow);
}
float shadow(V p,float rand){
    float l=.037f;
    float tau=0;
    for(int i=0;i<6;i++){
        float t=layer(p+ss*l+V{.12f,.02f,.04f}*rand,i<3?4:3);
        tau+=t*l;
        l*=2.75f;
    }
    return tau;
}
V march(V rd,int steps,float rand){
    // Curved observer horizon. Optical depth trails off with altitude.
    float u=rd.z;
    float mu=clamp1(ss.dot(rd));
    float lum=powf(mu,5.f);
    float forward=1.f/(.006f+1.f-mu);
    float fade=expf(-fmaxf(u,0.f)*4.0f);
    V sky=mix({.009f,.021f,.058f},{.306f,.469f,.79f},fade);
    V haze=mix({.142f,.222f,.344f},{.782f,.611f,.419f},lum);
    V glare=V{1.f,.428f,.189f}*(.063f*forward+.272f*lum+expf(-155.f*(1.f-mu))*2.56f);
    V surface=sky+glare;
    float alpha=1.0f;
    V sum={0,0,0};
    float t0=1.0f/max(.028f,u);
    float t1=std::min(164.f,9.58f/max(.022f,u));
    if(u>-.002f) {
        for(int i=0;i<steps;i++){
            float q=(i+rand)/steps;
            float t=t0+(t1-t0)*q*(.49f+.51f*q);
            float step=(t1-t0)*(.49f+1.02f*q)/steps;
            V p=rd*t;
            float rho=layer(p,7);
            if(rho<.002f)continue;
            float thick=step*1.49f*rho;
            float sh=shadow(p,rand);
            float top=clamp1((p.z-1.77f)/5.74f);
            float ao=clamp1(.86f*top+.13f-.09f*rho);
            float trans=expf(-3.41f*sh);
            float glow=1.f-(.75f*expf(-4.14f*rho));
            float direct=(1.62f*trans+.132f*expf(-1.53f*sh)+.019f*expf(-.58f*sh))*glow;
            V bounce=V{.013f,.024f,.041f}*(.43f+ao)+V{.105f,.18f,.305f}*(ao*.69f+.062f);
            V key=V{1.f,.52f,.251f}*(.071f+.038f*forward+lum*.56f);
            V light=key*direct+bounce+V{.079f,.05f,.026f}*(lum*.97f);
            float fog=1.f-expf(-.0049f*t);
            V dust=haze*(.57f+.224f*forward*.12f);
            light=mix(light,dust,fog);
            float d=1.f-expf(-thick);
            sum=sum+light*(alpha*d);
            alpha*=1.f-d;
            if(alpha<.003f)break;
        }
    }
    V result=surface*alpha+sum;
    result=result+V{1.f,.56f,.266f}*(expf(-12.f*(1.f-mu))*.109f);
    float cir=fbm(V{rd.x*12.f,rd.y*13.13f,rd.z*93.f},6);
    float horizon=sstep(-.028f,.046f+.087f*cir,u);
    V lo=mix({.123f,.228f,.377f},{.816f,.479f,.298f},lum)+glare*.55f;
    lo=lo*(.86f+.25f*cir);
    float rim=sstep(-.23f,-.038f,u);
    return mix({.088f,.142f,.227f},mix(lo,result,horizon),rim);
}
void rgbe(float r,float g,float b,unsigned char *p){
    float v=max(r,max(g,b));
    int expo;
    float m=frexpf(max(0.000001f,v),&expo)*256.f/max(v,0.000001f);
    for(float col:{r,g,b})*p++=(unsigned char)clamp(col*m,0.f,255.f);
    *p=(unsigned char)(expo+128);
}
int main(int argc,char**argv){
 if(argc<7)return 1;
 string path(argv[1]);int W=atoi(argv[2]),H=atoi(argv[3]),seed=atoi(argv[4]),steps=atoi(argv[5]);
 float az=atof(argv[6])*pi/180,el=(argc>=8?atof(argv[7]):9)*pi/180;
 ss=spherical(-84*pi/180.f,el);
 int full=argc>8?atoi(argv[8]):0;
 const float span=full?2*pi:1.68f;
 float vmin=full?-.245f:-.096f,vmax=full?pi*.5f:.506f;
 mt19937 gen(seed);uniform_real_distribution<float> u(.0f,1.f);
 for(auto& i:rnd)i=u(gen);
 vector<unsigned char> pixels(W*H*4);
 vector<unsigned char> preview(W*H*3);
 double now=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic,1)
 for(int y=0;y<H;y++){
    for(int x=0;x<W;x++){
        float a=az+span*(.5f-(x+.5f)/W);
        float b=mix(vmax,vmin,(y+.5f)/H);
        V ray=spherical(a,b);
        V c=march(ray,steps,rnd[(x*139+y*23)&65535]);
        int offset=y*W+x;
        rgbe(c.x,c.y,c.z,&pixels[4*offset]);
        int j=0;
        for(float f:{c.x,c.y,c.z})preview[3*offset+j++]=(unsigned char)min(255.f,powf(f/(1+f),.5f)*291.f);
    }
 }
 if(full){
    FILE *out=fopen((path+".hdr").c_str(),"wb");
    fprintf(out,"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n",H,W);
    for(int r=0;r<H;r++){
        fputc(2,out);fputc(2,out);fputc(W>>8,out);fputc(W&255,out);
        for(int channel=0;channel<4;channel++){
            for(int x=0;x<W;){
                int n=min(W-x,127);
                fputc(n,out);
                for(int j=0;j<n;j++)fputc(pixels[(r*W+x+j)*4+channel],out);
                x+=n;
            }
        }
    }
    fclose(out);
 }
 FILE *previewFP=fopen((path+".ppm").c_str(),"wb");
 fprintf(previewFP,"P6\n%d %d\n255\n",W,H);
 fwrite(&preview[0],1,preview.size(),previewFP);
 fclose(previewFP);
 printf("sky %s: %.2fs\n",path.c_str(),omp_get_wtime()-now);
}