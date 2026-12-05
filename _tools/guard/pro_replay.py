"""إعادة تحدي الخبير (قرار إبراهيم 3 ديسمبر): مشجع لاعبه السري طلع من الدوري وانشال من القائمة.
نمسح نتيجة الخبير حقته في اليوم (p/<يوم>/pro/<uid>)، وننقص عدادات اليوم والنادي واحد، ونكتب rp/<uid>/<يوم> = true
فالصفحة تمسح الخسارة من تلفونه ويلعب بلاعب ثاني. بس للي خسر (g = 0). السجل أعداد بس.
REPLAY="<يوم>:<أول 12 حرف من المعرّف>,..." (للعبة اللي ما كملت: المعرّف كامل) """
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import heal as H
info, cr = H.creds(); h = {'Authorization': 'Bearer ' + cr.token}
done = 0
for item in filter(None, os.environ.get('REPLAY', '').split(',')):
    d, pre = item.split(':')
    v = H.req(f'{H.DB}/p/{d}/pro.json', h=h) or {}
    us = [u for u in v if u.startswith(pre)]
    if not us and len(pre) >= 20:   # لعبة ما كملت (ما لها نتيجة في السيرفر): المعرّف كامل، نكتب rp بس (5 ديسمبر)
        H.req(f'{H.DB}/rp/{pre}/{d}.json', data=True, h=h, method='PUT'); done += 1; print(f'يوم {d}: لعبة ما كملت، انكتبت الإعادة'); continue
    if len(us) != 1: print(f'يوم {d}: لقينا {len(us)} مطابقة، ما سوينا شي'); continue
    u = us[0]; x = v[u] or {}
    if x.get('g'): print(f'يوم {d}: فاز، ما تنطبق'); continue
    c = x.get('c') or ''
    for path in [f's/{d}/pro/n'] + ([f'c/{d}/pro/{c}/n'] if c else []):
        n = H.req(f'{H.DB}/{path}.json', h=h) or 0
        if n > 0: H.req(f'{H.DB}/{path}.json', data=n - 1, h=h, method='PUT')
    H.req(f'{H.DB}/rp/{u}/{d}.json', data=True, h=h, method='PUT')
    H.req(f'{H.DB}/p/{d}/pro/{u}.json', h=h, method='DELETE')
    done += 1
print(f'انطبقت إعادة الخبير: {done}')
