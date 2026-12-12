// Integrate Taylor polynomials exactly when their ordering is fixed.
// Use the pointwise hull on any unresolved crossover cell.
I total,partial,duration;
array<I,3> area;
I logInterval(I a){
    assert(a.pos());
    I r;mpfr_log(r.l.v,a.l.v,down);mpfr_log(r.h.v,a.h.v,up);return r;
}
I tensorF(I y){I X=y*y/2;return 1+2000000*X*X*X;}
void checkIntegral(const V &initial,const V &end){
    I shear=area[1]-logInterval(end[2]/initial[2]);
    I tensor=3*area[0]-3*area[1]+2*area[2]-3*logInterval(tensorF(end[1])/tensorF(initial[1]))/2;
    for(I residual:{shear,tensor}){
        residual.show();cout<<endl;
        assert(I(0).inside(residual)&&residual.size()<1e-9);
    }
    // Omitting the shear correction must fail the tensor identity.
    assert(!(I(0).inside(tensor+2*(area[1]-area[2]))));
    area={};
}
int exactCells=0,mixedCells=0;
void accumulate_rates(I h,array<I,3> tail,const V& box){
    I width=h.pos()?h:0-h;
    assert(width.pos());
    assert(box[1].pos()&&box[2].inside(hull(0,I(".000002"))));
    duration=duration+width/box[1];
    I dt=hull(0,h);
    array<I,3> range,mean;
    for(int i=0;i<3;i++){
        I r=tail[i],a=tail[i]/N;
        for(int j=N-2;j>=0;j--){
            I c=graph[slopes[i]].v[j];
            r=c+dt*r;
            a=c/(j+1)+h*a;
        }
        range[i]=r;mean[i]=a;area[i]=area[i]+h*a;
    }
    bool ordered=true;
    for(int i=0;i<3;i++)for(int j=0;j<i;j++){
        I gap=range[i]-range[j];
        if(!gap.pos()&&!gap.neg())ordered=false;
    }
    auto &v=ordered?mean:range;
    total=total+width*hull(v[0],hull(v[1],v[2]));
    bool signedOrder=ordered;
    for(auto &r:range)if(!r.neg()&&!r.pos())signedOrder=false;
    auto &u=signedOrder?mean:range;
    partial=partial+width*hull(0,hull(u[0],hull(u[1],u[2])));
    if(ordered)exactCells++;else mixedCells++;
}
int main(){
    graph.reserve(1000);
    program(nullptr);
    // No state variables added. These nodes follow the background graph.
    J H(0),y(0),s(0);
    H.i=1;y.i=2;s.i=3;
    J X=y*y/2,f=2000000*X*X*X;
    slopes={((3*f*rates[1]/(1+f)-H-2*s)/y).i,((0-3*H)/y).i,((3*s-3*H)/y).i};
    I seed=I("1.7725099365127051e-6")+hull(-1,1)*I("3e-22");
    V x=bounce(seed);
    evolve(0,leftEdge,-1,x);
    assert(x[0].neg());checkIntegral(bounce(seed),x);
    cout<<" incoming"<<endl;
    x=bounce(seed);
    evolve(0,rightEdge,1,x);
    assert(x[0].pos());checkIntegral(bounce(seed),x);
    cout<<" outgoing"<<endl;
    cout<<"ordered "<<exactCells<<" unresolved "<<mixedCells<<endl;
    I amp=ex(total);
    cout<<"amplitude ";amp.show();cout<<endl;
    assert(amp.inside(hull(I(".5238"),I("1.9082"))));
    assert(amp.inside(hull(I(".525607"),I("1.901466"))));
    I any=ex(partial);
    cout<<"subinterval ";any.show();cout<<endl;
    assert(any.inside(hull(I(".5"),I("2"))));
    cout<<"duration ";duration.show();cout<<endl;
    assert(duration.inside(hull(0,I("1.3"))));
    I smax(".000002"), muMin(".000001"), muMax(".01");
    I penalty=3*smax+(muMax+9*smax*smax/muMin)/2;
    I regular=ex(partial+hull(-1,1)*duration*penalty);
    cout<<"regular amplitude ";regular.show();cout<<endl;
    assert(regular.inside(hull(I(".52"),I("1.92"))));
    cout<<"PASS"<<endl;
}
