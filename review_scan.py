"""Reviewer experiments. Requires numpy. All monetary outputs are CNY per market."""
from pathlib import Path
from dataclasses import replace
from itertools import product
import csv
import numpy as np
from model import Params, solve, margins
from experiment import write, benchmark

def optimized(prices, overlaps, costs, weights, fixed=None):
    """Vectorize independent markets; final axis indexes virtual-cost types."""
    price,gamma=np.broadcast_arrays(np.asarray(prices,float),np.asarray(overlaps,float))
    net=226+.032*price[...,None]-np.asarray(costs)
    direct=331.4+.0432*price
    def evaluate(d):
        n=(1-gamma*d)[...,None]
        u=np.clip(net/160,0,1)
        q=np.minimum(.6,n*u)
        x=np.minimum(u,.6/np.maximum(n,1e-15))
        value=net*q-80*q*x
        shadow=np.where((net>=160)&(n<=.6),net-80,80*x*x)
        slope=direct-800*d-gamma*np.sum(weights*shadow,axis=-1)
        profit=(direct-400*d)*d+np.sum(weights*value,axis=-1)
        return slope,profit,q
    if fixed is None:
        lo=np.zeros_like(price);hi=np.ones_like(price)
        for _ in range(46):
            d=(lo+hi)/2
            increasing=evaluate(d)[0]>0
            lo=np.where(increasing,d,lo);hi=np.where(increasing,hi,d)
        d=(lo+hi)/2
    else: d=np.broadcast_to(np.asarray(fixed),price.shape)
    _,profit,q=evaluate(d)
    return profit,d,q

def binary(t,g,gap,prior,fixed=None):
    f=optimized(t,g,[80,80+gap],[prior,1-prior],fixed)
    s=optimized(t,g,[80,80+gap/(1-prior)],[prior,1-prior],fixed)
    p=optimized(t,g,[80+gap],[1.],fixed)
    x=optimized(t,g,[80],[prior],fixed)
    return f,s,p,x

def roots(grid,values,fn,level):
    """Isolated grid zeros and sign changes; flat equality is reported separately."""
    ans=[]
    for j in range(len(grid)-1):
        if abs(values[j]-level)<1e-9 and (j==0 or abs(values[j-1]-level)>1e-9):
            ans.append(float(grid[j]))
        if (values[j]-level)*(values[j+1]-level)<0 and min(abs(values[j]-level),abs(values[j+1]-level))>1e-9:
            lo,hi=float(grid[j]),float(grid[j+1])
            sign=values[j]>level
            for _ in range(34):
                trial=(lo+hi)/2
                if (fn(trial)>level)==sign:lo=trial
                else:hi=trial
            ans.append((lo+hi)/2)
    if abs(values[-1]-level)<1e-9 and abs(values[-2]-level)>1e-9:ans.append(float(grid[-1]))
    return ans

def phase():
    t,g=np.meshgrid(np.arange(151),np.arange(101)/100,indexing="ij")
    out=[]; switches=[];rent_rows=[]
    for gap,prior in [(24,.5),(33,.7),(72,.7)]:
        f,s,p,x=binary(t,g,gap,prior)
        critical=s[0]-np.maximum(p[0],x[0])
        assert np.min(critical)>-1e-9
        reg=np.where(s[0]-1>np.maximum(p[0],x[0])+1e-9,'S',np.where(p[0]>=x[0],'P','X'))
        for a,b in np.ndindex(t.shape):
            out.append(dict(tau=int(t[a,b]),gamma=g[a,b],gap=gap,prior=prior,K=1,
                            optimal=reg[a,b],Kstar=max(0.,critical[a,b]),JS=s[0][a,b],JP=p[0][a,b],JX=x[0][a,b],
                            qL=s[2][a,b,1],rent=prior*gap*s[2][a,b,1]))
        for b in range(101):
            r=reg[:,b];switches.append(dict(gap=gap,prior=prior,gamma=b/100,regimes='>'.join([r[0]]+[r[j] for j in range(1,151) if r[j]!=r[j-1]]),switch_intervals='|'.join(f'{j-1}-{j}' for j in range(1,151) if r[j]!=r[j-1])))
    # Check monotonicity of rent along overlap, with the rebate reoptimized.
    for gap,prior in product([12,24,48,72],[.3,.5,.7]):
        t2,g2=np.meshgrid([0,50,100,150],np.arange(101)/100,indexing='ij')
        s=optimized(t2,g2,[80,80+gap/(1-prior)],[prior,1-prior])
        for i,tau in enumerate([0,50,100,150]):
            delta=np.diff(prior*gap*s[2][i,:,1])
            rent_rows.append(dict(gap=gap,prior=prior,tau=tau,up=int(sum(delta>1e-8)),flat=int(sum(abs(delta)<=1e-8)),down=int(sum(delta< -1e-8)),max_increase=max(0.,max(delta))))
    write('phase',out);write('phase_switches',switches);write('rent_overlap',rent_rows)

def rebate_scan():
    b=np.arange(401)
    out=[]
    for gap in range(81):
        f,s,_,_=binary(np.full(401,100),np.full(401,.75),gap,.5,b/400)
        loss=f[0]-s[0];rent=.5*gap*s[2][:,1];alloc=loss-rent
        for j in range(401):
            out.append(dict(gap=gap,rebate=j,loss=loss[j],rent=rent[j],alloc=alloc[j]))
    write('rebate_surface',out)

def multi(t,number):
    """Best single contract may accept any prefix of the cost distribution."""
    t=np.atleast_1d(t)
    costs=np.linspace(80,104,number)
    probs=np.ones(number)/number
    menu=optimized(t,.75,2*costs-80,probs)
    full=optimized(t,.75,costs,probs)
    single=optimized(t[:,None],np.full((len(t),number),.75),costs[:,None],
                     (np.arange(1,number+1)/number)[:,None])[0]
    best=np.argmax(single,axis=-1)
    gain=np.maximum(0,menu[0]-np.max(single,axis=-1))
    return gain,menu[2][:,-1],full[2][:,-1],best+1,menu[0]
def type_scan():
    t=np.arange(151);rows=[];trans=[]
    for n in [2,3,5,11,51,201]:
        gains,q,qf,admitted,profits=multi(t,n)
        for j in t:
            rows.append(dict(types=n,tau=j,Kstar=gains[j],qL=q[j],qLF=qf[j],admitted=admitted[j],Jmenu=profits[j]))
        for k in [.35,.38,.4,.5,.55,.7,1.]:
            r=roots(t,gains,lambda price:multi(price,n)[0][0],k)
            trans.append(dict(types=n,K=k,roots='|'.join(f'{v:.8f}' for v in r),min_Kstar=min(gains),max_Kstar=max(gains),at0=gains[0],at150=gains[-1]))
    write('types_price',rows);write('types_roots',trans)

def timing():
    t=np.arange(151);d=(331.4+.0432*t)/800
    assert np.all(1-.75*d>.6)
    out=[]
    for name,fix in [('commitment',None),('after_choice',d)]:
        f,s,p,x=binary(t,.75,24,.5,fix)
        gain=s[0]-np.maximum(p[0],x[0])
        for j in t:out.append(dict(timing=name,tau=j,rebate=400*s[1][j],qL=s[2][j,1],JS=s[0][j],JP=p[0][j],JX=x[0][j],Kstar=gain[j],optimal='S' if gain[j]>1 else ('P' if p[0][j]>=x[0][j] else 'X')))
    write('timing_private',out)
def benchmark_match():
    published={
      'qHF':'150000 40000 428.571 250000 60000 1428.57 150000 40000 428.571',
      'qHS':'150000 40000 428.6 250000 60000 1428.6 150000 40000 428.6',
      'qLF':'85714.3 26666.7 333.3 142857 40000 1111.1 85714.3 26666.7 333.3',
      'wHF':'4033.3 1350 78.3 4020 1333.3 62 4033.3 1350 78.3',
      'wLF':'5058.3 1475 87.5 5035 1450 66.5 5058.3 1475 87.5',
      'wHS':'4604.8 1416.7 80.3 4591.4 1400 63.9 4604.8 1416.7 80.3'}
    published['qLS']=published['qLF'];published['wLS']=published['wLF']
    rows=[]
    for j,ref in enumerate(benchmark()):
        for field,values in published.items():
            printed=values.split()[j];dec=len(printed.split('.')[1]) if '.' in printed else 0
            error=abs(ref[field]-float(printed))
            rows.append(dict(case=j+1,valid=ref['in_domain'],field=field,reported=printed,recalculated=ref[field],error=error,within_rounding=error<=.5*10**(-dec)+1e-9))
    write('benchmark_reported',rows)
    assert all(r['within_rounding'] for r in rows if r['valid'])
def check():
    errors=[]
    for t,g,gap,pa in product([0,75,150],[0,.38,.75,1],[12,24,72],[.3,.5,.7]):
        p=Params(carbon=t,overlap=g,gap=gap,prior=pa)
        for val,mode in zip(binary(t,g,gap,pa),['full','menu','pool','high_only']):
            a=solve(p,mode);errors.append(abs(a['profit']-val[0]))
    assert max(errors)<1e-8
    write('solver_check',[dict(comparisons=len(errors),max_profit_error=max(errors))])
if __name__=='__main__':
    phase();rebate_scan();type_scan();timing();benchmark_match();check()

