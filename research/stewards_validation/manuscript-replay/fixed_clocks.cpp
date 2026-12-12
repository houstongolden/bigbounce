// Fixed-step long-double check of two independent initial columns.
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using R=long double;
using B=array<R,4>; // H, field velocity, log volume, log axial scale
using X=array<R,6>; // two copies of curvature, canonical momentum, velocity divergence
constexpr R seed=1.7725099365127051e-6L;
constexpr R in=-.02039252800916616066999136772132734321276L;
constexpr R out=.09314315886078981021481795370149332427275L;

template<class State> State plusrate(State x,State dx,R h){
    for(size_t j=0;j<x.size();j++)x[j]+=h*dx[j];
    return x;
}
template<class State,class Func> State step(State x,R t,R h,Func f){
    auto a=f(t,x),b=f(t+h/2,plusrate(x,a,h/2));
    auto c=f(t+h/2,plusrate(x,b,h/2)),e=f(t+h,plusrate(x,c,h));
    for(size_t j=0;j<x.size();j++)x[j]+=h*(a[j]+2*b[j]+2*c[j]+e[j])/6;
    return x;
}
array<R,2> profile(R t,R amp,R a,R b){
    R l=exp(a*t),r=exp(b*t),v=amp/(l+r);
    return {v,-v*(a*l+b*r)/(l+r)};
}
struct Point{
    R y,H,s,w,D,d,C,F,G,scale,hd,yd;
};
B rates(R t,B x,Point* p=nullptr){
    auto [H,y,V,L]=x;
    auto [g,gp]=profile(t,2.2L,-sqrt(200.L),sqrt(50.L));
    auto [pot,vp]=profile(t,-2e-8L,-sqrt(20.L),100*sqrt(20.L));
    R s=seed*exp(-V),z=y*y/2,b=.003L*y*y*y;
    // Solve differentiated Friedmann and Raychaudhuri for proper rates.
    R a=6*H-3*b,c=-y*(1-g+30*z+.027L*H*y),e=-.003L*y*y;
    R f=(vp-gp*z)*y-18*H*s*s,j=-2*z*(1-g+10*z)-3*H*b-6*s*s;
    R hd=(f*e-c*j)/(a*e-2*c),yd=(a*j-2*f)/(a*e-2*c);
    if(p)*p={y,H,s,2e-5L*exp(-V),H-s-b/2,3*s,z*(1-g+30*z)+3*H*b+.75L*b*b,0,0,exp(-2*L),hd,yd};
    return {hd/y,yd/y,3*H/y,(H+2*s)/y};
}
vector<Point> trajectory(int n){
    vector<Point> a(4*n+1);
    R z=(.1L+sqrt(.01L-60*(3*seed*seed-1e-8L)))/30;
    for(int dir:{-1,1}){
        B x={0,sqrt(2*z),0,0};
        R h=(dir<0?in:out)/(2*n);
        for(int i=0;i<=2*n;i++){
            rates(i*h,x,&a[2*n+dir*i]);
            if(i<2*n)x=step(x,i*h,h,[](R t,B y){return rates(t,y);});
        }
    }
    R norm=a[0].H*a[0].H/a[0].scale;
    for(auto& p:a){
        p.scale*=norm;
        assert(p.C>0&&p.y>0);
    }
    return a;
}

R determinant(const vector<Point>& a,R r,int clock){
    auto calc=[&](R idx,X x,bool measure=false,bool start=false){
        auto p=a[size_t(idx)];
        R q=p.scale*r*r;
        X result{};
        for(int i:{0,3}){
            R u=x[i],m=x[i+1],vel=x[i+2];
            R alpha=(p.D*p.w*m-((p.D+p.d)*p.d+p.G*q)*u)/p.C;
            R ud=p.d*u+p.D*alpha;
            R shift=p.w*m+ud-(2*p.D+p.d)*alpha;
            if(measure){
                R T=clock==1?p.y*alpha/p.yd:clock==0&&!start?-vel/q:0;
                result[i]=2*ud-shift-3*p.H*alpha+(3*p.hd-q)*T;
            }else{
                result[i]=ud/p.y;
                result[i+1]=(p.F*q*u+p.G*q*alpha-p.d*shift)/(p.w*p.y);
                result[i+2]=(-2*(p.H+2*p.s)*vel+q*alpha)/p.y;
            }
        }
        return result;
    };
    X x={1,0,0,0,1,0};
    auto begin=calc(0,x,true,true);
    size_t n=(a.size()-1)/4;
    for(size_t i=0;i<2*n;i++){
        R h=(i<n?-in:out)/n;
        x=step(x,0,h,[&](R t,X y){return calc(2*i+round(2*t/h),y);});
    }
    assert(abs(x[0]*x[4]-x[1]*x[3]-1)<1e-9L);
    auto end=calc(4*n,x,true);
    return begin[0]*end[3]-begin[3]*end[0];
}
int main(){
    printf("long double bytes %zu\n",sizeof(R));
    for(int n:{512,1024,2048,4096}){
        auto a=trajectory(n);
        for(bool mixed:{true,false}){
            for(auto& p:a){
                R z=p.y*p.y/2,b=mixed?300*z*z:0,c=(mixed?6e5L:2e6L)*z*z*z;
                p.F=1+b+c;p.G=1-3*b-5*c;
            }
            printf("%d %s",n,mixed?"mixed":"cubic");
            for(int clock:{0,1,2}){
                R l=.25L,h=.55L;
                R fl=determinant(a,l,clock),fh=determinant(a,h,clock);
                assert(fl*fh<0);
                for(int k=0;k<46;k++){
                    R mid=(l+h)/2, fm=determinant(a,mid,clock);
                    assert(isfinite(fm));
                    if(fm*fl<=0)h=mid;
                    else l=mid;
                }
                printf(" %.13Lf",(h+l)/2);
            }
            puts("");fflush(stdout);
        }
    }
}
