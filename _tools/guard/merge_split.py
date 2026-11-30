"""نقل نتايج «منو اللاعب؟» من البطاقات المؤقتة للبطاقات الأصلية (قرار إبراهيم 30 نوفمبر).

البطاقات اللي رجعت (rb/<المؤقتة> = {u: الأصلية}): كل يوم لعبته المؤقتة والأصلية ما لعبته ⇒ ينسخ p/ و r/ للأصلية،
وبعدها ينشال من المؤقتة (عشان نفس الشخص ما يطلع مرتين). يوم لعبوه الاثنين ⇒ تظل نتيجة الأصلية، وينشال من المؤقتة.
السجل أعداد بس. يتكرر بأمان (اللي انتقل ما ينتقل مرة ثانية).
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import heal as H


def main():
    info, cr = H.creds()
    h = {'Authorization': 'Bearer ' + cr.token}
    rb = H.req(f'{H.DB}/rb.json', h=h) or {}
    pairs = {n: x['u'] for n, x in rb.items() if isinstance(x, dict) and x.get('u') and x['u'] != n}
    p_all = H.req(f'{H.DB}/p.json', h=h) or {}
    r_all = H.req(f'{H.DB}/r.json', h=h) or {}
    rr = {(d, m, u): x for d, m, u, x in H.items(r_all)}
    pp = {(d, m, u): x for d, m, u, x in H.items(p_all)}
    moved = both = rmoved = 0
    for (d, m, u), x in list(pp.items()):
        old = pairs.get(u)
        if not old:
            continue
        if (d, m, old) in pp:
            both += 1
        else:
            H.req(f'{H.DB}/p/{d}/{m}/{old}.json', x, h=h, method='PUT')
            assert H.req(f'{H.DB}/p/{d}/{m}/{old}.json', h=h) == x
            moved += 1
            if (d, m, u) in rr and (d, m, old) not in rr:
                H.req(f'{H.DB}/r/{d}/{m}/{old}.json', rr[(d, m, u)], h=h, method='PUT'); rmoved += 1
        H.req(f'{H.DB}/p/{d}/{m}/{u}.json', h=h, method='DELETE')
        if (d, m, u) in rr:
            H.req(f'{H.DB}/r/{d}/{m}/{u}.json', h=h, method='DELETE')
    left = sum(1 for d, m, u, x in H.items(H.req(f'{H.DB}/p.json', h=h) or {}) if u in pairs)
    print(f'بطاقات: {len(pairs)} · نتايج انتقلت: {moved} (ومعها بصمة: {rmoved}) · أيام لعبوها الاثنين (ظلت الأصلية): {both} · باقي في المؤقتة: {left}')


if __name__ == '__main__':
    main()
