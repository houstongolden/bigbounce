// Independent scalar TSC paint and sparse CIC density-product normalization.
#include <cmath>
#include <cstdint>
#include <unordered_map>
extern "C" void paint(int n, long rows, const double* xyz, const double* w, double shift, double* grid) {
    for (long i=0; i<rows; ++i) {
        int idx[3][3]; double t[3][3];
        for (int d=0; d<3; ++d) {
            double u=(xyz[3*i+d]+4500.)*n/9000.+shift;
            int j=std::floor(u+.5);
            double f=u-j;
            t[d][0]=.5*(.5-f)*(.5-f); t[d][1]=.75-f*f; t[d][2]=.5*(.5+f)*(.5+f);
            for(int o=0;o<3;++o) idx[d][o]=(j+o-1+n)%n;
        }
        for(int a=0;a<3;++a) for(int b=0;b<3;++b) for(int c=0;c<3;++c)
            grid[(idx[0][a]*n+idx[1][b])*n+idx[2][c]]+=w[i]*t[0][a]*t[1][b]*t[2][c];
    }
}
extern "C" double norm(int n,const double* origin,long nd,long nr,const double* d,const double* r,
                        const double* wd,const double* wr) {
    std::unordered_map<int64_t,double> cells;
    double product=0.;
    for(int field=0;field<2;++field) {
        const double *xyz=field?r:d, *w=field?wr:wd;
        for(long i=0;i<(field?nr:nd);++i) {
            int left[3]; double frac[3];
            for(int j=0;j<3;++j) {
                double u=(xyz[3*i+j]-origin[j])/10.;
                left[j]=std::floor(u); frac[j]=u-left[j];
            }
            for(int a=0;a<2;++a) for(int b=0;b<2;++b) for(int c=0;c<2;++c) {
                int64_t key=((int64_t(left[0]+a)*n+left[1]+b)*n+left[2]+c);
                double val=w[i]*(a?frac[0]:1-frac[0])*(b?frac[1]:1-frac[1])*(c?frac[2]:1-frac[2]);
                if (!field) cells[key]+=val;
                else { auto iter=cells.find(key); if(iter!=cells.end()) product+=val*iter->second; }
            }
        }
    }
    return product/1000.;
}
