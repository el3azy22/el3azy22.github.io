"""فحص مؤقت لإعادة الشبكة: هل علامة الإعادة موجودة، وكم محاولة في السيرفر، وهل القاعدة منشورة. أعداد بس."""
import os, sys, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_fix as F
h = F.G.hdrs()
for item in filter(None, os.environ.get('GRID_CHECK', '').split(',')):
    d, u = item.split(':')
    print('اليوم', d, 'علامة الإعادة:', F.req('GET', f'rg/{u}/{d}', h), '· محاولات في السيرفر:', len(F.picks(F.req('GET', f'gp/{d}/{u}', h) or {})))
r = urllib.request.Request(F.DB + '/.settings/rules.json', headers=h)
rules = urllib.request.urlopen(r).read().decode()
print('قاعدة rg منشورة:', '"rg"' in rules)
