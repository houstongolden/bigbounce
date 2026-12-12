// All increments are staged until the Taylor remainder test succeeds.
I pending[3], total[3], qbox[2];
bool seen=false, hit=false;
I qstep[2];
bool stage(I h){
    I H=get(1),y=get(2),s=get(3),C=get(guard),ell=H+2*s;
    if(!y.pos()||!C.pos()||!s.pos()||!ell.inside(hull(-1,1)*I(".001")))return false;
    I Hd=y*get(rates[0].i),yd=y*get(rates[1].i),X=y*y/2;
    I D=H-s-I(".0015")*y*y*y,Dd=Hd+3*H*s-I(".0045")*y*y*yd;
    hit=!D.pos()&&!D.neg();
    if(hit&&!Dd.pos())return false;
    pending[0]=(h.pos()?h:0-h)/y;
    for(int j:{0,1}){
        I a=j?300:0,b=j?600000:2000000;
        I F=1+X*X*(a+b*X),G=1-X*X*(3*a+5*b*X);
        I Gd=(0-X*(6*a+15*b*X))*y*yd;
        I cs2=(D*(Gd+ell*G-F*D)-G*Dd)/C;
        if(!cs2.pos())return false;
        pending[j+1]=root(cs2)*pending[0];
        if(hit){
            if(!G.neg())return false;
            qstep[j]=9*s*s/(0-G);
            I bracket=j?hull(I("1.7e-10"),I("1.8e-10")):hull(I("1e-11"),I("1.1e-11"));
            if(!qstep[j].inside(bracket))return false;
        }
    }
    return true;
}
void accept_phase(){
    for(int k=0;k<3;k++)total[k]=total[k]+pending[k];
    if(hit){
        for(int j:{0,1})qbox[j]=seen?hull(qbox[j],qstep[j]):qstep[j];
        seen=true;
    }
}
int main(){
    graph.reserve(1000);
    program(nullptr);
    I seed=I("1.7725099365127051e-6")+hull(-1,1)*I("3e-22");
    V z=bounce(seed);
    evolve(0,leftEdge,-1,z);
    assert((z[0]-z[2]-I(".0015")*z[1]*z[1]*z[1]).neg());
    I Hin=0-z[0];
    z=bounce(seed);
    evolve(0,rightEdge,1,z);
    assert((z[0]-z[2]-I(".0015")*z[1]*z[1]*z[1]).pos()&&seen);
    cout<<" proper duration ";total[0].show();cout<<endl;
    I red=ex(hull(-1,1)*I(".001")*total[0]);
    for(int j:{0,1}){
        I acoustic=total[j+1],K=root(qbox[j])*red,phase=K*acoustic;
        cout<<(j?"mixed":"cubic")<<" acoustic length ";acoustic.show();
        cout<<" crossing Q ";qbox[j].show();cout<<" entry ratio ";(K/Hin).show();
        cout<<" principal phase ";phase.show();cout<<endl;
        assert(Hin.pos()&&(1-K/Hin).pos()&&phase.pos()&&(I(".0001")-phase).pos());
    }
}
