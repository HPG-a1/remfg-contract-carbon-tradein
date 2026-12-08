"""Uniform cost on [80,104]. Segment-wise exact integration and rebate bisection."""
import math
from model import Params,conditional,margins,solve
from experiment import write

def uniform(price,private):
    p=Params(carbon=price)
    A,D=margins(p)
    slope=48. if private else 24.
    def integrated(d):
        n=1-.75*d
        cut=lambda z:max(0.,min(1.,z))
        edges=sorted({0.,1.,cut((A-80)/slope),cut((A-80-160*min(1.,.6/n))/slope)})
        value=shadow=0.
        for l,h in zip(edges,edges[1:]):
            mid=(l+h)/2;half=(h-l)/2
            for z in [mid-half/math.sqrt(3),mid+half/math.sqrt(3)]:
                _,v,dv=conditional(A-80-slope*z,n,p)
                value+=half*v;shadow+=half*dv
        return (D-400*d)*d+value,D-800*d-.75*shadow
    lo,hi=0.,1.
    for _ in range(48):
        d=(lo+hi)/2
        if integrated(d)[1]>0:lo=d
        else:hi=d
    d=(lo+hi)/2
    return integrated(d)[0],conditional(A-80-slope,1-.75*d,p)[0],400*d

def values(t):
    m,q,b=uniform(t,True);f,qf,_=uniform(t,False)
    # V-a cutoff derivative is positive for every admitted fraction on this price interval.
    one=solve(Params(carbon=t),'pool')['profit']
    return dict(tau=t,Kstar=m-one,qL=q,qLF=qf,rebate=b,Jmenu=m)
if __name__=='__main__':
    rows=[values(t) for t in range(151)]
    write('uniform_limit',rows)
    result=[]
    for cost in [.35,.38,.4,1.]:
        root=''
        if rows[-1]['Kstar']<=cost<=rows[0]['Kstar']:
            lo,hi=0.,150.
            for _ in range(39):
                mid=(lo+hi)/2
                if values(mid)['Kstar']>cost:lo=mid
                else:hi=mid
            root=(lo+hi)/2
        result.append(dict(K=cost,root=root))
    write('uniform_roots',result)
    print(rows[0],rows[100],rows[-1],result)

