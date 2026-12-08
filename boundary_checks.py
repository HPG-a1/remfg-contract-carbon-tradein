"""Check the fixed-rebate distortion criterion and two distinct zero-control benchmarks."""
from dataclasses import replace
from itertools import product
from math import isclose
from model import Params, solve, margins
from experiment import write


def fixed_rebate_regions():
    rows = []
    rebate = 150
    for j, gap in product(range(101), range(81)):
        p = Params(overlap=j/100, gap=gap)
        d = rebate/p.friction
        n = 1-p.overlap*d
        real = margins(p)[0]-p.high_cost-gap
        virtual = real-p.prior*gap/(1-p.prior)
        uf, us = (min(1, max(0, a/p.curvature)) for a in (real, virtual))
        qf = solve(p, 'full', fixed=d)['q'][1]
        qs = solve(p, 'menu', fixed=d)['q'][1]
        predicts = uf > us+1e-12 and n*us < p.cap-1e-12
        assert predicts == (qf > qs+1e-12)
        if qs < 1e-12 and qf > 1e-12:
            region = 'exit'
        elif predicts:
            region = 'distortion'
        elif n*us >= p.cap-1e-12:
            region = 'cap'
        else:
            region = 'equal_coverage'
        rows.append(dict(gamma=p.overlap,gap=gap,rebate=rebate,n=n,uF=uf,uS=us,qF=qf,qS=qs,region=region))
    write('distortion_regions',rows)


def zero_control_scan():
    rows = []
    for k, gap in product(range(80,241,2),range(81)):
        p = Params(overlap=0,carbon=0,curvature=k,gap=gap)
        f,s = (solve(p,mode,fixed=0) for mode in ('full','menu'))
        qf,qs = f['q'][1],s['q'][1]
        a = margins(p)[0]-p.high_cost-gap/(1-p.prior)
        cap = a >= k*p.cap-1e-12
        equal = isclose(qf,qs,abs_tol=1e-12)
        assert equal == (gap == 0 or cap or qf <= 1e-12)
        rows.append(dict(k=k,gap=gap,qF=qf,qS=qs,equal_quantity=int(equal),virtual_cap=int(cap)))
    write('zero_control_range',rows)


def source_domain_scan():
    # Family 1 of Table 5: vary the ratio of grade capacities and the high-type mix.
    # Quantities and unit prices from the low-grade-binding branch are checked only in its domain.
    rows = []
    dl, beta_l, c_h, c_l, outside = 60000, .30, 4000, 5000, 5e6
    for k, j in product(range(50,201,2), range(31,91)):
        ratio, h = k/100, j/100
        dh = dl*ratio
        cap_h = min(dh/h, dl/(1-h))
        cap_l = min(dh/beta_l, dl/(1-beta_l))
        qh_ref, ql_ref = dl/(1-h), dl/(1-beta_l)
        # Both lower bounds in source Proposition 3 are negative in this family.
        valid = h <= ratio/(1+ratio)+1e-12
        exceeds = max(0., h*qh_ref-dh)
        assert valid == (exceeds < 1e-7)
        row = dict(d1_over_d2=ratio,betaH=h,betaL=beta_l,in_domain=int(valid),
                   excess_high_grade=exceeds, max_abs_qty_error='', max_abs_price_error='')
        if valid:
            qerr,perr=0.,0.
            # H and L indices refer to collector efficiency, not product grade.
            for info in ('full','menu'):
                high_margin = h*16000+(1-h)*12000-c_h
                low_margin = beta_l*16000+(1-beta_l)*12000-c_l
                if info=='menu':
                    low_margin -= c_l-c_h
                    m=min(cap_h,cap_l)
                    corners=[(0.,0.),(cap_h,0.),(cap_h,m),(m,m)]
                else:
                    corners=list(product((0.,cap_h),(0.,cap_l)))
                qh,ql=max(corners,key=lambda q: high_margin*q[0]+low_margin*q[1])
                rent=(c_l-c_h)*ql if info=='menu' else 0.
                wh=(outside+c_h*qh+rent)/qh
                wl=(outside+c_l*ql)/ql
                wh_ref=c_h+outside/qh_ref+((c_l-c_h)*ql_ref/qh_ref if info=='menu' else 0.)
                qerr=max(qerr,abs(qh-qh_ref),abs(ql-ql_ref))
                perr=max(perr,abs(wh-wh_ref),abs(wl-(c_l+outside/ql_ref)))
            assert qerr < 1e-7 and perr < 1e-8
            row.update(max_abs_qty_error=qerr,max_abs_price_error=perr)
        rows.append(row)
    write('source_domain_range',rows)


def accounting_check():
    p = Params()
    full = solve(p, 'full')
    menu = solve(p, 'menu')
    at_menu_rebate = solve(p, 'full', fixed=menu['d'])
    loss = full['profit']-menu['profit']
    rebate_cost = full['surplus']-at_menu_rebate['surplus']
    order_cost = at_menu_rebate['surplus']-menu['surplus']
    assert isclose(loss, menu['erent']+rebate_cost+order_cost, abs_tol=1e-10)
    write('optimal_rebate_decomposition',[dict(loss=loss,rent=menu['erent'],
          rebate_cost=rebate_cost,order_cost=order_cost,dF=full['d'],dS=menu['d'])])



if __name__=='__main__':
    accounting_check()
    fixed_rebate_regions()
    zero_control_scan()
    source_domain_scan()
