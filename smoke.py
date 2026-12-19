from datetime import datetime
from sources import entries, selected, ZONE, CITY, MATH, fetch, safe_url
pools=[]
for src,url in [('stadt',CITY),('mathe',MATH)]:
 hits=list(entries(src,fetch(url))); pools.append(hits); print(src,len(hits))
 for e in hits[:4]: print(e['start'],e['title'][:85])
for e in selected(pools,datetime.now(ZONE)): print('RADAR:',e['start'],e['title'])
assert all(pools) and selected(pools,datetime.now(ZONE))
assert all('Kids Day' not in e['title'] or not e['start'].startswith('2026-12-19') for e in pools[0])
assert safe_url(CITY,'https://example.com/false') is None
print('PASS: echte Quellseiten, Auswahl, ausgebuchte Veranstaltung, externe Links')
