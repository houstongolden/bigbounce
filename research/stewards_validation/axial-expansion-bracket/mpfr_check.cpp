// Independent enclosure of the axial clock ordering with directed MPFR endpoints.
#include <mpfr.h>
#include <array>
#include <cassert>
#include <vector>
#include <cmath>
#include <iostream>
#include <string>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
constexpr auto down=MPFR_RNDD, up=MPFR_RNDU;
struct R {
    mpfr_t v;
    R(){mpfr_init2(v,192);mpfr_set_zero(v,1);}
    R(const R& x):R(){*this=x;}
    R& operator=(const R& x){mpfr_set(v,x.v,down);return *this;}
    ~R(){mpfr_clear(v);}
};
struct I {
    R l,h;
    I(long n=0){mpfr_set_si(l.v,n,down);h=l;}
    explicit I(const string& s){
        int a=mpfr_set_str(l.v,s.c_str(),10,down),b=mpfr_set_str(h.v,s.c_str(),10,up);
        assert(!a&&!b);
    }
    double size()const{return max(abs(mpfr_get_d(l.v,down)),abs(mpfr_get_d(h.v,up)));}
    bool pos()const{return mpfr_sgn(l.v)>0;}
    bool neg()const{return mpfr_sgn(h.v)<0;}
    bool inside(const I& b)const{return mpfr_less_p(b.l.v,l.v)&&mpfr_less_p(h.v,b.h.v);}
    void show()const{mpfr_printf("[%.12RDe, %.12RUe]",l.v,h.v);}
};
I hull(I a,const I& b){
    if(mpfr_less_p(b.l.v,a.l.v))a.l=b.l;
    if(mpfr_less_p(a.h.v,b.h.v))a.h=b.h;
    return a;
}
I operator+(const I& a,const I& b){
    I c;mpfr_add(c.l.v,a.l.v,b.l.v,down);mpfr_add(c.h.v,a.h.v,b.h.v,up);return c;
}
I operator-(const I& a,const I& b){
    I c;mpfr_sub(c.l.v,a.l.v,b.h.v,down);mpfr_sub(c.h.v,a.h.v,b.l.v,up);return c;
}
I operator*(const I& a,const I& b){
    I c;R t;
    // Sign-definite fast path. Fall back to all four corners otherwise.
    if((a.pos()||a.neg())&&(b.pos()||b.neg())){
        const R& al=b.pos()?a.l:a.h;
        const R& ah=b.pos()?a.h:a.l;
        const R& bl=a.pos()?b.l:b.h;
        const R& bh=a.pos()?b.h:b.l;
        mpfr_mul(c.l.v,al.v,bl.v,down);
        mpfr_mul(c.h.v,ah.v,bh.v,up);
        return c;
    }
    mpfr_mul(c.l.v,a.l.v,b.l.v,down);mpfr_mul(c.h.v,a.l.v,b.l.v,up);
    for(auto x:{&a.l,&a.h})for(auto y:{&b.l,&b.h}){
        if(x==&a.l&&y==&b.l)continue;
        mpfr_mul(t.v,x->v,y->v,down);if(mpfr_less_p(t.v,c.l.v))c.l=t;
        mpfr_mul(t.v,x->v,y->v,up);if(mpfr_less_p(c.h.v,t.v))c.h=t;
    }
    return c;
}
struct Singular{};
I operator/(const I& a,const I& b){
    if(!b.pos()&&!b.neg())throw Singular{};
    I c;mpfr_ui_div(c.l.v,1,b.h.v,down);mpfr_ui_div(c.h.v,1,b.l.v,up);return a*c;
}
I root(const I& a){
    assert(a.pos());I c;mpfr_sqrt(c.l.v,a.l.v,down);mpfr_sqrt(c.h.v,a.h.v,up);return c;
}
I ex(const I& a){
    I c;mpfr_exp(c.l.v,a.l.v,down);mpfr_exp(c.h.v,a.h.v,up);return c;
}
// A straight-line program. Each node stores Taylor coefficients of its value.
constexpr int N=16;
struct Node { char op; int a,b; array<I,N+1> v; };
vector<Node> graph;
struct J {
    int i;
    J(char op,int a,int b):i(graph.size()){graph.push_back({op,a,b,{}});}
    J(I x):J('c',0,0){graph[i].v[0]=x;}
    J(long n):J(I(n)){}
};
J operator+(J a,J b){return J('+',a.i,b.i);}
J operator-(J a,J b){return J('-',a.i,b.i);}
J operator*(J a,J b){return J('*',a.i,b.i);}
J operator/(J a,J b){return J('/',a.i,b.i);}
J ex(J a){return J('e',a.i,0);}
using V=vector<I>;
vector<J> rates;
int guard; bool endpointOnly=false;
void evaluate(int k){
    for(auto& node:graph){
        if(node.op=='X'&&!endpointOnly)continue;
        auto &v=node.v,&a=graph[node.a].v,&b=graph[node.b].v;
        I sum;
        switch(node.op){
        case 'c': case 'v': continue;
        case '+':v[k]=a[k]+b[k];break;
        case '-':v[k]=a[k]-b[k];break;
        case '*':
            for(int j=0;j<=k;j++)sum=sum+a[j]*b[k-j];
            v[k]=sum;break;
        case 'X': case '/':
            for(int j=1;j<=k;j++)sum=sum+b[j]*v[k-j];
            v[k]=(a[k]-sum)/b[0];break;
        case 'e':
            if(!k)v[k]=ex(a[0]);
            else{
                for(int j=1;j<=k;j++)sum=sum+(I(j)*a[j])*v[k-j];
                v[k]=sum/I(k);
            }
        }
        assert(mpfr_number_p(v[k].l.v)&&mpfr_number_p(v[k].h.v));
        assert(mpfr_lessequal_p(v[k].l.v,v[k].h.v));
    }
    if(!graph[guard].v[0].pos()||!graph[2].v[0].pos())throw Singular{};
}
void load(I t,const V& x){
    graph[0].v[0]=t;graph[0].v[1]=1;
    for(size_t i=0;i<x.size();i++)graph[i+1].v[0]=x[i];
    evaluate(0);
}
void expand(int order){
    for(int k=1;k<=order;k++){
        for(size_t j=0;j<rates.size();j++)
            graph[j+1].v[k]=graph[rates[j].i].v[k-1]/I(k);
        if(k<order)evaluate(k);
    }
}
bool step(I t,I h,V& x){
    I dt=hull(0,h),span=hull(-1,1);
    V box=x;
    load(t,x);
    for(size_t j=0;j<x.size();j++)
        box[j]=x[j]+span*(2*h*graph[rates[j].i].v[0]+span*I("1e-42"));
    for(int pass=0;;pass++){
        if(pass==7)return false;
        load(t+dt,box);
        bool ok=true;
        for(size_t j=0;j<x.size();j++){
            I pic=x[j]+dt*graph[rates[j].i].v[0];
            if(!pic.inside(box[j])){
                ok=false;box[j]=hull(box[j],x[j]+span*2*(pic-x[j]));
            }
        }
        if(ok)break;
    }
    expand(N);
    I hn=1;
    for(int k=0;k<N;k++)hn=hn*h;
    V rem=x;
    for(size_t j=0;j<x.size();j++){
        rem[j]=hn*graph[j+1].v[N];
        if(rem[j].size()>1e-32)return false;
    }
    load(t,x);expand(N-1);
    for(size_t j=0;j<x.size();j++){
        auto& v=graph[j+1].v;
        I p=v[N-1];
        for(int k=N-2;k>=0;k--)p=v[k]+h*p;
        x[j]=p+rem[j];
    }
    return true;
}
void evolve(I t,I end,int dir,V& x){
    I h=I(dir)/1024;
    int steps=0,good=0;
    while(true){
        bool last=(I(dir)*(t+h-end)).pos();
        I delta=last?end-t:h;
        assert((I(dir)*delta).pos()&&delta.size()>1e-16);
        bool ok=false;
        try{ok=step(t,delta,x);}catch(Singular&){}
        if(!ok){h=h/2;good=0;continue;}
        t=t+delta;
        if(++steps>50000)abort();
        if(last)break;
        if(++good==12){h=h*2;good=0;}
    }
    cout<<" steps "<<steps<<flush;
}
I enclosure(string s,int sign){
    I mid(s),radius("1e-38");
    auto f=[](I t){return ex(t*root(50))+ex(t*(0-root(200)))-I("2.2");};
    assert((I(sign)*f(mid-radius)).neg()&&(I(sign)*f(mid+radius)).pos());
    return mid+hull(-1,1)*radius;
}
I leftEdge=enclosure("-.02039252800916616066999136772132734321276",-1);
I rightEdge=enclosure(".09314315886078981021481795370149332427275",1);
V bounce(I s){
    I X=(I(".1")+root(I(".01")+60*(I("1e-8")-3*s*s)))/30;
    return {0,root(2*X),s};
}
struct Model {int a,c;string r[3];};
Model mixed{300,600000,{".409808",".433156",".455998"}};
Model cubic{0,2000000,{".350791",".366931",".382334"}};
I band=hull(0,1);
struct Endpoint {int value,deriv,coef;};
vector<Endpoint> obs;
void program(const Model* model){
    graph.clear();rates.clear();obs.clear();
    J t('v',0,0);
    vector<J> v;
    for(int i=0;i<(model?4+9*3:3);i++)v.emplace_back('v',0,0);
    // Slot zero is time. Input indices 1..dim belong to the state.
    J H=v[0],y=v[1],s=v[2],X=y*y/2;
    auto profile=[&](I amp,I a,I b){
        J l=ex(t*a),r=ex(t*b),f=amp/(l+r);
        return pair<J,J>(f,(0-f)*(l*a+r*b)/(l+r));
    };
    auto [g,gp]=profile(I("2.2"),0-root(200),root(50));
    auto [V0,Vp]=profile(I("-2e-8"),0-root(20),100*root(20));
    J ray=(1-g+5*X)*X-V0+3*(H*H+s*s);
    J den=1-g+30*X+I(".018")*H*y+I(".000054")*X*X;
    J dy=(I(".009")*X*ray+gp*X-Vp-3*H*y*(1-g+10*X+I(".009")*H*y))/den;
    J dH=I(".003")*X*dy-ray/2,C=X*den;
    guard=C.i;
    rates={dH/y,dy/y,(0-3*H*s)/y};
    if(!model)return;
    J q=v[3],b=I(".003")*y*y*y,D=H-s-b/2,d=3*s;
    J F=1+X*X*(model->a+model->c*X),G=1-X*X*(3*model->a+5*model->c*X);
    rates.push_back((0-2*(H+2*s))*q/y);
    for(int clock=0;clock<3;clock++){
        I r(model->r[clock]);
        for(int block=0;block<2;block++){
            J x(block?band:r*r);
            int i=4+9*clock+3*block;
            J z=v[i],p=v[i+1],T=v[i+2],L=d*d+G*q*x;
            J lapse=(D*p-L*z)/C;
            J A=F*q*x-3*d*d,B=d+3*H;
            rates.insert(rates.end(),{(d*z+D*lapse)/y,(A*z+L*lapse-B*p)/y,(0-lapse)/y});
            J f=3*dH-q*x;
            // Kinetic graphs need dy != 0 only at the endpoints.
            J factor=3*b/2;
            J tilt=J('X',y.i,dy.i);if(clock==1)factor=factor-f*tilt;
            J R=0-p-factor*lapse;
            if(clock==0)R=R+f*T;
            J coeff=1+factor*D/C;
            int deriv=-1;
            if(block){
                J dz=v[i+3],dp=v[i+4],dT=v[i+5];
                J dl=(D*dp-L*dz-G*q*z)/C;
                rates.insert(rates.end(),{(d*dz+D*dl)/y,
                    (A*dz+F*q*z+L*dl+G*q*lapse-B*dp)/y,(0-dl)/y});
                J dr=0-dp-factor*dl;
                if(clock==1)dr=dr-q*tilt*lapse;
                if(clock==0)dr=dr+f*dT-q*T;
                deriv=dr.i;
            }
            obs.push_back({R.i,deriv,coeff.i});
        }
    }
}
I get(int n){return graph[n].v[0];}
V prepare(I seed,int sign){
    program(nullptr);
    V z=bounce(seed);
    evolve(0,leftEdge,-1,z);
    I H=z[0],s=z[2];
    assert(H.neg()&&s.pos());
    I res=101*s*s-H*H;
    cout<<" calibration ";res.show();cout<<endl;
    if(sign)assert((sign*res).pos());
    return z;
}
void check(const Model& m,V z,I seed){
    program(&m);
    z.push_back(z[0]*z[0]);z.resize(31);
    for(int i=4;i<31;i+=9)z[i]=z[i+3]=1;
    endpointOnly=true;
    load(leftEdge,z);
    for(int k=0;k<6;k++){
        auto o=obs[k];I c=get(o.coef);assert(c.pos());
        z[5+9*(k/2)+3*(k%2)]=get(o.value)/c;
    }
    load(leftEdge,z);
    for(int k=1;k<6;k+=2)z[11+9*(k/2)]=get(obs[k].deriv)/get(obs[k].coef);
    endpointOnly=false;
    evolve(leftEdge,0,1,z);
    V init=bounce(seed);
    for(int j=0;j<3;j++){
        assert(!(z[j]-init[j]).pos()&&!(z[j]-init[j]).neg());
        z[j]=init[j];
    }
    evolve(0,rightEdge,1,z);
    endpointOnly=true;
    load(rightEdge,z);
    cout<<" model "<<m.c<<endl;
    I prev=0;
    for(int k=0;k<3;k++){
        I r(m.r[k]),value=get(obs[2*k].value),deriv=get(obs[2*k+1].deriv);
        cout<<"clock "<<k<<" value ";value.show();cout<<" derivative ";deriv.show();cout<<endl;
        assert(deriv.neg());
        I result=root(r*r-value/deriv);
        cout<<"r ";result.show();cout<<endl;
        assert((result-prev).pos()&&(1-result).pos());
        prev=result;
    }
    endpointOnly=false;
}
int main(){
    graph.reserve(1000);
    for(long a=-3;a<=3;a++)for(long b=a;b<=3;b++)
        for(long c=-3;c<=3;c++)for(long e=c;e<=3;e++){
            I A=hull(a,b),B=hull(c,e);
            I product=A*B;
            for(long i:{a,b})for(long j:{c,e}){
                I diff=I(i*j)-product;
                assert(!diff.neg()&&!diff.pos());
            }
        }
    I mid("1.7725099365127051e-6"),rad("3e-22"),seed=mid+hull(-1,1)*rad;
    prepare(mid-rad,-1);prepare(mid+rad,1);
    V start=prepare(seed,0);
    check(mixed,start,seed);
    check(cubic,start,seed);
    cout<<"PASS: both models, three ordered roots each"<<endl;
}
