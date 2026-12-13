"""Targeted D-optimal augmentation for two storage and video coefficients."""
from itertools import combinations
from math import log,sqrt,exp
from statistics import mean
from gearmetrics.analysis.crossbrand import data, report
from gearmetrics.analysis.video import age_errors, correction
from gearmetrics.analysis.depreciation import index
from gearmetrics.repository import read, save


def inputs():
    base = [dict(r,panasonic=0,dslr=0) for r in data()]
    cpi = {r['month']:float(r['cpi']) for r in read('cpi')}
    extra = []
    for x in read('candidates'):
        brand = x['model'].split()[0]
        price = float(x['msrp'])*cpi['2026-11']/cpi[x['announced']]
        extra.append(dict(model=x['model'],line=x['line'],brand=brand,method=x['method'],
            years=(index('2026-11')-index(x['announced']))/12,price=log(price/4000),
            replaced=int(x['replaced']),dual_cf=int(x['slots']=='B+B'),wide=int(x['wide']),
            actual=100*float(x['ask'])/price if x['ask'] else None,
            canon=int(brand=='Canon'),nikon=int(brand=='Nikon'),
            panasonic=int(brand=='Panasonic'),dslr=int(x['dslr'])))
    return base,extra


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def information(rows):
    # Project off the span of nuisance variables. New levels may be absent.
    basis = []
    def residual(x):
        for b in basis:
            v = dot(x,b)
            x = [a-v*c for a,c in zip(x,b)]
        return x
    for col in ('intercept','years','price','replaced','canon','nikon','panasonic','dslr'):
        x = residual([1 if col=='intercept' else r[col] for r in rows])
        n = sqrt(dot(x,x))
        if n>1e-9:
            basis.append([a/n for a in x])
    a,b = [residual([r[k] for r in rows]) for k in ('dual_cf','wide')]
    return dot(a,a)*dot(b,b)-dot(a,b)**2


def rank(rows,options,size):
    start = information(rows)
    batches = []
    for batch in combinations(options,size):
        gain = information(rows+list(batch))/start
        batches.append(dict(batch=' | '.join(r['model'] for r in batch),
                            all_grade_picks=int(all(r['method']=='grade_pick' for r in batch)),
                            det_ratio=gain,ellipse_reduction_pct=100*(1-1/sqrt(gain))))
    return sorted(batches,key=lambda x:-round(x['det_ratio'],10))


def coverage(rows,name):
    a,b,c,d = [sum((r['dual_cf'],r['wide'])==p for r in rows)
               for p in [(0,0),(0,1),(1,0),(1,1)]]
    phi=(a*d-b*c)/sqrt((a+b)*(c+d)*(a+c)*(b+d))
    return dict(sample=name,n=len(rows),neither=a,wide_only=b,dual_only=c,both=d,
                phi=phi,pair_vif=1/(1-phi**2),det=information(rows))


def validate(rows,name):
    out=[]
    controls = ('price','replaced','canon','nikon')+tuple(
        k for k in ('panasonic','dslr') if any(r[k] for r in rows))
    for t in rows:
        train=[r for r in rows if r['line']!=t['line']]
        errors,age=age_errors(train,t)
        for spec in [(),('dual_cf',),('wide',),('dual_cf','wide')]:
            pred=age+correction(train,t,errors,controls+spec)
            out.append(dict(sample=name,level='line',terms='+'.join(spec) or 'base',
                            model=t['model'],actual_pct=t['actual'],pred_pct=pred,
                            gap_pp=t['actual']-pred))
    return out


def cohorts(base,extra):
    picks=[r for r in base+extra if r['method']=='grade_pick']
    return {'v06':[r for r in base if r['method']=='grade_pick'],
            'mirrorless':[r for r in picks if not r['dslr']],
            'with_dslr':picks,
            'extended':[r for r in base+extra if r['actual'] is not None]}


def run():
    base,extra=inputs()
    sets=cohorts(base,extra)
    save('design_single',rank(sets['v06'],extra,1))
    save('design_pairs',rank(sets['v06'],extra,2))
    save('design_coverage',[coverage(rs,k) for k,rs in sets.items()])
    save('design_next',rank(sets['with_dslr'],[r for r in extra if r['method']!='grade_pick'],1))
    results=[r for k,rs in sets.items() for r in validate(rs,k)]
    save('design_predictions',results)
    save('design_scores',list(report(results)))
    alt = [dict(r,replaced=1) if r['model'] in ('Canon EOS R','Canon EOS RP')
           else r for r in sets['mirrorless']]
    sensitivity = validate(alt,'functional_successors')
    save('design_alternative',list(report(sensitivity)))
    case = [r for r in results+sensitivity if r['model']=='Canon EOS R6 Mark II']
    adj = 4000*exp(next(r['price'] for r in base if r['model']=='Canon EOS R6 Mark II'))
    save('r6ii_check',[dict(r,estimate_usd=r['pred_pct']*adj/100) for r in case])
