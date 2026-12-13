import math
import unittest
from gearmetrics.repository import read
from gearmetrics.analysis.depreciation import build, compare, fit


class Study(unittest.TestCase):
    def test_snapshot(self):
        rows = {r['model']:r for r in build()}
        self.assertEqual(len(rows),22)
        self.assertEqual({k for k,v in rows.items() if not v['included']},{'a7','a7r-vi'})
        self.assertEqual(len(read('cameras')),len(rows))

    def test_inflation(self):
        r = next(x for x in build() if x['model']=='a7-ii')
        self.assertEqual(r['months'],144)
        self.assertAlmostEqual(r['adjusted'],1699*336.040/236.151)
        self.assertAlmostEqual((1-r['annual_loss'])**12,r['real'])

    def test_curve(self):
        curve = lambda t,k: math.exp(-k*t)
        sample = [dict(months=t*12,real=curve(t,.15)) for t in range(1,9)]
        self.assertAlmostEqual(fit(sample,curve),.15)
        self.assertLess(compare(sample)[0]['loo_mae_pp'],1e-7)


class Features(unittest.TestCase):
    def test_lineage(self):
        from gearmetrics.analysis.features import sample
        rows = {r['model']:r for r in sample()}
        self.assertEqual(rows['a7r-v']['successors'],1)
        self.assertEqual(rows['a7-ii']['successors'],3)
        self.assertEqual(rows['a7cr']['successors'],0)

    def test_held_out_label(self):
        from gearmetrics.analysis.features import predict, sample
        test, *train = sample()
        for key in ('','replaced','mp_double'):
            self.assertEqual(predict(train,test,key,True),
                             predict(train,dict(test,actual=0),key,True))

    def test_series(self):
        from gearmetrics.analysis.robustness import evaluate, sample
        check = evaluate(sample(),True)
        self.assertEqual(check['replaced_n'],14)
        self.assertAlmostEqual(check['new_mae_pp'],4.4801255,places=5)


class Video(unittest.TestCase):
    def test_identity(self):
        from gearmetrics.analysis.video import market
        for p in market():
            self.assertAlmostEqual(p['actual'],p['new_to_real_msrp']*p['used_to_new']/100)

    def test_external(self):
        from gearmetrics.analysis.video import sample, add_video, market, evaluate
        rows = add_video(sample())
        self.assertEqual(sum(r['wide'] for r in rows),4)
        self.assertEqual(sum(r['fast'] for r in rows),5)
        self.assertNotIn('zv-e1',[r['model'] for r in rows])
        case = next(r for r in market() if r['model']=='zv-e1')
        before = evaluate(rows,'external',[case])
        after = evaluate(rows,'external',[dict(case,actual=1)])
        self.assertEqual([r['prediction_pct'] for r in before],
                         [r['prediction_pct'] for r in after])

    def test_consistency(self):
        from gearmetrics.analysis.video import sample, add_video, evaluate
        from gearmetrics.analysis.features import predict
        rows = add_video(sample())
        for case in rows:
            train = [x for x in rows if x!=case]
            expected = predict(train,case,'replaced',True)[0]
            result = evaluate(rows,'body',[case])
            actual = next(r['prediction_pct'] for r in result if r['spec']=='price+replaced')
            self.assertAlmostEqual(actual,expected)


class Substitution(unittest.TestCase):
    def test_slots(self):
        from gearmetrics.analysis.substitution import candidates, fits, PROFILES
        a = candidates()['a7-v']
        self.assertTrue(fits(a,PROFILES['super35_mixed']))
        self.assertFalse(fits(a,PROFILES['super35_two_cfa']))
        self.assertFalse(fits(a,PROFILES['wide_two']))

    def test_cost(self):
        from gearmetrics.analysis.substitution import compare
        fresh = {r['profile']:r for r in compare()}
        owned = {r['profile']:r for r in compare(owned_sd=1,owned_cfa=1)}
        self.assertEqual(fresh['wide_one']['delta_usd'],-840)
        self.assertEqual(fresh['wide_two']['lowest_usd'],3825)
        self.assertEqual(owned['super35_mixed']['media_usd'],0)
        for r in fresh.values():
            self.assertNotEqual(r['target'],r['alternative'])
            self.assertLessEqual(r['within_3000'],r['within_4000'])


class Storage(unittest.TestCase):
    def test_coverage(self):
        slots = {r['model']:r for r in read('slots')}
        for c in read('cameras'):
            self.assertEqual(bool(slots[c['model']]['sd2']),bool(int(c['dual_slot'])))
        self.assertEqual(len(read('buffer')),18)

    def test_overlap(self):
        from gearmetrics.analysis.media import bodies
        from gearmetrics.analysis.video import add_video
        rows = add_video(bodies())
        self.assertEqual([r['model'] for r in rows if r['two_cfa']!=r['wide']],['a7r-v'])

    def test_reference(self):
        from gearmetrics.analysis.media import evaluate, bodies
        scores, details = evaluate(bodies())
        self.assertAlmostEqual(scores[0]['mae_pp'],4.274039,places=5)
        self.assertEqual(len(details),280)


class CrossBrand(unittest.TestCase):
    def test_quotes_and_groups(self):
        from gearmetrics.analysis.crossbrand import data
        rows = data()
        self.assertEqual(len({r['model'] for r in rows}),35)
        self.assertEqual(sum(r['method']=='grade_pick' for r in rows),32)
        self.assertEqual(sum(r['line']=='Canon EOS R6' for r in rows),3)

    def test_coverage(self):
        from gearmetrics.analysis.crossbrand import data, diagnostics
        main = [r for r in data() if r['method']=='grade_pick']
        stats = diagnostics(main,'main')
        self.assertEqual((stats['wide_only'],stats['dual_only']),(3,1))
        self.assertAlmostEqual(stats['pair_vif'],1/(1-stats['phi']**2))

    def test_full_rank(self):
        from gearmetrics.analysis.crossbrand import data, report, validate
        rows = [r for r in data() if r['method']=='grade_pick' and r['model']!='a7r-v']
        self.assertTrue(all(s['missing']==0 for s in report(validate(rows,'test'))))


class Design(unittest.TestCase):
    def test_price_blind(self):
        from gearmetrics.analysis.design import inputs, cohorts, rank
        base, options = inputs()
        old = cohorts(base, options)['v06']
        original = rank(old, options, 2)
        self.assertEqual(len(original),120)
        self.assertEqual(original,rank(old,[dict(r,actual=500) for r in options],2))

    def test_architecture(self):
        from gearmetrics.analysis.design import inputs, cohorts, information
        base, options = inputs()
        old = cohorts(base,options)['v06']
        dslr = [r for r in options if r['dslr']]
        self.assertAlmostEqual(information(old),information(old+dslr[:1]))
        self.assertGreater(information(old+dslr),information(old))

    def test_grade(self):
        from gearmetrics.analysis.design import inputs, cohorts
        sets = cohorts(*inputs())
        self.assertEqual([len(s) for s in sets.values()],[32,40,44,49])
        self.assertTrue(all(r['actual'] is not None for r in sets['extended']))


class Panel(unittest.TestCase):
    def test_events(self):
        from gearmetrics.analysis.panel import daily
        events = read('events')
        points = list(daily(events))
        self.assertEqual(len(points),72)
        self.assertEqual(sum(p['n'] for p in points),93)
        self.assertTrue(all(r['sold_date']<=r['update_utc'] for r in events))

    def test_trends(self):
        from gearmetrics.analysis.panel import trends
        points = list(trends(read('hub')))
        self.assertEqual(len(points),81)
        p = next(r for r in points if r['model']=='Canon EOS R6 Mark II' and r['lag']==90)
        self.assertEqual((p['kind'],p['day'],p['usd']),('inferred','2026-09-13',1928.34))

    def test_refresh(self):
        from datetime import date
        from gearmetrics.collectors.hub import parse, status
        html = '<h1>Canon EOS R6 Mark II</h1> BODY · RF Market price $1,749 ▼ 2.5% 30d▼ 9.3% 90d From 119 verified sales in the last 30 days · updated Dec 12'
        row = parse(html,'Canon EOS R6 Mark II','',date(2026,12,13))
        self.assertEqual(status(row,read('hub')),'duplicate')
        self.assertEqual(status(dict(row,usd=1700),read('hub')),'conflict')
        self.assertEqual(status(row,[]),'new')
        with self.assertRaises(ValueError):
            parse(html,'Canon EOS R6','',date(2026,12,13))
        with self.assertRaises(ValueError):
            parse(html.replace('Market price','Asking price'),row['model'],'',date(2026,12,13))

    def test_channel(self):
        from gearmetrics.analysis.panel import channels
        rows = list(channels())
        self.assertEqual(len(rows),14)
        self.assertEqual(next(x for x in rows if x['model']=='Canon EOS R6 Mark II')['gap_usd'],255)
