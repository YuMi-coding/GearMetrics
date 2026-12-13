"""Rebuild the cross-sectional Sony depreciation study using only Python 3.10+."""
import math
from gearmetrics.repository import read, save
from statistics import mean

def index(month):
    year, month = map(int, month.split('-'))
    return 12 * year + month


def build():
    cpi = {r['month']: float(r['cpi']) for r in read('cpi')}
    cameras = {r['model']: r for r in read('cameras')}
    prices = read('prices')
    date = max(p['retrieved'] for p in prices)
    base = max(m for m in cpi if m <= date[:7])
    results = []
    for p in prices:
        if p['retrieved'] != date:
            continue
        c = cameras[p['model']]
        months = index(base) - index(c['announced'])
        usd, msrp = float(p['usd']), float(c['msrp_usd'])
        if min(months, usd, msrp) <= 0:
            raise ValueError(p['model'])
        adjusted = msrp * cpi[base] / cpi[c['announced']]
        real = usd / adjusted
        eligible = p['grade'] == 'Excellent' and p['method'] == 'grade_pick'
        results.append(dict(model=p['model'], announced=c['announced'], base=base,
                            months=months, msrp=msrp, adjusted=adjusted, ask=usd,
                            grade=p['grade'], nominal=usd/msrp, real=real,
                            annual_loss=1-real**(12/months), included=int(eligible)))
    if len({r['model'] for r in results}) != len(results):
        raise ValueError('Duplicate model in snapshot')
    return results


def fit(rows, curve):
    # Least squares on the original retention scale, constrained to R(0)=1.
    def error(k):
        return sum((r['real'] - curve(r['months']/12, k))**2 for r in rows)
    lo, hi = 0., 3.
    for _ in range(80):
        a, b = (2*lo+hi)/3, (lo+2*hi)/3
        if error(a) < error(b):
            hi = b
        else:
            lo = a
    return (lo+hi)/2


def compare(rows):
    curves = {'linear': lambda t,k: 1-k*t,
              'exponential': lambda t,k: math.exp(-k*t),
              'power': lambda t,k: (1+t)**(-k)}
    scores = []
    for name, curve in curves.items():
        errors = []
        for i, r in enumerate(rows):
            k = fit(rows[:i]+rows[i+1:], curve)
            errors.append(r['real']-curve(r['months']/12,k))
        scores.append(dict(curve=name, n=len(rows), k=fit(rows,curve),
                           loo_mae_pp=100*mean(map(abs,errors)),
                           loo_rmse_pp=100*math.sqrt(mean(x*x for x in errors))))
    return sorted(scores, key=lambda s:s['loo_mae_pp'])


def run():
    rows = build()
    save('results', rows)
    sample = [r for r in rows if r['included']]
    save('models', compare(sample))
    save('sensitivity', compare([r for r in sample if r['months'] >= 24]))
    print(f'{len(rows)} cameras, {len(sample)} comparable quotes')
