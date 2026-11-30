"""فحص (قراءة بس): اللي ضاعت بطاقتهم ورجعت (rb/ + مطابقة heal.py)، هل لهم توقعات أو تشكيلات أو خماسي
انحفظت في البطاقة المؤقتة وما هي في القديمة؟ السجل أعداد بس (المستودع عام).

تشغيل: FIREBASE_SA=... python3 _tools/guard/audit_split.py
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import heal as H


def main():
    info, cr = H.creds()
    h = {'Authorization': 'Bearer ' + cr.token}
    f = H.req(f'{H.DB}/f.json', h=h) or {}
    p_all = H.req(f'{H.DB}/p.json', h=h) or {}
    r_all = H.req(f'{H.DB}/r.json', h=h) or {}
    pairs, _ = H.match(f, p_all, r_all, fix_t=10 ** 15)
    rb = H.req(f'{H.DB}/rb.json', h=h) or {}
    src = {'rb': 0, 'match': 0}
    for new, x in rb.items():
        if isinstance(x, dict) and x.get('u'):
            pairs[new] = x['u']; src['rb'] += 1
    src['match'] = len(pairs) - src['rb']
    now = int(time.time() * 1000)
    import json
    D = json.load(open(os.path.join(H.os.path.dirname(__file__), '..', '..', 'predict', 'data.json'), encoding='utf8'))
    kick = {str(m['id']): m['t'] for m in D['matches']}
    pr = H.req(f'{H.DB}/pr.json', h=h) or {}
    tp = H.req(f'{H.DB}/tp.json', h=h) or {}
    k5 = H.req(f'{H.DB}/k5.json', h=h) or {}
    tot = {'pairs': len(pairs), 'pr_pairs': 0, 'pr_lost': 0, 'pr_lost_started': 0, 'pr_both': 0,
           'tp_lost': 0, 'k5_lost': 0, 'mano_days_new': 0}
    for new, old in pairs.items():
        lost = 0
        for mid, us in (pr or {}).items():
            us = us or {}
            if new in us and isinstance(us[new], dict):
                if old in us:
                    tot['pr_both'] += 1
                else:
                    lost += 1
                    if kick.get(str(mid), 0) <= now:
                        tot['pr_lost_started'] += 1
        if lost:
            tot['pr_pairs'] += 1; tot['pr_lost'] += lost
        tot['tp_lost'] += sum(1 for mid, us in (tp or {}).items() if new in (us or {}) and old not in (us or {}))
        k5d = k5 if isinstance(k5, dict) else {str(i): v for i, v in enumerate(k5) if v}
        tot['k5_lost'] += sum(1 for wk, us in k5d.items() if new in (us or {}) and old not in (us or {}))
        tot['mano_days_new'] += len({d for d, m, u, x in H.items(p_all) if u == new})
    print(' · '.join(f'{k}={v}' for k, v in tot.items()), '·', ' · '.join(f'src_{k}={v}' for k, v in src.items()))


if __name__ == '__main__':
    main()
