// Every accepted tube containing an axial D zero must make G negative.
// Bound the physical squared wave number cancelling the axial lapse response.
bool sheared;
int hits;
bool angular_guard(){
    I H=get(1),y=get(2),s=get(3),C=get(guard);
    I b=I(".003")*y*y*y,X=y*y/2,D=H-s-b/2;
    if(!C.pos()||!y.pos()||!(I(".01")*C+3*b*D/2).pos()||
       !(I(".01")*C-3*b*D/2).pos())return false;
    if(sheared&&!s.pos())return false;
    I CL=C+3*b*D/2;
    for(I G:{1-900*X*X-3000000*X*X*X,1-10000000*X*X*X})
        if(!(3*b*G/(8*CL)).inside(hull(I("-.05"),I(".05"))))return false;
    if(D.pos()||D.neg())return true;
    I Ddot=y*(get(rates[0].i)-get(rates[2].i)-I(".0045")*y*y*get(rates[1].i));
    if(!Ddot.pos())return false;
    for(int model:{0,1}){
        I G=model?1-900*X*X-3000000*X*X*X:1-10000000*X*X*X;
        if(!G.neg())return false;
        if(sheared){
            I q=9*s*s/(0-G);
            I bracket=model?hull(I("1.7e-10"),I("1.8e-10")):hull(I("1e-11"),I("1.1e-11"));
            if(!q.inside(bracket))return false;
        }
    }
    hits++;
    return true;
}
int main(){
    graph.reserve(1000);
    program(nullptr);
    I seed=I("1.7725099365127051e-6")+hull(-1,1)*I("3e-22");
    for(int j=0;j<2;j++){
        sheared=j;hits=0;
        V x=bounce(j?seed:I(0));
        evolve(0,leftEdge,-1,x);
        assert((x[0]-x[2]-I(".0015")*x[1]*x[1]*x[1]).neg());
        x=bounce(j?seed:I(0));
        evolve(0,rightEdge,1,x);
        assert((x[0]-x[2]-I(".0015")*x[1]*x[1]*x[1]).pos());
        assert(hits>0);
        cout<<" PASS "<<(j?"positive shear, cubic q* in (1,1.1)e-11, mixed in (1.7,1.8)e-10":"isotropic, q*=0")
            <<", absolute curvature coefficient below .05 throughout, both G negative and Ddot positive at all axial D zeros"<<endl;
    }
}
