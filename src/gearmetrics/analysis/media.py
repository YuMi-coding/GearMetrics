"""Compare storage capabilities, never using bus ceilings as measured speeds."""
from statistics import mean
from gearmetrics.repository import read, save
from gearmetrics.analysis.video import age_errors, correction
from gearmetrics.analysis.features import sample
from gearmetrics.analysis.robustness import group

FEATURES = ['dual', 'any_ii', 'two_ii', 'any_cfa', 'two_cfa', 'cfa_count']


def bodies():
    inventory = {r['model']: r for r in read('slots')}
    rows = sample()
    for r in rows:
        s = inventory[r['model']]
        ii = sum(s[k]=='UHS-II' for k in ('sd1','sd2'))
        count = int(s['cfa1'])+int(s['cfa2'])
        r.update(any_ii=int(ii>0),two_ii=int(ii==2),any_cfa=int(count>0),
                 two_cfa=int(count==2),cfa_count=count)
    return rows


def evaluate(rows):
    details = []
    summary = []
    for unit in ('body','series'):
        folds = []
        for t in rows:
            train = [r for r in rows if (group(r)!=group(t) if unit=='series' else r!=t)]
            errors, age = age_errors(train,t)
            folds.append((train,t,errors,age))
        for name in ['reference']+FEATURES:
            gaps = []
            factors = ('price','replaced')+(() if name=='reference' else (name,))
            for train,t,errors,age in folds:
                pred = age+correction(train,t,errors,factors)
                gaps.append(t['actual']-pred)
                details.append(dict(unit=unit,feature=name,model=t['model'],
                                    actual_pct=t['actual'],pred_pct=pred,gap_pp=gaps[-1]))
            mae = mean(map(abs,gaps))
            if name=='reference':
                ref = mae
            summary.append(dict(unit=unit,feature=name,n=len(rows),
                                mae_pp=mae,gain_pp=ref-mae,rmse_pp=mean(x*x for x in gaps)**.5))
    return summary,details


def run():
    rows = bodies()
    scores, details = evaluate(rows)
    save('storage_features',rows)
    save('storage_scores',scores)
    save('storage_predictions',details)
