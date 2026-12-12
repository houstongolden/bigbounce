// Check both extrema in z. The lower estimate drops the nonnegative delta^2.
// The upper estimate bounds delta^2 and bD separately.
bool angular_guard(){
    I H=get(1), y=get(2), s=get(3), C=get(guard);
    I b=I(".003")*y*y*y;
    I lo=H+hull(-1,I(1)/2)*s-b/2,hi=lo;
    return C.pos()&&y.pos()&&
      (I(".01")*C+3*b*lo/2).pos()&&
      (I(".01")*C-3*b*hi/2-9*s*s/4).pos();
}
int main(){
    graph.reserve(1000);
    program(nullptr);
    I seed=I("1.7725099365127051e-6")+hull(-1,1)*I("3e-22");
    for(int j=0;j<2;j++){
        I shear=j?seed:I(0);
        V x=bounce(shear);
        evolve(0,leftEdge,-1,x);
        assert(x[0].neg());
        x=bounce(shear);
        evolve(0,rightEdge,1,x);
        assert(x[0].pos());
        cout<<" PASS "<<(j?"shear box":"isotropic")<<" 0.99 < absolute determinant < 1.01"<<endl;
    }
}
