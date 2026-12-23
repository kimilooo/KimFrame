// KimFrame CPU preview. Input is one camera, one point light and a world per frame.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <vector>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <cstdio>
#endif
using namespace std;
struct V {
    double x,y,z;
    V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
    V operator*(double k)const{return{x*k,y*k,z*k};}
    V operator*(V b)const{return{x*b.x,y*b.y,z*b.z};}
    double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double len()const{return sqrt(dot(*this));}
    V unit()const{return *this*(1/max(1e-10,len()));}
};
istream& operator>>(istream& i,V& v){return i>>v.x>>v.y>>v.z;}
struct Body {int type; V center,half,color; double glow;};
vector<Body> world;
V lamp,tint;
double energy;
struct Hit { double t; int id=-1; V n{}; };
Hit trace(V origin,V d,double limit,bool shadow=false){
    Hit best{limit};
    V inv{1/(abs(d.x)<1e-12?1e-12:d.x),1/(abs(d.y)<1e-12?1e-12:d.y),1/(abs(d.z)<1e-12?1e-12:d.z)};
    for(int i=0;i<(int)world.size();i++){
        auto &b=world[i];
        if(shadow && b.glow>0) continue;
        V q=origin-b.center;
        double t;
        V n;
        if(b.type==0){
            double k=q.dot(d), det=k*k-q.dot(q)+b.half.x*b.half.x;
            if(det<0) continue;
            t=-k-sqrt(det);
            if(t<.0001 || t>=best.t) continue;
            n=(q+d*t).unit();
        }else{
            V m=q*inv*(-1), h=b.half*V{abs(inv.x),abs(inv.y),abs(inv.z)};
            V a=m-h,z=m+h;
            t=max({a.x,a.y,a.z});
            if(t<.0001 || t>=best.t || t>min({z.x,z.y,z.z})) continue;
            n=t==a.x?V{-copysign(1.,d.x),0,0}:t==a.y?V{0,-copysign(1.,d.y),0}:V{0,0,-copysign(1.,d.z)};
        }
        best={t,i,n};
        if(shadow) break;
    }
    return best;
}
V shade(V eye,V d,bool bounce){
    Hit hit=trace(eye,d,1000);
    V sky=V{.038,.077,.17}*(.35+exp(-5*abs(d.y)));
    V c=sky;
    if(hit.id>=0){
        auto &b=world[hit.id];
        V n=hit.n,p=eye+d*hit.t+n*.001, l=lamp-p;
        double r=l.len();
        l=l.unit();
        double k=max(0.,n.dot(l))*energy/(1+r*r);
        if(k>0 && trace(p,l,r,true).id>=0) k*=.025;
        V base=b.color;
        if(p.y<.005 && n.y>.99){
            if(abs(remainder(p.x,2.))<.012 || abs(remainder(p.z,2.))<.012) base=base*.32;
        }
        c=base*(V{.09,.16,.32}*(.42+.48*n.y+.26*n.x)+tint*k+V{1,1,1}*b.glow);
        if(bounce && p.y<.005 && n.y>.99)
            c=c*.75+shade(p,V{d.x,-d.y,d.z},false)*(.17+.44*pow(1+d.y,5));
        double fog=1-exp(-.024*hit.t);
        c=c*(1-fog)+sky*fog;
    }
    V delta=lamp-eye;
    double f=delta.dot(d);
    if(f>0 && f<hit.t+.6){
        double dist=(delta-d*f).len();
        c=c+tint*(energy*.036*exp(-3*dist));
    }
    return c;
}
int main(){
#ifdef _WIN32
    // The RGB byte stream must reach FFmpeg without newline translation.
    if (_setmode(_fileno(stdout), _O_BINARY) == -1) return 4;
#endif
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int w,h,count;
    if(!(cin>>w>>h) || w<1 || h<1 || w>4096 || h>4096) return 1;
    vector<unsigned char> rgb(w*h*3);
    V eye,aim;
    double vfov;
    while(cin>>eye>>aim>>vfov>>lamp>>tint>>energy>>count){
        if(count<0 || count>512) return 2;
        world.resize(count);
        for(auto &b:world) if(!(cin>>b.type>>b.center>>b.half>>b.color>>b.glow)) return 3;
        V f=(aim-eye).unit(),right=f.cross({0,1,0}).unit(),up=right.cross(f);
        double scale=2*tan(vfov*.00872664626)/h;
        #pragma omp parallel for schedule(dynamic,8)
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            V d=(f+right*((x+.5-w*.5)*scale)+up*((h*.5-y-.5)*scale)).unit();
            V c=shade(eye,d,true);
            int j=(y*w+x)*3;
            for(double v:{c.x,c.y,c.z}) rgb[j++]=255*sqrt(max(0.,v)/(1+max(0.,v)));
        }
        cout.write((char*)rgb.data(),rgb.size());
    }
}
