I get(int n){return graph[n].v[0];}
bool active=false;
int hits=0;
I times,kinetic,targets;
const Model* current;
I entryBand=hull(I("9e-12"),I("2e-10"));
bool stage(){
    if(!active)return true;
    I H=get(1),y=get(2),s=get(3),U=get(6);
    I D=H-s-I(".0015")*y*y*y;
    if(!get(guard).pos()||!y.pos())return false;
    if(D.pos()||D.neg())return true;
    I yd=y*get(rates[1].i);
    I Dd=y*(get(rates[0].i)-get(rates[2].i))-I(".0045")*y*y*yd;
    if(!Dd.pos()||!U.pos()||!yd.pos())return false;
    // Graph slot 7 propagates q(t)/q_entry independently of slot 4.
    I X=y*y/2,G=1-X*X*(3*current->a+5*current->c*X);
    I scale=get(7);
    if(!G.neg()||!scale.pos())return false;
    I target=(0-9*s*s)/(G*scale);
    if(!target.inside(entryBand))return false;
    targets=hits?hull(targets,target):target;
    I K=y*yd*U;
    if(!U.inside(hull(I("7.45"),I("7.47")))||!K.inside(hull(I(".14"),I(".36"))))return false;
    times=hits?hull(times,U):U;
    kinetic=hits?hull(kinetic,K):K;
    hits++;
    return true;
}
I Dof(const V& x){return x[0]-x[2]-I(".0015")*x[1]*x[1]*x[1];}
int main(){
    graph.reserve(1000);
    I seed=I("1.7725099365127051e-6")+hull(-1,1)*I("3e-22");
    program(nullptr);
    V entry=bounce(seed);
    evolve(0,leftEdge,-1,entry);
    assert(Dof(entry).neg());
    for(auto m:{&cubic,&mixed}){
        current=m;program(m);
        V z=entry;
        z.push_back(entryBand);
        z.insert(z.end(),{0,0,1});
        hits=0;active=true;
        evolve(leftEdge,0,1,z);
        evolve(0,I(".003"),1,z);
        assert(Dof(z).pos()&&hits>0);
        cout<<(m==&mixed?" mixed":" cubic")<<" D-candidate tubes "<<hits<<" U ";times.show();
        cout<<" target entry q ";targets.show();cout<<" Xdot*U ";kinetic.show();cout<<endl;
    }
}
