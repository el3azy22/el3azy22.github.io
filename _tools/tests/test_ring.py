"""اختبارات «حلقة الأسبوع» (بدون إنترنت): أسبوع كامل بمشجعين وهميين.   python3 _tools/tests/test_ring.py"""
import importlib.util, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sp = importlib.util.spec_from_file_location('ring', os.path.join(ROOT, '_tools/fans/ring.py'))
R = importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
ok = fail = 0
def check(name, got, want):
    global ok, fail
    good = got == want; ok += good; fail += not good
    print(('✅' if good else '❌'), name, '→', got, '' if good else f'(المتوقع {want})')

START, DAY = 1794859200000, 86400000
W = 4; d0, d1 = (W - 1) * 7 + 1, W * 7          # الأسبوع 4: الأيام 22-28
T = lambda d, h=12: START + (d - 1) * DAY + h * 3600e3
p_all, g_all, pr, tp, k5, rv = {}, {}, {}, {}, {}, {}
def mano(u, d, mode='easy', h=10): p_all.setdefault(str(d), {}).setdefault(mode, {})[u] = {'g': 2, 't': T(d, h)}
def grid(u, d, h=11): g_all.setdefault(str(d), {'p': {}})['p'][u] = {'a': [{'p': 'x', 't': T(d, h)}]}
# a: يلعب كل يوم منو اللاعب والشبكة ⇒ 14
for d in range(d0, d1 + 1): mano('aaaaaaaaaaaa', d); grid('aaaaaaaaaaaa', d)
# b: فوّت يوم ⇒ 12
for d in range(d0, d1): mano('bbbbbbbbbbbb', d); grid('bbbbbbbbbbbb', d)
# c: 5 تحديات في يوم واحد ⇒ قطعتين بس، وأول تحديين بالوقت
mano('cccccccccccc', d0, h=9); mano('cccccccccccc', d0, 'pro', h=8); grid('cccccccccccc', d0, h=10)
pr['m1'] = {'cccccccccccc': {'h': 1, 'a': 0, 'w': T(d0, 13)}}
tp['m1'] = {'cccccccccccc': {'x': 'a~b', 'w': T(d0, 14)}}
# d: نفس التحدي مرتين في يوم (توقعين لمباراتين) = قطعة وحدة · وتوقع قبل الأسبوع ما ينحسب · تقييم أقل من 11 ما ينحسب
pr['m1']['dddddddddddd'] = {'w': T(d0 + 1)}; pr['m2'] = {'dddddddddddd': {'w': T(d0 + 1, 15)}, 'eeeeeeeeeeee': {'w': T(d0 - 1)}}
rv['k1'] = {'h': 'ain', 'a': 'wahda', 't': T(d0 + 2), 'v': {'dddddddddddd': {'r': {str(i): 7 for i in range(10)}, 't': T(d0 + 2, 20)},
                                   'ffffffffffff': {'r': {str(i): 7 for i in range(11)}, 't': T(d0 + 3, 1)}}}
k5['10'] = {'dddddddddddd': {'w': T(d0 + 2, 9)}}
rv['k2'] = {'h': 'nasr', 'a': 'wasl', 't': T(d0 + 4), 'v': {'ffffffffffff': {'r': {str(i): 7 for i in range(11)}, 't': T(d0 + 4)}}}
ev = R.collect_events(d0, d1, START, DAY, p_all=p_all, g_all=g_all, pr_all=pr, tp_all=tp, k5_all=k5, rv_all=rv,
                      club_of={'ffffffffffff': 'wahda', 'dddddddddddd': 'ain'})
U = R.ring_days(ev, d0)
print('— القطع —')
check('كل يوم تحديين = 14 (حلقة كاملة)', R.pieces(U['aaaaaaaaaaaa']), 14)
check('فوّت يوم = 12', R.pieces(U['bbbbbbbbbbbb']), 12)
check('5 تحديات في يوم = قطعتين', R.pieces(U['cccccccccccc']), 2)
check('القطعتين = أول تحديين بالوقت (الخبير ثم منو اللاعب)', U['cccccccccccc'][0], 'em')
check('توقعين في يوم = قطعة وحدة', U['dddddddddddd'][1], 'p')
check('تقييم أقل من 11 لاعب ما ينحسب، والخماسي ينحسب', U['dddddddddddd'][2], 'k')
check('تقييم 11 لاعب لمباراة ناديه ينحسب', U['ffffffffffff'][3], 'r')
check('تقييم مباراة نادي ثاني ما ينحسب', U['ffffffffffff'][4], '')
check('توقع محفوظ قبل بداية الأسبوع ما ينحسب', 'eeeeeeeeeeee' in U, False)
print('\n— الأندية والشارة —')
out = R.build_ring(W, d0, T(d1), ev, {'aaaaaaaaaaaa': 'wahda', 'bbbbbbbbbbbb': 'wahda'}, None)
check('عدد اللي كمّلوا لكل نادي', out['clubs'], {'wahda': 1})
check('الشارة فاضية في أول أسبوع', out['prev'], {})
nxt = R.build_ring(W + 1, d1 + 1, T(d1 + 1), {}, {}, out)
check('أسبوع جديد: اللي كمّل ياخذ الشارة', nxt['prev'], {'w': W, 'done': ['aaaaaaaaaaaa']})
check('الحلقة تتصفر بداية الأسبوع', nxt['u'], {})
same = R.build_ring(W + 1, d1 + 1, T(d1 + 2), {}, {}, nxt)
check('الشارة تظل طول الأسبوع', same['prev'], {'w': W, 'done': ['aaaaaaaaaaaa']})
print(f'\nالنتيجة: {ok} نجح · {fail} فشل')
raise SystemExit(1 if fail else 0)
