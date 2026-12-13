"""Paired, product-line held-out sensitivity checks for the wide video flag."""
from math import exp, log, log1p, sqrt
from random import Random
from statistics import fmean

from gearmetrics.analysis.design import cohorts, inputs, validate
from gearmetrics.analysis.panel import groups
from gearmetrics.repository import save


def features(r, curve, spec):
    age = r['years']
    ages = {'exp': [age], 'power': [log1p(age)], 'hinge': [age, max(0, age-5)]}
    x = ages[curve] + [r[k] for k in ('price', 'replaced', 'canon', 'nikon', 'panasonic', 'dslr')]
    flags = spec.split('_')
    if 'era' in flags:
        # November 2026 reference month. Era is a step in age, not independent time.
        x.append(int(round(age * 12) <= 82))
    if 'slots' in flags:
        x.append(r['dual_cf'])
    if 'wide' in flags:
        x.append(r['wide'])
    if 'brand' in flags:
        x += [r['wide'] * r[k] for k in ('canon', 'nikon')]
    return x


def ridge(x, y, test, penalty):
    """Solve centered ridge by Cholesky. Training constants have zero weight."""
    if penalty <= 0:
        raise ValueError("positive ridge penalty required")
    center = fmean(y)
    cols, points = [], []
    for col, point in zip(zip(*x, strict=True), zip(*test, strict=True), strict=True):
        mu = fmean(col)
        sd = sqrt(fmean((v-mu)**2 for v in col))
        if sd > 1e-12:
            cols.append([(v-mu)/sd for v in col])
            points.append([(v-mu)/sd for v in point])

    def dot(a, b):
        return sum(i*j for i, j in zip(a, b, strict=True))

    n = len(cols)
    lower = [[0.0]*n for _ in range(n)]
    beta = []
    for i, col in enumerate(cols):
        for j in range(i+1):
            value = dot(col, cols[j]) - dot(lower[i], lower[j])
            lower[i][j] = sqrt(value+penalty) if j == i else value/lower[j][j]
        rhs = dot(col, [v-center for v in y])
        beta.append((rhs-dot(lower[i][:i], beta))/lower[i][i])
    for i in reversed(range(n)):
        beta[i] = (beta[i]-sum(lower[j][i]*beta[j] for j in range(i+1, n)))/lower[i][i]
    return [center + sum(b*p[i] for b, p in zip(beta, points)) for i in range(len(test))]


def predict(rows, curve, spec, penalty):
    out = {}
    for (line,), test in groups(rows, 'line').items():
        train = [r for r in rows if r['line'] != line]
        fitted = ridge([features(r, curve, spec) for r in train],
                       [log(r['actual']) for r in train],
                       [features(r, curve, spec) for r in test], penalty)
        for r, value in zip(test, fitted, strict=True):
            out[r['model']] = exp(value)
    return out


def interval(deltas, draws=5000):
    # Hold predictions fixed and resample the paired line errors together.
    rng = Random(20261213)
    estimates = sorted(fmean(rng.choices(deltas, k=len(deltas))) for _ in range(draws))
    return estimates[int(.025*draws)], estimates[int(.975*draws)-1]


def compare(rows, base, alt, sample, curve, penalty, contrast):
    losses = []
    for (line,), batch in sorted(groups(rows, 'line').items()):
        a, b = [fmean(abs(r['actual']-pred[r['model']]) for r in batch)
                for pred in (base, alt)]
        losses.append((a, b, line))
    deltas = [b-a for a, b, _ in losses]
    low, high = interval(deltas)
    return dict(sample=sample, curve=curve, penalty=penalty, contrast=contrast,
                lines=len(losses), base_mae=fmean(a for a, _, _ in losses),
                alt_mae=fmean(b for _, b, _ in losses), delta_pp=fmean(deltas),
                lower_pp=low, upper_pp=high, improved=sum(d < -1e-10 for d in deltas))


def run():
    sets = cohorts(*inputs())
    scores, residuals = [], []
    for sample in ('extended', 'with_dslr', 'mirrorless'):
        rows = sets[sample]
        original = validate(rows, sample)
        base, wide = [{r['model']: r['pred_pct'] for r in original if r['terms'] == key}
                      for key in ('base', 'wide')]
        scores.append(compare(rows, base, wide, sample, 'original', '', 'wide'))
        for curve in ('exp', 'power', 'hinge'):
            for penalty in (1, 10):
                base = predict(rows, curve, 'base', penalty)
                wide = predict(rows, curve, 'wide', penalty)
                scores.append(compare(rows, base, wide, sample, curve, penalty, 'wide'))
        for controls in ('era', 'slots', 'era_slots'):
            ref = predict(rows, 'exp', controls, 1)
            alt = predict(rows, 'exp', controls + '_wide', 1)
            scores.append(compare(rows, ref, alt, sample, 'exp', 1, 'wide_given_' + controls))
        full = predict(rows, 'exp', 'era_slots_wide', 1)
        brand = predict(rows, 'exp', 'era_slots_wide_brand', 1)
        scores.append(compare(rows, full, brand, sample, 'exp', 1, 'brand_interactions'))
        for r in rows:
            pred = full[r['model']]
            residuals.append(dict(sample=sample, model=r['model'], line=r['line'],
                                  wide=r['wide'], actual_pct=r['actual'], predicted_pct=pred,
                                  gap_pp=r['actual']-pred))
    save('wide_stability', scores)
    save('heldout_residuals', sorted(residuals, key=lambda r: (r['sample'], -abs(r['gap_pp']))))
