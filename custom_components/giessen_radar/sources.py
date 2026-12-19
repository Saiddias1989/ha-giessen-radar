"""Read-only public event sources for the Gießen family radar."""
from datetime import datetime, timedelta
from html import unescape
import re
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

CITY = 'https://www.giessen.de/Rathaus/index.php?object=tx,2874.639.1&NavID=1894.6&La=1&ModID=11&period=4w'
MATH = 'https://www.mathematikum.de/veranstaltungen/kalender'
ZONE = ZoneInfo('Europe/Berlin')
MONTH = {k:i for i,k in enumerate('jan feb mär apr mai jun jul aug sep okt nov dez'.split(),1)}
FAMILY = re.compile(r'familie|kinder|kids\b|mitmach|bastel|ferienprogramm|puppentheater|kinderkino|vorles|märchen|sternwarte|experiment|spielmobil|jugendverkehrsschule|dampfbahn|dampfzug', re.I)
EXCLUDE = re.compile(r'ausgebucht|abgesagt|fällt aus|online-fortbildung|lehrkräft|webinar|warteliste|nur für schulklassen', re.I)


def clean(x):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', x)).split())


def pick(pattern, html):
    hit = re.search(pattern, html, re.S|re.I)
    return hit[1] if hit else ''


def safe_url(host, href):
    if not href:
        return None
    u=urljoin(host,unescape(href)); p=urlsplit(u)
    return u if p.scheme=='https' and p.netloc==urlsplit(host).netloc else None


def date_for(label, clock):
    numeric=re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})',label)
    if numeric:
        d,m,y=map(int,numeric.groups())
    else:
        short=re.search(r'(\d{1,2})\.\s+([^\W\d_]{3,})\.?\s+(\d{4})',label)
        if not short or short[2][:3].lower() not in MONTH:
            return None
        d,m,y=int(short[1]),MONTH[short[2][:3].lower()],int(short[3])
    times=re.search(r'\b(\d{1,2}):(\d{2})\b',clock)
    h,mi=map(int,times.groups()) if times else (0,0)
    try:
        return datetime(y,m,d,h,mi,tzinfo=ZONE)
    except ValueError:
        return None


def entries(source, html):
    if source=='stadt':
        rows=re.findall(r'<article\b[^>]*data-ikiss-mfid=[^>]+>(.*?)</article>',html,re.S|re.I)
    else:
        rows=re.findall(r'<div class="item article [^\"]+"[^>]*>.*?<a href="([^\"]+)"[^>]*>(.*?)</a>',html,re.S|re.I)
    if not rows:
        raise ValueError('Kalenderstruktur nicht erkannt')
    for row in rows:
        if source=='stadt':
            header=pick(r'<h4 class="liste-titel"[^>]*>(.*?)</h4>',row)
            title=clean(header)
            url=safe_url(CITY,pick(r'<a href="([^"]+)"',header))
            date=clean(pick(r'<small class="date"[^>]*>(.*?)</small>',row))
            time=clean(pick(r'<small class="time"[^>]*>(.*?)</small>',row))
            venue='Gießen · Ort im Veranstalterlink prüfen'
            if re.search(r' bis |\s[–-]\s',date):
                continue
        else:
            href,row=row
            title=clean(pick(r'<h4 class="title"[^>]*>(.*?)</h4>',row))
            url=safe_url(MATH,href)
            date=clean(pick(r'<div class="date"[^>]*>(.*?)</div>',row))
            time=clean(pick(r'<span class="time"[^>]*>(.*?)</span>',row))
            venue='Mathematikum, Liebigstraße 8, Gießen'
        raw=clean(row)
        start=date_for(date,time)
        if not (title and url and start) or EXCLUDE.search(raw):
            continue
        if not FAMILY.search(raw) and not re.search(r'sternenwerkstatt|flammenrohr',title,re.I):
            continue
        yield dict(title=title[:120],start=start.isoformat(),time=time[:65],place=venue,url=url,
                   source='Stadt Gießen' if source=='stadt' else 'Mathematikum',price='')


def fetch(url):
    r=Request(url,headers={'User-Agent':'Home Assistant Gießen-Familienradar/0.1','Accept':'text/html'})
    with urlopen(r,timeout=12) as res:
        if urlsplit(res.geturl()).hostname != urlsplit(url).hostname or res.headers.get_content_type()!='text/html':
            raise ValueError('Unerwartete Antwort')
        content=res.read(2_000_001)
        if len(content)>2_000_000:
            raise ValueError('Kalender zu groß')
        return content.decode(res.headers.get_content_charset() or 'utf-8','replace')


def selected(pools, now):
    # Upcoming weekends first, then the next verified family-friendly date.
    candidates={}
    for pool in pools:
        for evt in pool:
            dt=datetime.fromisoformat(evt['start'])
            if dt.date()<now.date() or dt.date()>now.date()+timedelta(days=28):
                continue
            if evt['time'] and dt.date()==now.date() and dt<now:
                continue
            key=re.sub(r'[^\w]+',' ',evt['title'].casefold()).strip(),dt.date()
            if key not in candidates or evt['source']=='Mathematikum':
                candidates[key]=evt
    def order(e):
        stamp=datetime.fromisoformat(e['start']); delta=(stamp.date()-now.date()).days
        return (0 if stamp.weekday()>=5 and delta<10 else 1, stamp)
    unique={}
    for event in sorted(candidates.values(),key=order):
        unique.setdefault(event['title'].casefold(),event)
    return list(unique.values())[:3]
