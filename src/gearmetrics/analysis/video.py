"""Two-stage age model and conditional tests of video capability."""
from math import exp, log
from statistics import mean
from gearmetrics.analysis.depreciation import fit, read, save, index
from gearmetrics.analysis.features import sample
from gearmetrics.analysis.robustness import group

SPECS = [('price',), ('price','fast'), ('price','wide'), ('price','replaced'),
         ('price','replaced','fast'), ('price','replaced','wide')]


def add_video(rows):
    crops = {r['model']:float(r['approx_crop']) for r in read('video120')}
    for r in rows:
        crop = crops.get(r['model'])
        r.update(fast=int(crop is not None), wide=int(crop is not None and crop<=1.1))
    return rows


def market():
    cpi = {r['month']:float(r['cpi']) for r in read('cpi')}
    base = '2026-11'
    out = []
    for p in read('market'):
        if p['grade'] != 'Excellent':
            continue
        used = float(p['used_low'])
        new = float(p['new_advertised'])
        adj = float(p['msrp'])*cpi[base]/cpi[p['announced']]
        out.append(dict(model=p['model'], years=(index(base)-index(p['announced']))/12,
                        price=log(adj/4000), replaced=0, adjusted=adj, used=used,
                        new=new, actual=100*used/adj, new_to_real_msrp=100*new/adj,
                        used_to_new=100*used/new))
    return add_video(out)


def age_errors(train, test):
    curve = lambda t,k: exp(-k*t)
    k = fit([dict(months=r['years']*12,real=r['actual']/100) for r in train],curve)
    return [r['actual']-100*curve(r['years'],k) for r in train],100*curve(test['years'],k)


def correction(train, test, errors, cols):
    # Orthogonalize training columns and apply identical transformations to test.
    basis = []
    for name in ('intercept',)+cols:
        x = [1. if name=='intercept' else r[name] for r in train+[test]]
        for b in basis:
            scale = sum(a*v for a,v in zip(x[:-1],b))
            x = [a-scale*v for a,v in zip(x,b)]
        norm = sum(a*a for a in x[:-1])**0.5
        if norm < 1e-9:
            raise ValueError('Rank deficient: '+name)
        basis.append([a/norm for a in x])
    return sum(b[-1]*sum(e*v for e,v in zip(errors,b)) for b in basis)


def evaluate(rows, mode, targets):
    out = []
    for test in targets:
        train = [r for r in rows if (group(r)!=group(test) if mode=='series'
                                     else r['model']!=test['model'])]
        errors, base = age_errors(train,test)
        for cols in SPECS:
            pred = base + correction(train,test,errors,cols)
            out.append(dict(holdout=mode,model=test['model'],spec='+'.join(cols),
                            actual_pct=test['actual'],prediction_pct=pred,
                            gap_pp=test['actual']-pred))
    return out


def run():
    data = sample()
    add_video(data)
    anchors = market()
    save('market_results',anchors)
    external = [r for r in anchors if r['model']=='zv-e1']
    details = evaluate(data,'external',external)
    scores = []
    for mode in ('body','series','omit_s3'):
        rows = [r for r in data if mode!='omit_s3' or r['model']!='a7s-iii']
        folds = evaluate(rows,mode,rows)
        details.extend(folds)
        for cols in SPECS:
            gaps = [r['gap_pp'] for r in folds if r['spec']=='+'.join(cols)]
            scores.append(dict(holdout=mode,spec='+'.join(cols),n=len(gaps),
                               mae_pp=mean(map(abs,gaps)),rmse_pp=mean(x*x for x in gaps)**.5))
    save('video_scores',scores)
    save('video_predictions',details)
