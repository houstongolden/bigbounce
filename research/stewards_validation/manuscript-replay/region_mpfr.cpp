// Reuse the directed MPFR stepper. Reject any tube that cannot prove its signs.
bool seen=false;
bool angular_guard(){
    I H=get(1), y=get(2), s=get(3), C=get(guard);
    I Hd=y*get(rates[0].i), yd=y*get(rates[1].i);
    I X=y*y/2;
    const bool witness=I("-.015384").inside(get(0));
    for(int q:{-2,1}){
        I p=H+q*s/2, ell=H-q*s;
        I delta=(q+2)*s/2;
        I D=p-I(".0015")*y*y*y;
        I Dd=Hd-3*q*H*s/2-I(".0045")*y*y*yd;
        auto check=[&](I a,I c,I lo,bool negative){
            I v=a*X*X,w=c*X*X*X,F=1+v+w,G=1-3*v-5*w;
            I Gd=(0-12*v-30*w)*yd/y;
            I top=D*(ell*G+Gd-F*D)-G*Dd+(F-2*G)*delta*delta;
            I off=(4*v+6*w)*delta;
            auto det=[&](I b){return (top-b*C)*(F-b)-off*off;};
            if(negative)return D.neg()&&F.pos()&&
                (q==1?det(I("-.00001")).neg():det(0).pos());
            return (F-lo).pos()&&(16-F).pos()&&det(lo).pos()&&det(16).pos();
        };
        for(int a:{-300,300})for(int c:{1500000,2500000})
            if(!check(a,c,I(".13"),false))return false;
        if(!check(I("295.2"),622400,I(".00001"),false))return false;
        if(witness&&(!check(300,600000,0,true)||!check(I("295.23"),622260,0,true)))
            return false;
    }
    if(witness)seen=true;
    return s.pos();
}
int main(){
    graph.reserve(1000);
    I mid("1.7725099365127051e-6"),rad("3e-22"),seed=mid+hull(-1,1)*rad;
    program(nullptr);
    V x=bounce(seed);
    evolve(0,leftEdge,-1,x);
    assert(seen&&x[0].neg());
    cout<<" incoming including negative witnesses"<<endl;
    x=bounce(seed);
    evolve(0,rightEdge,1,x);
    assert(x[0].pos());
    cout<<" outgoing. PASS: rectangle, t=0.016, both negative witnesses"<<endl;
}
