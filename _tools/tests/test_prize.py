"""اختبار جائزة ROVE (القسم 3أ، v3.9) بدون إنترنت.   python3 _tools/tests/test_prize.py"""
import importlib.util, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sp = importlib.util.spec_from_file_location('prize', os.path.join(ROOT, '_tools/predict/prize.py'))
Z = importlib.util.module_from_spec(sp); sp.loader.exec_module(Z)
ok = fail = 0
def check(name, got, want):
    global ok, fail
    good = got == want; ok += good; fail += not good
    print(('✅' if good else '❌'), name, '→', got, '' if good else f'(المتوقع {want})')

D = Z.DAY1; DAY = Z.DAYMS; H = 3600000
# الأسبوع 4 = 8–14 ديسمبر. جولة 11: مباراتين السبت والأحد + وحدة مؤجلة للأسبوع اللي بعده
T1, T2, T3 = D + 25 * DAY + 17 * H, D + 26 * DAY + 17 * H, D + 33 * DAY + 17 * H
ms = [{'id': 'a', 'wk': 11, 't': T1, 'st': 6, 'sh': 2, 'sa': 1},
      {'id': 'b', 'wk': 11, 't': T2, 'st': 6, 'sh': 0, 'sa': 0},
      {'id': 'c', 'wk': 11, 't': T3, 'st': 6, 'sh': 3, 'sa': 3}]      # مؤجلة: ما تدخل الجائزة
# جولات قبل (للمشاركة): 8 و9 و10
for i, wk in enumerate((8, 9, 10)):
    ms.append({'id': f'p{wk}', 'wk': wk, 't': D + i * 7 * DAY + 3 * DAY, 'st': 6, 'sh': 1, 'sa': 0})
pk = lambda h, a, w, n='سعيد', x=False: {'h': h, 'a': a, 'w': w, 'n': n, **({'x': True} if x else {})}
picks = {
  'a': {'U1aaaaaaaaaaaa': pk(2, 1, T1 - 9 * H), 'U2bbbbbbbbbbbb': pk(2, 1, T1 - 5 * H), 'U3cccccccccccc': pk(2, 1, T1 - 8 * H, n='')},
  'b': {'U1aaaaaaaaaaaa': pk(0, 0, T2 - 9 * H), 'U2bbbbbbbbbbbb': pk(0, 0, T2 - 6 * H), 'U3cccccccccccc': pk(0, 0, T2 - 9 * H, n='')},
  'c': {'U2bbbbbbbbbbbb': pk(3, 3, T3 - H)},                                # 10 نقاط زيادة بس مؤجلة
}
for wk in (8, 9, 10):   # U1 وU3 شاركوا 3 جولات قبل، U2 شارك جولة وحدة بس قبل
    picks[f'p{wk}'] = {'U1aaaaaaaaaaaa': pk(1, 0, 0), 'U3cccccccccccc': pk(1, 0, 0, n='')}
picks['p10']['U2bbbbbbbbbbbb'] = pk(1, 0, 0)
cfg = {'from': 11, 'to': 26, 'season': True}

print('— قبل الإعلان —')
now = T2 + 2 * H
out, wins = Z.compute(ms, picks, now, {}, cfg, {}, {})
check('ما ينعلن قبل 24 ساعة من آخر مباراة في الأسبوع', '11' in out, False)

print('— الإعلان والترتيب —')
now = T2 + 27 * H
out, wins = Z.compute(ms, picks, now, {}, cfg, {}, {})
r = out['11']; o = r['ch'][-1]
check('الجولة 11 انعلنت', '11' in out, True)
check('المؤجلة ما تدخل: مباراتين بس', r['m'], 2)
check('التعادل (20 نقطة) ينفك بالأبكر في آخر توقع: U1', o['u'], 'U1aaaaaaaaaaaa'[:12])
check('العرض مفتوح 7 أيام', o['d'] - o['s'], 7 * DAY)
check('السيرفر ياخذ المعرّف الكامل', wins['11']['u'], 'U1aaaaaaaaaaaa')
check('العام ما فيه المعرّف الكامل', 'fu' in Z.public(out, cfg)['r']['11']['ch'][0], False)

print('— ما استلم خلال 7 أيام ← اللي بعده —')
prev = {'r': out}
now2 = o['d'] + 1
out2, wins2 = Z.compute(ms, picks, now2, prev, cfg, {}, {})
ch = out2['11']['ch']
check('الأول انتهت مهلته', ch[0]['st'], 'expired')
# U2 (المركز الثاني) شارك جولتين بس (10 و11) ← ما ينطبق عليه؛ U3 بدون اسم ← ما ينطبق؛ ما في أحد
check('اللي بعده ما تنطبق عليه الشروط (جولتين، بدون اسم) ← ما في عرض جديد', len(ch), 1)

print('— الاستلام —')
out3, wins3 = Z.compute(ms, picks, now + DAY, {'r': out}, cfg, {'11': {'U1aaaaaaaaaaaa'}}, {})
check('استلم ← claimed', out3['11']['ch'][-1]['st'], 'claimed')
check('بعد الاستلام ما في عرض مفتوح للسيرفر', '11' in wins3, False)

print('— استبعاد المدير (بيانات مكررة) ← اللي بعده —')
picks['p9']['U2bbbbbbbbbbbb'] = pk(1, 0, 0)          # الحين U2 شارك 3 جولات
out4, _ = Z.compute(ms, picks, now + DAY, {'r': out3}, cfg, {'11': {'U1aaaaaaaaaaaa'}}, {'11': {'U1aaaaaaaaaaaa'}})
ch = out4['11']['ch']
check('الأول استبعد', ch[0]['st'], 'dq')
check('العرض للثاني U2', ch[-1]['u'], 'U2bbbbbbbbbbbb'[:12])

print('— كاب واحد بالموسم —')
# جولة 12 في الأسبوع اللي بعده: U1 الأول بس استلم في 11 ← الكاب لـU2
T4 = D + 32 * DAY + 17 * H
ms.append({'id': 'd', 'wk': 12, 't': T4, 'st': 6, 'sh': 1, 'sa': 1})
picks['d'] = {'U1aaaaaaaaaaaa': pk(1, 1, T4 - 9 * H), 'U2bbbbbbbbbbbb': pk(0, 0, T4 - 9 * H)}
out5, _ = Z.compute(ms, picks, T4 + 27 * H, {'r': out3}, cfg, {'11': {'U1aaaaaaaaaaaa'}}, {})
check('U1 استلم قبل ← الجولة 12 لـU2', out5['12']['ch'][-1]['u'], 'U2bbbbbbbbbbbb'[:12])

print('— عدد الجولات في ملف التحقق وقت إعلان الجولة (26 ديسمبر) —')
# U3 ما شارك في الجولة 12 لين بعد إعلان 11؛ ونضيف لـU2 جولة 12: ملف الجولة 11 يظل يعد اللي قبل إعلانها بس
cnt = lambda o, k, u: next((t[6] for t in o[k]['top'] if t[0] == u[:12]), None)
check('الجولة 11: U2 = 3 جولات (8 و9… قبل الإعلان)، مب 4 بعد الجولة 12', cnt(out5, '11', 'U2bbbbbbbbbbbb'), 3)
check('الجولة 12: U2 = 4 جولات', cnt(out5, '12', 'U2bbbbbbbbbbbb'), 4)

print(f'\nالنتيجة: {ok} نجح · {fail} فشل')
raise SystemExit(1 if fail else 0)
