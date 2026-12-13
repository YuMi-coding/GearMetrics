"""Build separate transaction, direct-market and inferred trend panels."""
from collections import defaultdict
from datetime import date, timedelta
from statistics import median
from gearmetrics.repository import read, save, current


def groups(rows, *keys):
    out = defaultdict(list)
    for r in rows:
        out[tuple(r[k] for k in keys)].append(r)
    return out


def daily(events):
    for (model,day),rs in sorted(groups(events,'model','sold_date').items()):
        prices = [float(r['usd']) for r in rs]
        yield dict(model=model,date=day,n=len(rs),median_usd=median(prices),
                   min_usd=min(prices),max_usd=max(prices),
                   us_origins=sum(r['origin']=='US' for r in rs))


def trends(hub):
    for (model,),rs in sorted(groups(hub,'model').items()):
        r = max(rs,key=lambda x:x['asof'])
        for lag in (90,30,0):
            day = date.fromisoformat(r['asof'])-timedelta(days=lag)
            pct = float(r[f'change{lag}_pct']) if lag else 0
            yield dict(model=model,anchor=r['asof'],day=str(day),lag=lag,
                       usd=round(float(r['usd'])/(1+pct/100),2),
                       kind='inferred' if lag else 'published',change_to_anchor_pct=pct,
                       anchor_window_days=r['window_days'])


def channels():
    mpb = {r['model']:float(r['usd']) for r in read('prices') if r['method']=='grade_pick'}
    for file in ('expansion','candidates'):
        mpb.update({r['model']:float(r['ask']) for r in read(file) if r['method']=='grade_pick'})
    for r in read('sold30'):
        if r['model'] in mpb:
            ask = mpb[r['model']]
            sold = float(r['median_usd'])
            yield dict(model=r['model'],mpb_retrieved='2026-12-12',ebay_update_utc=r['update_utc'],
                       mpb_ask=ask,ebay_median=sold,n=r['n'],gap_usd=ask-sold,
                       ask_over_sold_pct=100*(ask/sold-1))


def run():
    events = read('events')
    hub = read('hub')
    save('daily_sales',list(daily(events)))
    save('daily_screened',list(daily([x for x in events if x['screen']=='ungraded' and x['origin']=='US'])))
    panel = list(trends(hub))
    save('trend_panel',panel)
    save('channel_gaps',list(channels()))
    matched = [r for r in panel if r['model']!='Nikon Z5 II' and r['anchor']=='2026-12-12' and r['anchor_window_days']=='30']
    for lag in [30,90]:
        changes = [x['change_to_anchor_pct'] for x in matched if x['lag']==lag]
        print('Dec 12 frozen cohort:',lag,len(changes),median(changes),sum(x<0 for x in changes))
    print('Repeat dates:',sum(len(v)>1 for v in groups(hub,'model').values()))
    combined = hub+(read('updates') if (current().data/'updates.csv').exists() else [])
    if any(len(v)>1 for v in groups(combined,'model','asof').values()):
        raise ValueError('Duplicate model/date in direct series')
    save('observed_panel',sorted(combined,key=lambda r:(r['model'],r['asof'])))
    save('latest_trends',list(trends(combined)))
    gaps = list(channels())
    print('Median ask premium (%):',median(r['ask_over_sold_pct'] for r in gaps))
    save('matched_panel',matched)
    save('matched_summary',[dict(lag_days=lag,n=len(changes),
            falling=sum(c<0 for c in changes),median_pct=median(changes))
            for lag in [30,90] for changes in [[r['change_to_anchor_pct'] for r in matched if r['lag']==lag]]])
