"""Cost of meeting a recording requirement within the observed cohort."""
from gearmetrics.repository import read, save
from itertools import permutations

PROFILES = {
    'wide_one': (1.1, False, ('SD',)),
    'wide_two': (1.1, True, ('SD','SD')),
    'super35_two': (1.5, True, ('SD','SD')),
    'wide_two_cfa': (1.1, True, ('CFA','CFA')),
    'super35_two_cfa': (1.5, True, ('CFA','CFA')),
    'super35_mixed': (1.5, True, ('CFA','SD')),
}


def candidates():
    # Fixed v0.4 US snapshot. ZV-E1 is the only external Excellent comparator.
    price = {r['model']:float(r['usd']) for r in read('prices')
             if r['grade']=='Excellent' and r['retrieved']=='2026-12-12'}
    price.update({r['model']:float(r['used_low']) for r in read('market')
                  if r['grade']=='Excellent' and r['model'] not in price})
    crop = {r['model']:float(r['approx_crop']) for r in read('video120')}
    return {r['model']:dict(r, body=price[r['model']], crop=crop[r['model']])
            for r in read('slots') if r['codec_guide'] and r['model'] in price}


def fits(r, profile):
    limit, evf, cards = profile
    if r['crop']>limit or (evf and not int(r['evf'])):
        return False
    return any(all(r[c.lower()+str(i)] in ('1','UHS-II') for c,i in zip(cards,slots))
               for slots in permutations((1,2),len(cards)))


def compare(target='a7s-iii', owned_sd=0, owned_cfa=0):
    bodies = candidates()
    cost = {r['card']:float(r['usd']) for r in read('cards')}
    for name, profile in PROFILES.items():
        if not fits(bodies[target],profile):
            continue
        cards = profile[2]
        extra = sum(max(0,cards.count(k)-n)*cost[k]
                    for k,n in [('SD',owned_sd),('CFA',owned_cfa)])
        base = bodies[target]['body']+extra
        alts = sorted((r['body']+extra,m) for m,r in bodies.items()
                      if m!=target and fits(r,profile))
        low, model = alts[0] if alts else (None,'')
        yield dict(target=target,profile=name,owned_sd=owned_sd,owned_cfa=owned_cfa,
                   media_usd=extra,target_usd=base,alternative=model,lowest_usd=low,
                   delta_usd=None if low is None else low-base,
                   ratio=None if low is None else low/base,
                   count=len(alts),within_target=sum(p<=base for p,m in alts),
                   **{f'within_{b}':sum(p<=b for p,m in alts) for b in [2500,3000,4000]},
                   choices=' | '.join(f'{m} {p:g}' for p,m in alts))


def run():
    save('substitution',[row for t in candidates() for s,c in [(0,0),(1,1)]
                         for row in compare(t,s,c)])
