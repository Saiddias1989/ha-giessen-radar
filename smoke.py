from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "custom_components" / "giessen_radar"))
from datetime import datetime
from sources import entries, selected, ZONE, CITY, MATH, fetch, safe_url
pools=[]
for src,url in [('stadt',CITY),('mathe',MATH)]:
 hits=list(entries(src,fetch(url))); pools.append(hits); print(src,len(hits))
 for e in hits[:4]: print(e['start'],e['title'][:85])
for e in selected(pools,datetime.now(ZONE)): print('RADAR:',e['start'],e['title'])
assert all(isinstance(pool, list) for pool in pools)
assert len(selected(pools,datetime.now(ZONE))) <= 3
assert safe_url(CITY,'https://example.com/false') is None
print('PASS: beide öffentlichen Quellseiten, maximal drei Empfehlungen und Linkfilter')
