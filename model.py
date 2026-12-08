"""Menu contracts with two recovery channels. Money in CNY, carbon in tCO2e.

Scalar solver for the four procurement regimes compared in the paper:

    full        complete information (first best; both types served at true cost)
    separating  separating menu of two contracts (mode "menu" in the code)
    pooling     one contract accepted by both types (mode "pool")
    high_only   one contract served only to the high-efficiency type

`solve(Params(), regime)` returns one regime; `compare(Params())` returns all
three of full/separating/pooling plus the profit and order wedges. `python
model.py` prints the four-regime comparison reported in Table 4.
"""
from dataclasses import dataclass, replace
from math import isclose

#: Canonical regime names used in the manuscript -> internal solver modes.
REGIMES = {
    'full': 'full',
    'separating': 'menu',
    'pooling': 'pool',
    'high_only': 'high_only',
}
#: Internal modes accepted for backward compatibility with the R/CSV pipeline.
ALIASES = {'menu': 'separating', 'pool': 'pooling'}


def regime_name(name):
    """Normalise a user-supplied regime label to its canonical name."""
    key = str(name).strip().lower().replace('-', '_').replace(' ', '_')
    key = ALIASES.get(key, key)
    if key not in REGIMES:
        raise ValueError(f'Unknown regime {name!r}; use one of {sorted(REGIMES)}.')
    return key

@dataclass(frozen=True)
class Params:
    carbon: float = 100.0
    high_cost: float = 80.0  # cost of the high-efficiency collector
    gap: float = 24.0
    prior: float = 0.5
    overlap: float = 0.75
    cap: float = 0.60
    curvature: float = 160.0
    friction: float = 400.0
    saving: float = 0.6  # high-grade savings share of 0.08 t
    pickup: float = 0.004

def margins(p):
    high_saving = .08*p.saving
    low_saving = .5*high_saving
    external = .5*260 + .5*192 + p.carbon*((high_saving+low_saving)/2-p.pickup)
    direct = .8*260 + .2*192 + 85 + p.carbon*(.8*high_saving+.2*low_saving)
    return external, direct

def conditional(a, n, p):
    intensity = max(0.,min(1.,a/p.curvature))
    q = min(p.cap, n*intensity)
    if n == 0:
        return 0.,0.,a*intensity-p.curvature*intensity**2/2
    x = q/n
    value = a*q-p.curvature*q*x/2
    shadow = a-p.curvature/2 if x==1 and a>=p.curvature else p.curvature*x*x/2
    return q,value,shadow

def solve(p, mode='menu', fixed=None, types=2):
    mode=REGIMES[regime_name(mode)]
    external,direct=margins(p)
    if types==2:
        costs=[p.high_cost,p.high_cost+p.gap]
        probs=[p.prior,1-p.prior]
    else:
        costs=[p.high_cost+p.gap*j/(types-1) for j in range(types)]
        probs=[1/types]*types
    virtual=[]
    cumulative=0.
    for j,(c,prob) in enumerate(zip(costs,probs)):
        extra=cumulative*(c-costs[j-1])/prob if j and mode=='menu' else 0.
        virtual.append(float('inf') if mode=='high_only' and j>0 else (costs[-1] if mode=='pool' else c+extra))
        cumulative+=prob
    def response(d):
        n=1-p.overlap*d
        block=[(0.,0.,0.) if c==float('inf') else conditional(external-c,n,p) for c in virtual]
        return direct-2*p.friction*d-p.overlap*sum(w*t[2] for w,t in zip(probs,block)),block
    if fixed is None:
        lo,hi=0.,1.
        for _ in range(48):
            mid=(lo+hi)/2
            if response(mid)[0]>0: lo=mid
            else: hi=mid
        d=(lo+hi)/2
        if d<1e-12: d=0.
        if d>1-1e-12: d=1.
    else: d=fixed
    n=1-p.overlap*d
    values=response(d)[1]
    q=[t[0] for t in values]
    rent=[0.]*types
    if mode not in ('full','high_only'):
        for j in range(types-2,-1,-1):
            rent[j]=rent[j+1]+(costs[j+1]-costs[j])*q[j+1]
    transfers=[(c+p.carbon*p.pickup)*x+(p.curvature*x*x/(2*n) if n else 0.)+r for c,x,r in zip(costs,q,rent)]
    profit=(direct-p.friction*d)*d+sum(w*t[1] for w,t in zip(probs,values))
    rental=sum(w*r for w,r in zip(probs,rent))
    check=(direct-p.friction*d)*d+sum(w*((external+p.carbon*p.pickup)*x-t) for w,x,t in zip(probs,q,transfers))
    assert isclose(profit,check,abs_tol=2e-8)
    assert all(x>=y-1e-12 for x,y in zip(q,q[1:]))
    return dict(d=d,rebate=p.friction*d,q=q,rent=rent,transfer=transfers,profit=profit,erent=rental,surplus=profit+rental)

def compare(p, fixed=None,types=2):
    f,s,u=[solve(p,mode,fixed,types) for mode in ('full','menu','pool')]
    return dict(full=f,menu=s,pool=u,gain=s['profit']-u['profit'],loss=f['profit']-s['profit'],alloc=f['surplus']-s['surplus'],wedge=f['q'][-1]-s['q'][-1])

def four_regimes(p=Params()):
    """Table 4: the four procurement arrangements at one price of carbon."""
    rows=[]
    for regime in ('full','separating','pooling','high_only'):
        v=solve(p,regime)
        rows.append(dict(regime=regime,rebate=v['rebate'],qH=v['q'][0],qL=v['q'][-1],
                         TH=v['transfer'][0],TL=v['transfer'][-1],rentH=v['rent'][0],
                         profit=v['profit'],surplus=v['surplus']))
    return rows

if __name__=='__main__':
    p=Params()
    print(f'Table 4: four procurement arrangements, carbon price {p.carbon:.0f} CNY/t')
    head=('regime','rebate','qH','qL','TH','TL','rentH','profit','surplus')
    print(f'{head[0]:<11}'+''.join(f'{h:>9}' for h in head[1:]))
    for r in four_regimes(p):
        print(f"{r['regime']:<11}"+''.join(f'{r[k]:>9.4f}' for k in head[1:]))
    print('\nWedge between regimes along the carbon price (CNY per standard market)')
    for t in (0,50,74.63,97.9,100,150):
        r=compare(Params(carbon=t))
        print(f'  t={t:<7} gain={r["gain"]:.6f} loss={r["loss"]:.6f} '
              f'alloc={r["alloc"]:.6f} wedge={r["wedge"]:.6f}')
    print('\nFixed-rebate loss by cost gap (rebate shares 0,.25,.5,.75 of friction)')
    for d in [0,.25,.5,.75]:
        print('  fixed',d,[(gap,round(compare(replace(p,gap=gap),d)['loss'],3))
                           for gap in (0,12,24,48,72)])
    print('\nContinuous cost distributions')
    for n in (5,11,21,51,101):
        r=compare(p,types=n)
        print(f'  types={n:<5} rebate={r["menu"]["d"]:.6f} rent={r["menu"]["erent"]:.6f} '
              f'gain={r["gain"]:.6f} loss={r["loss"]:.6f} wedge={r["wedge"]:.6f}')

