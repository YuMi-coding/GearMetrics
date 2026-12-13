"""One feature at a time, refitting the full pipeline in every fold."""
from math import exp, log, sqrt
from statistics import mean
from gearmetrics.repository import read, save
from gearmetrics.analysis.depreciation import build, fit


def sample():
    catalog = {c['model']: c for c in read('cameras')}
    rows = []
    for r in build():
        if not r['included']:
            continue
        c = catalog[r['model']]
        successors = sum(x['family'] == c['family'] and
                         c['announced'] < x['announced'] <= r['base']
                         for x in catalog.values())
        rows.append(dict(model=r['model'], years=r['months']/12,
                         actual=100*r['real'], price=log(r['adjusted']/4000),
                         compact=int(c['family'] in ('a7c','a7cr')),
                         full_stack=int(c['stacking']=='full'),
                         dual=int(c['dual_slot']), ibis=int(c['ibis']),
                         mp_double=log(float(c['mp'])/24, 2),
                         high_mp=int(float(c['mp'])>=40),
                         successors=successors, replaced=int(successors>0)))
    return rows


def baseline(train, test):
    curve = lambda t,k: exp(-k*t)
    k = fit([dict(months=r['years']*12,real=r['actual']/100) for r in train], curve)
    return 100*curve(test['years'],k)


def predict(train, test, feature, control):
    # Regress age-model errors on an intercept and up to two covariates.
    # Within each training fold, partial out price from response and feature.
    curve = lambda t,k: exp(-k*t)
    k = fit([dict(months=r['years']*12,real=r['actual']/100) for r in train], curve)
    def age(r):
        return 100*curve(r['years'],k)
    pbar = mean(r['price'] for r in train)
    p = [r['price']-pbar for r in train]

    def partial(values):
        avg = mean(values)
        slope = sum(a*b for a,b in zip(p,values))/sum(a*a for a in p) if control else 0
        return [v-avg-slope*a for v,a in zip(values,p)], avg+slope*(test['price']-pbar)

    errors, adj = partial([r['actual']-age(r) for r in train])
    if not feature:
        return age(test)+adj, 0
    x, offset = partial([r[feature] for r in train])
    ss = sum(a*a for a in x)
    if ss < 1e-10:
        raise ValueError('No within-fold variation: '+feature)
    beta = sum(a*b for a,b in zip(x,errors))/ss
    return age(test)+adj+beta*(test[feature]-offset), beta


def run():
    rows = sample()
    folds = [(rows[:i]+rows[i+1:],r) for i,r in enumerate(rows)]
    for train,r in folds:
        r['age_loo'] = baseline(train,r)
        r['gap_pp'] = r['actual']-r['age_loo']
    save('residuals',sorted(rows,key=lambda r:-r['gap_pp']))
    scores = []
    detail = []
    for control in [False, True]:
        for name in ['', 'mp_double','high_mp','compact','full_stack','dual',
                     'ibis','successors','replaced']:
            preds = [predict(train,r,name,control) for train,r in folds]
            errors = [r['actual']-v for r,(v,b) in zip(rows,preds)]
            mae = mean(map(abs,errors))
            if not name:
                reference = mae
            beta = predict(rows,rows[0],name,control)[1]
            slopes = [b for v,b in preds]
            scores.append(dict(price_control=int(control),feature=name or 'reference',
                               n=len(rows),beta_pp=beta,loo_beta_min=min(slopes),
                               loo_beta_max=max(slopes),mae_pp=mae,
                               improvement_pp=reference-mae,
                               rmse_pp=sqrt(mean(e*e for e in errors))))
            for r,(v,b) in zip(rows,preds):
                detail.append(dict(model=r['model'],price_control=int(control),
                                   feature=name or 'reference',prediction_pct=v,
                                   actual_pct=r['actual'],train_beta=b))
    save('features',scores)
    save('predictions',detail)
