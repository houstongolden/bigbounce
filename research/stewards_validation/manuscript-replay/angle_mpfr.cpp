// Appended to the existing MPFR integrator by angle_mpfr.sh.
// Called with the entire Picard tube loaded in the arithmetic graph.
bool angular_guard(){
    I H=get(1), y=get(2), s=get(3), C=get(guard);
    I Hd=y*get(rates[0].i), yd=y*get(rates[1].i);
    I X=y*y/2, f=2000000*X*X*X, F=1+f, G=1-5*f;
    I Gd=(0-15*f)*2*yd/y;
    for(int q:{-2,1}){
        I p=H+q*s/2, ell=H-q*s;
        I delta=(q+2)*s/2;
        I D=p-I(".0015")*y*y*y;
        I Dd=Hd-3*q*H*s/2-I(".0045")*y*y*yd;
        // Kinetic-normalized top left times C. Off-diagonal squared times C.
        I top=D*(ell*G+Gd-F*D)-G*Dd+(F-2*G)*delta*delta;
        I off=6*f*delta;
        for(I bound:{I(".35"),I(13)}){
            I gap=F-bound;
            if(!((top-bound*C)*gap-off*off).pos())return false;
        }
        if(!(F-I(".35")).pos()||!(I(13)-F).pos())return false;
    }
    return s.pos();
}
int main(){
    graph.reserve(1000);
    I mid("1.7725099365127051e-6"),rad("3e-22"),seed=mid+hull(-1,1)*rad;
    prepare(mid-rad,-1);
    prepare(mid+rad,1);
    prepare(seed,0);
    V z=bounce(seed);
    evolve(0,rightEdge,1,z);
    assert(z[0].pos());
    cout<<" PASS: 0.35 < scaled squared speeds < 13"<<endl;
}
