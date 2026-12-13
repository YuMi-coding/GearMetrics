"""Offline diagnostics, separate from the frozen regression outputs."""
from datetime import date
from math import fsum, sqrt
from statistics import mean

from gearmetrics.analysis.design import cohorts, inputs, validate
from gearmetrics.analysis.panel import groups
from gearmetrics.repository import current, read, save

TERMS = ('years', 'price', 'replaced', 'canon', 'nikon', 'panasonic', 'dslr', 'dual_cf', 'wide')


def dot(x, y):
    return fsum(a * b for a, b in zip(x, y, strict=True))


def unit(x):
    norm = sqrt(dot(x, x))
    return [v / norm for v in x] if norm else []


def residual(x, basis):
    # Reorthogonalize to handle nearly dependent controls.
    for _ in range(2):
        for b in basis:
            coef = dot(x, b)
            x = [v - coef * w for v, w in zip(x, b, strict=True)]
    return x


def vifs(rows, terms=TERMS):
    columns = {}
    for key in terms:
        values = [r[key] for r in rows]
        center = mean(values)
        columns[key] = unit([v - center for v in values])
    for key, target in columns.items():
        if not target:
            yield dict(term=key, status='constant', vif='')
            continue
        basis = []
        for other, x in columns.items():
            if other == key or not x:
                continue
            r = residual(x, basis)
            if dot(r, r) > 1e-20:
                basis.append(unit(r))
        r = residual(target, basis)
        tolerance = dot(r, r)
        if tolerance <= 1e-20:
            yield dict(term=key, status='dependent', vif='')
        else:
            yield dict(term=key, status='ok', vif=1 / tolerance)


def coverage(rows):
    for (model,), series in sorted(groups(rows, 'model').items()):
        series.sort(key=lambda r: r['asof'])
        days = [date.fromisoformat(r['asof']) for r in series]
        gaps = [(b - a).days for a, b in zip(days, days[1:])]
        if 0 in gaps:
            raise ValueError(f'Duplicate date for {model}')
        # Treat each published window as ending on its as-of date.
        yield dict(model=model, snapshots=len(days), first=days[0].isoformat(),
                   last=days[-1].isoformat(), span_days=(days[-1] - days[0]).days,
                   max_gap_days=max(gaps, default=''),
                   window_changes=sum(a['window_days'] != b['window_days']
                                      for a, b in zip(series, series[1:])),
                   nonoverlap_pairs=sum(g >= int(b['window_days'])
                                        for g, b in zip(gaps, series[1:])))


def scores(rows, name):
    lines = {r['model']: r['line'] for r in rows}
    predictions = validate(rows, name)
    for p in predictions:
        p['line'] = lines[p['model']]
    errors = {(line, spec): mean(abs(r['gap_pp']) for r in ps)
              for (line, spec), ps in groups(predictions, 'line', 'terms').items()}
    for (spec,), ps in groups(predictions, 'terms').items():
        losses = [errors[line, spec] for line in sorted(set(lines.values()))]
        baseline = [errors[line, 'base'] for line in sorted(set(lines.values()))]
        yield dict(sample=name, terms=spec, bodies=len(ps), lines=len(losses),
                   body_mae_pp=mean(abs(p['gap_pp']) for p in ps),
                   line_mae_pp=mean(losses), delta_vs_base_pp=mean(losses)-mean(baseline),
                   lines_improved=sum(a < b - 1e-10 for a, b in zip(losses, baseline)))


def run():
    direct = read('hub')
    if (current().data / 'updates.csv').exists():
        direct += read('updates')
    panel = list(coverage(direct))
    sets = cohorts(*inputs())
    save('panel_coverage', panel)
    save('design_vif', [dict(sample=name, **v) for name, rows in sets.items()
                        for v in vifs(rows)])
    save('line_comparison', [s for name, rows in sets.items() for s in scores(rows, name)])
    print(f"{len(direct)} direct snapshots, {len(panel)} models, "
          f"{sum(r['snapshots'] > 1 for r in panel)} repeated, "
          f"{sum(r['nonoverlap_pairs'] for r in panel)} disjoint adjacent pairs")
