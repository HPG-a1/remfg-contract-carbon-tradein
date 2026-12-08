"""Reproduce any figure or table from the review package, or rebuild all results."""
import argparse,csv,os,shutil,subprocess,sys
from pathlib import Path
from model import Params, solve
from experiment import write
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'

def rows(name):
    with (OUT/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def calculate():
    for script in ('experiment.py','review_scan.py','benchmark_cost.py','uniform_limit.py','boundary_checks.py'):
        subprocess.run([sys.executable,str(ROOT/script)],cwd=ROOT,check=True)
def table(i):
    if i in (1,3):
        shutil.copyfile(ROOT/'inputs'/('table'+str(i)+'.csv'),OUT/('table'+str(i)+'.csv'))
        return
    if i==2:
        source={(r['case'],r['information']):r for r in rows('source_technology')}
        data=[dict(**r,vertex_solution=source[r['case'],r['field'][-1]][r['field'][:-1]])
              for r in rows('benchmark_reported') if r['valid']=='True']
    if i==4:
        data=[]
        for mode in ('full','menu','pool','high_only'):
            v=solve(Params(),mode)
            data.append(dict(mode=mode,rebate=v['rebate'],qH=v['q'][0],qL=v['q'][1],
                      TH=v['transfer'][0],TL=v['transfer'][1],UH=v['rent'][0],profit=v['profit'],surplus=v['surplus']))
    if i==5:
        rob=rows('robustness');cs=rows('continuous');t=rows('timing')[0]
        data=[]
        for k in ['alloc','wedge','loss']:
            vals=[float(r[k]) for r in rob]
            data.append(dict(test='144 scenarios',variable=k,first=min(vals),second=max(vals)))
        for k in ['menu_rebate','wedge']:
            a,b=[next(r for r in cs if r['types']==j) for j in ['51','201']]
            data.append(dict(test='51 vs 201 nodes',variable=k,first=a[k],second=b[k]))
        data.append(dict(test='full-information timing',variable='profit',first=t['common'],second=t['adaptive']))
    if i==6:
        types=rows('types_price');roots=rows('types_roots')
        data=[]
        alternative={2:1.05,3:.7,5:.55,51:.38,201:.38}
        for n,k in alternative.items():
            group=[r for r in types if r['types']==str(n)]
            candidates=[r for r in roots if r['types']==str(n)]
            alt=next(r['root'] for r in rows('inverse_cost') if r['K']=='1.05') if n==2 else next(r['roots'] for r in candidates if float(r['K'])==k)
            data.append(dict(types=n,Kstar0=group[0]['Kstar'],Kstar150=group[-1]['Kstar'],qL100=group[100]['qL'],
                      root_at_1=next(r['roots'] for r in candidates if float(r['K'])==1),other_K=k,other_root=alt))
        u=rows('uniform_limit')
        data.append(dict(types='uniform',Kstar0=u[0]['Kstar'],Kstar150=u[-1]['Kstar'],qL100=u[100]['qL'],
                  root_at_1='',other_K=.38,other_root=next(r['root'] for r in rows('uniform_roots') if r['K']=='0.38')))
    write('table'+str(i),data)
def graph(i):
    rscript=os.environ.get('RSCRIPT') or shutil.which('Rscript')
    if not rscript:raise SystemExit('Set RSCRIPT to the installed Rscript executable.')
    subprocess.run([rscript,'--vanilla','render.R',str(i)],cwd=ROOT,check=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['all','scan','table','fig'])
    parser.add_argument('number',type=int,nargs='?',choices=range(1,8))
    args=parser.parse_args()
    if args.action in ('table','fig') and args.number is None:parser.error('Specify a figure or table number.')
    if args.action == 'table' and args.number > 6:parser.error('Tables are numbered 1 through 6.')
    if args.action in ('all','scan'):calculate()
    if args.action=='all':
        for i in range(1,7):table(i)
        graph('all')
    if args.action=='table':table(args.number)
    if args.action=='fig':graph(args.number)

