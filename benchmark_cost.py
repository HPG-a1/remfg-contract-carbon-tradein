from pathlib import Path
import csv
import numpy as np
from experiment import write,benchmark
from model import Params, solve
from review_scan import binary

def source_branch():
    """Optimize the source-technology branch by vertex enumeration, independent of the published solution."""
    records=[]
    for row in benchmark():
        case=row['case'];j=(case-1)%3
        if not row['in_domain']:continue
        h,l=row['betaH'],row['betaL']
        A=np.array([20000,10000,500])[j]-[4000,1500,100][j]
        B=[15000,8000,300][j]-[3000,1200,70][j]
        cH=[2000,800,30][j]+[2000,500,25][j]
        cL=[1000,500,20][j]+[2,1.8,1.5][j]*[2000,500,25][j]
        outside=[5e6,2e6,10000][j]
        caps=[min(row['d1']/v,row['d2']/(1-v)) for v in [h,l]]
        small=min(caps)
        vertices=[(0,0),(caps[0],0),(caps[0],small),(small,small)]
        for info in ['F','S']:
            coefficients=(h*A+(1-h)*B-cH,l*A+(1-l)*B-cL-(cL-cH if info=='S' else 0))
            qH,qL=max(vertices,key=lambda q:np.dot(q,coefficients))
            wH=(outside+cH*qH+((cL-cH)*qL if info=='S' else 0))/qH
            wL=(outside+cL*qL)/qL
            calc={'qH':qH,'qL':qL,'wH':wH,'wL':wL}
            for k,v in calc.items():
                assert abs(v-row[k+info])<1e-7
            records.append(dict(case=case,information=info,**calc))
    write('source_technology',records)
    p=Params(carbon=0,overlap=0)
    rows=[]
    for mode in ['full','menu']:
        a=solve(p,mode)
        rows.append(dict(mode=mode,d=a['d'],qH=a['q'][0],qL=a['q'][1],wH=a['transfer'][0]/a['q'][0],wL=a['transfer'][1]/a['q'][1]))
    write('zero_controls',rows)

def cost_inverse():
    prices=np.arange(151)
    def gain(t):
        _,s,p,x=binary(t,.75,24,.5)
        return s[0]-np.maximum(p[0],x[0])
    g=gain(prices);assert np.all(np.diff(g)<0)
    costs=np.unique(np.r_[np.linspace(0,g[0],101),.9,g[-1],1,1.05,1.1])
    lo=np.zeros_like(costs);hi=np.full_like(costs,150)
    for _ in range(42):
        mid=(lo+hi)/2;above=gain(mid)>costs
        lo=np.where(above,mid,lo);hi=np.where(above,hi,mid)
    write('inverse_cost',(dict(K=k,root=(lo[j]+hi[j])/2 if k>=g[-1]-1e-10 else '',
            status=('always_S' if k<g[-1]-1e-10 else 'boundary' if min(abs(k-g[0]),abs(k-g[-1]))<1e-9 else 'S_to_P')) for j,k in enumerate(costs)))
if __name__=='__main__':
    source_branch();cost_inverse()

