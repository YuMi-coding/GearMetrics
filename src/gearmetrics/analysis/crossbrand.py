"""Cross-brand coverage diagnostics, conditional VIF and held-out tests."""
from math import sqrt, log
from statistics import mean
from gearmetrics.repository import read, save
from gearmetrics.analysis.depreciation import index
from gearmetrics.analysis.video import add_video, age_errors, correction
from gearmetrics.analysis.media import bodies
from gearmetrics.analysis.robustness import group


def data():
    cpi = {x['month']:float(x['cpi']) for x in read('cpi')}
    rows = []
    for x in add_video(bodies()):
        rows.append(dict(model=x['model'],line=group(x),brand='Sony',method='grade_pick',
                         years=x['years'],price=x['price'],replaced=x['replaced'],
                         dual_cf=x['two_cfa'],wide=x['wide'],actual=x['actual']))
    for x in read('expansion'):
        name = x['model']
        line = name.split(' Mark')[0]
        if name.startswith('Nikon'):
            line = ' '.join(name.split()[:2])
        month = x['announced']
        msrp = float(x['msrp'])*cpi['2026-11']/cpi[month]
        rows.append(dict(model=name,line=line,brand=name.split()[0],method=x['method'],
                         years=(index('2026-11')-index(month))/12,price=log(msrp/4000),
                         replaced=int(x['replaced']),dual_cf=int(x['slots']=='B+B'),
                         wide=int(x['wide']),actual=100*float(x['ask'])/msrp))
    for r in rows:
        r.update(canon=int(r['brand']=='Canon'),nikon=int(r['brand']=='Nikon'))
    return rows


def diagnostics(rows,label):
    a,b,c,d = [sum((r['dual_cf'],r['wide'])==pair for r in rows)
               for pair in [(0,0),(0,1),(1,0),(1,1)]]
    phi = (a*d-b*c)/sqrt((a+b)*(a+c)*(b+d)*(c+d))
    result = dict(sample=label,n=len(rows),neither=a,wide_only=b,dual_only=c,both=d,
                  phi=phi,pair_vif=1/(1-phi**2))
    for y,other in [('wide','dual_cf'),('dual_cf','wide')]:
        cols = ('years','price','replaced',other)
        if label!='sony':
            cols += ('canon','nikon')
        vals = [r[y] for r in rows]
        err = sum((r[y]-correction(rows,r,vals,cols))**2 for r in rows)
        result['aux_vif_'+y] = sum((v-mean(vals))**2 for v in vals)/err
    return result


def validate(rows,label):
    results = []
    for level in ('model','line'):
        for terms in [(),('dual_cf',),('wide',),('dual_cf','wide')]:
            for t in rows:
                train = [r for r in rows if r[level]!=t[level]]
                residuals,base = age_errors(train,t)
                cols = ('price','replaced','canon','nikon')+terms
                try:
                    prediction = base+correction(train,t,residuals,cols)
                except ValueError as e:
                    if 'Rank deficient' not in str(e):
                        raise
                    prediction = None
                results.append(dict(sample=label,level=level,terms='+'.join(terms) or 'base',
                                    model=t['model'],actual_pct=t['actual'],pred_pct=prediction,
                                    gap_pp=None if prediction is None else t['actual']-prediction))
    return results


def report(details):
    keys = sorted({(x['sample'],x['level'],x['terms']) for x in details})
    for s,l,t in keys:
        gaps = [x['gap_pp'] for x in details if (x['sample'],x['level'],x['terms'])==(s,l,t)]
        valid = None not in gaps
        yield dict(sample=s,level=l,terms=t,n=len(gaps),missing=gaps.count(None),
                   mae_pp=mean(map(abs,gaps)) if valid else None,
                   rmse_pp=sqrt(mean(x*x for x in gaps)) if valid else None)


def run():
    rows = data()
    cohorts = {'sony':[r for r in rows if r['brand']=='Sony'],'main':[r for r in rows if r['method']=='grade_pick'],
               'extended':rows}
    save('cross_sample',rows)
    save('coverage',[diagnostics(rs,k) for k,rs in cohorts.items()])
    details = validate(cohorts['main'],'main') + validate(rows,'extended')
    save('cross_predictions',details)
    save('cross_scores',list(report(details)))
    checks = []
    for drop in ['a7r-v','a7s-iii','Canon EOS R3','Canon EOS R5 Mark II','Canon EOS R6 Mark III']:
        reduced = [r for r in cohorts['main'] if r['model']!=drop]
        checks.extend(report(validate(reduced,'omit '+drop)))
    save('cross_sensitivity',checks)
