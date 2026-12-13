"""Check whether a single model or product line drives the successor result."""
from statistics import mean
from gearmetrics.analysis.features import predict, sample
from gearmetrics.repository import save


def group(r):
    return r['model'].split('-')[0].replace('a7cr','a7c')


def evaluate(rows, by_series):
    result = []
    for feature in ['', 'replaced']:
        errors = []
        for r in rows:
            train = [x for x in rows if (group(x)!=group(r) if by_series else x!=r)]
            pred, _ = predict(train, r, feature, True)
            errors.append(abs(pred-r['actual']))
        result.append(mean(errors))
    return dict(n=len(rows), replaced_n=sum(r['replaced'] for r in rows),
                beta_pp=predict(rows,rows[0],'replaced',True)[1],
                ref_mae_pp=result[0], new_mae_pp=result[1],
                improvement_pp=result[0]-result[1])


def run():
    rows = sample()
    checks = []
    for label, subset in [('all',rows),
                          ('omit_a7s_iii',[r for r in rows if r['model']!='a7s-iii']),
                          ('omit_a7s_line',[r for r in rows if group(r)!='a7s']),
                          ('omit_compact',[r for r in rows if not r['compact']])]:
        for by_series in (False, True):
            checks.append(dict(sample=label,holdout='series' if by_series else 'body',
                               **evaluate(subset,by_series)))
    save('robustness',checks)
