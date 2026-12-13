"""Used Camera Hub market-price extraction."""
import re
from datetime import datetime,timedelta
from html.parser import HTMLParser

FIELDS = "model asof usd change30_pct change90_pct n window_days url".split()


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script','style','noscript'):
            self.skip += 1

    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'):
            self.skip = max(0,self.skip-1)

    def handle_data(self,data):
        if not self.skip:
            self.parts.append(data)


def parse(html,model,url,today):
    page = Text()
    page.feed(html)
    text = ' '.join(' '.join(page.parts).split())
    def key(x):
        return re.sub('[^a-z0-9]','',x.lower()).replace('mark','')
    if re.search(r'\b(?:CAD|AUD|GBP|EUR|JPY)\b|CA\$|C\$', text, re.I):
        raise ValueError("unexpected currency")
    title = re.search(r'([A-Za-z0-9 -]+?) BODY ·',text)
    if not title or not key(title[1]).endswith(key(model)):
        raise ValueError('unexpected model')
    m = re.search(r'Market price\s*\$([\d,]+)\s*([▲▼])\s*([\d.]+)%\s*30d\s*([▲▼])\s*([\d.]+)%\s*90d',text)
    n = re.search(r'From ([\d,]+) verified sales in the last (30|90) days · updated ([A-Z][a-z]{2}) (\d{1,2})\b',text)
    if not m or not n:
        raise ValueError('missing price, change, date or transaction window')
    dt = datetime.strptime(f'{today.year} {n[3]} {n[4]}','%Y %b %d').date()
    if dt>today:
        dt=dt.replace(year=today.year-1)
    if today-dt>timedelta(days=45):
        raise ValueError('stale or invalid date')
    usd,count = int(m[1].replace(',','')),int(n[1].replace(',',''))
    change = [float(m[i+1])*(1 if m[i]=='▲' else -1) for i in (2,4)]
    if not 30<=usd<=50000 or count<8 or min(change)<=-100:
        raise ValueError('implausible data')
    return dict(zip(FIELDS,[model,dt.isoformat(),usd,*change,count,n[2],url]))


def status(row,old):
    for r in old:
        if (r['model'],r['asof'])==(row['model'],row['asof']):
            return 'duplicate' if all(float(r[k])==float(row[k]) for k in FIELDS[2:7]) else 'conflict'
    return 'new'


class HubCollector:
    parse = staticmethod(parse)
