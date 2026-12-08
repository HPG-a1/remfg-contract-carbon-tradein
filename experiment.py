"""Recreate all tables/figure data and independently check optima and IC/IR."""
from pathlib import Path
from itertools import product
import csv
from model import Params, replace, compare, solve, margins
OUT=Path(__file__).resolve().parent/'output'
OUT.mkdir(exist_ok=True)

def write(name,rows):
    rows=list(rows)
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

def summary(p, fixed=None, types=2):
    r=compare(p,fixed,types)
    record={k:r[k] for k in ('gain','loss','alloc','wedge')}
    for key in ('full','menu','pool'):
        a=r[key]
        record.update({key+'_'+k:a[k] for k in ('d','rebate','profit','erent','surplus')})
        for k in ('q','rent','transfer'):
            record[key+'_'+k+'H']=a[k][0];record[key+'_'+k+'L']=a[k][-1]
    if types==2:
        high=solve(p,'high_only',fixed)
        record.update(high_only_profit=high['profit'],single_profit=max(high['profit'],r['pool']['profit']),gain_single=r['menu']['profit']-max(high['profit'],r['pool']['profit']))
    return record

def benchmark():
    d2=[60000,20000,300,100000,30000,1000,60000,20000,300]
    high=[.6,.5,.3]*3; low=[.3,.25,.1]*3
    d1=[100000,30000,1000,60000,20000,300,60000,20000,300]
    result=[]
    for i,(v,h,l) in enumerate(zip(d2,high,low)):
        j=i%3
        p1,p2=[20000,10000,500][j],[15000,8000,300][j]
        c1,c2=[4000,1500,100][j],[3000,1200,70][j]
        r1,r2=[2000,800,30][j],[1000,500,20][j]
        eta,k=[2000,500,25][j],[2,1.8,1.5][j]
        denom=c2-c1+p1-p2
        lbH=(c2+r1+eta-p2)/denom
        lbL=((c2+r2+k*eta-p2)-.5*(c2+r1+eta-p2))/(.5*denom)
        upper=d1[i]/(d1[i]+v)
        qH,qL=v/(1-h),v/(1-l)
        reservation=[5e6,2e6,10000][j]
        wHF=r1+eta+reservation/qH
        wLF=r2+k*eta+reservation/qL
        wHS=wHF+qL*((r2+k*eta)-(r1+eta))/qH
        result.append(dict(case=i+1,d1=d1[i],d2=v,betaH=h,betaL=l,lowerH=lbH,
                           lowerL=lbL,upper=upper,in_domain=lbH<=h<=upper and lbL<=l<=upper,
                           qHF=qH,qHS=qH,qLF=qL,qLS=qL,wHF=wHF,wHS=wHS,wLF=wLF,wLS=wLF))
    return result

def ic_error(p,mode,a):
    n=1-p.overlap*a['d']
    costs=[p.high_cost,p.high_cost+p.gap]
    residual=0.
    for i,c in enumerate(costs):
        for q,t in zip(a['q'],a['transfer']):
            utility=t-(c+p.carbon*p.pickup)*q-(p.curvature*q*q/(2*n) if n else 0.)
            residual=max(residual,utility-a['rent'][i],-a['rent'][i])
    return residual

def validate():
    worst_grid=0.; worst_ic=0.; worst_nested=0.
    for t,gap,prior,g in product([50,100,150],[12,24,48,72],[.3,.5,.7],[0,.5,1]):
        p=Params(carbon=t,gap=gap,prior=prior,overlap=g)
        r=compare(p)
        worst_nested=max(worst_nested,-r['gain'])
        for mode in ('menu','pool','full'):
            a=r[mode]
            if mode!='full':worst_ic=max(worst_ic,ic_error(p,mode,a))
            grid=max(solve(p,mode,j/250)['profit'] for j in range(251))
            assert grid<=a['profit']+1e-7
            worst_grid=max(worst_grid,a['profit']-grid)
        assert abs(r['loss']-r['alloc']-r['menu']['erent'])<1e-8
    return dict(cases=108,max_grid_shortfall=worst_grid,max_IC_IR_violation=worst_ic,max_nesting_violation=worst_nested)

def main():
    write('benchmark',benchmark())
    write('ablation',(dict(price=t,trade=int(d is None),**summary(Params(carbon=t),d)) for t in [0,100] for d in [0,None]))
    write('price',(dict(price=t,**summary(Params(carbon=t))) for t in range(50,151)))
    write('rebate',(dict(gap=j,rebate=b,**summary(Params(gap=j),b/400)) for j in range(81) for b in (0,100,200)))
    write('overlap',(dict(price=t,overlap=g/40,**summary(Params(carbon=t,overlap=g/40))) for t in range(50,151,2) for g in range(41)))
    rows=[]
    for i,j in product(range(30,71,2),range(0,81,2)):
        low,high=[compare(Params(carbon=t,prior=i/100,gap=j)) for t in (50,150)]
        rows.append(dict(prior=i/100,gap=j,change=high['wedge']-low['wedge'],gain_change=high['gain']-low['gain']))
    write('slope',rows)
    write('robustness',(dict(price=t,prior=h,gap=j,saving=s,**summary(Params(carbon=t,prior=h,gap=j,saving=s))) for t,h,j,s in product([50,100,150],[.3,.5,.7],[12,24,48,72],[.4,.5,.6,.7])))
    write('continuous',(dict(types=n,**summary(Params(),types=n)) for n in [5,11,21,51,101,201]))
    write('validation',[validate()])
    p=Params()
    adaptive=sum(solve(replace(p,high_cost=c,gap=0),'full')['profit']*w for c,w in
                 [(p.high_cost,p.prior),(p.high_cost+p.gap,1-p.prior)])
    write('timing',[dict(common=solve(p,'full')['profit'],adaptive=adaptive)])
    # The specified benchmark cost lies between the two endpoint gains.
    a,b=50.,150.
    assert compare(Params(carbon=a))['gain']>1>compare(Params(carbon=b))['gain']
    for _ in range(50):
        m=(a+b)/2
        if compare(Params(carbon=m))['gain']>1:a=m
        else:b=m
    write('threshold',[dict(menu_cost=1,price=(a+b)/2,**summary(Params(carbon=(a+b)/2)))])
if __name__=='__main__':main()

