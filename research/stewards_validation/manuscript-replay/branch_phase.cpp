#define stage internal_stage
#define accept_phase internal_accept
#include "phase_stage.hpp"
#undef accept_phase
#undef stage
I extra[4],sums[4],seed;
bool exterior=false;
bool stage(I h){
    if(!internal_stage(h))return false;
    I H=get(1),y=get(2),s=get(3),X=y*y/2;
    if(exterior&&(!((H-s-I(".0015")*y*y*y).neg())||
        (!(H.pos()||H.neg())&&!(y*get(rates[0].i)).neg())))return false;
    extra[0]=root(1+2000000*X*X*X)*pending[0];
    extra[1]=hull(H+2*s,0-H-2*s)*pending[0];
    extra[2]=s/seed*pending[0];
    extra[3]=seed/s*(1+2000000*X*X*X)*pending[0];
    return true;
}
void accept_phase(){
    internal_accept();
    for(int i:{0,1,2,3})sums[i]=sums[i]+extra[i];
}
void report(bool early){
    I drift=ex(sums[1]);
    cout<<" duration ";total[0].show();cout<<" K factor ";drift.show();cout<<endl;
    for(int j:{0,1}){
        I phase=root(qbox[j])*drift*total[j+1];
        cout<<(j?"mixed":"cubic")<<" scalar ";phase.show();cout<<endl;
        assert((I(".1")-phase).pos());
    }
    I tensor=I("8.906660565627987e-6")*drift*sums[0];
    cout<<"tensor fundamental ";tensor.show();cout<<" third ";(3*tensor).show();cout<<endl;
    assert((I(".062")-3*tensor).pos());
    I k=I("8.906660565627987e-6"), B=sums[2]*sums[3]*k*k*drift*drift;
    cout<<" fundamental integral product "; B.show();
    assert((I(".004")-9*B).pos());
    if(early){
        I A("0.8192279148168076");
        I P=I("0.46656965309535636")*I("1.094606789093913e-5");
        I variation=(P*sums[2]+B*A)/(1-B);
        cout<<" maximum amplitude change bound ";variation.show();
        assert((I(".003")-variation).pos());
    }
    cout<<endl;
}
void run(I input){
    seed=input;seen=hit=exterior=false;
    for(auto& v:total)v=0;
    for(auto& v:sums)v=0;
    cout<<"seed ";seed.show();cout<<endl;
    program(nullptr);
    V z=bounce(seed);
    evolve(0,rightEdge,1,z);
    assert((z[0]-z[2]-I(".0015")*z[1]*z[1]*z[1]).pos()&&seen);
    z=bounce(seed);
    evolve(0,leftEdge,-1,z);
    assert(z[0].neg());
    exterior=true;
    evolve(leftEdge,I("-.16"),-1,z);
    assert(z[0].neg());
    report(true);
    evolve(I("-.16"),I("-.355"),-1,z);
    assert(z[0].neg());
    evolve(I("-.355"),I("-.357"),-1,z);
    assert(z[0].pos());
    report(false);
}

int main(){
    graph.reserve(1000);
    run(I("1.7725099365127051e-6")+hull(-1,1)*I("3e-22"));
    run(I("1.7725104203235656e-6")+hull(-1,1)*I("3e-22"));
}
