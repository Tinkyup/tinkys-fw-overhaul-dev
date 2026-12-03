"""Bonaventure offers the sortie-planning menu (Training Drills) in Parts 1 and 3, the way the Part 2 base script does
(HubExternal_MainBase RunSortiePlanMenu -> RunStartFacility '' 'SortiePlan'). His talk action is replaced by
施設開始拡張 [talk, 'SortiePlan', ''] in the same action slot, so he says his usual line and then the menu opens.
Rows: キャラ_A1_1部 ボナパルテ_FW, キャラXXX_A1_3部 ボナパルテ, and his Theodora-route free-time rows (Part 1 ch.4,5,7-12).
Conditions and positions untouched. Needs the 'Drills In Every Part' code patch or the item is greyed outside Part 2."""
import struct
src = open('/home/claude/p1rec/build_hub2.py').read(); exec(src.split('log=[]')[0])
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def raw(o):
    out = []
    for so, ao in sl:
        n = s(o + so)
        if not n: out.append(None); continue
        c = struct.unpack_from('<H', F.data, o + ao)[0]; arr = F.target(o + ao + 8)[1] if c else None
        out.append((n, [F.target(arr + 8 * i)[1] for i in range(c)] if c else []))
    return out
FREE = {'キャラ_A1_1部': 'ボナパルテ_FW', 'キャラXXX_A1_3部': 'ボナパルテ'}
SEO = ['キャラSEO_A9_1部4章', 'キャラSEO_A1_1部5章'] + ['キャラSEO_A1_1部%d章' % c for c in range(7, 13)]
n = 0
for g in list(FREE) + SEO:
    lo, c, b = grp(g)
    for k in range(c):
        o = b + rs * k
        if s(o + OFF['個人']) != 'PID_ボナパルテ': continue
        if g in FREE and s(o + OFF['識別ラベル']) != FREE[g]: continue
        r = raw(o); assert all(x is None or x[0] not in ('施設開始拡張',) for x in r[:3])
        if any(x and x[0] == '施設開始拡張' for x in r): continue
        hit = [i for i, x in enumerate(r) if i >= 3 and x and x[0] in ('月会話', '会話')]
        if not hit: continue
        if g in SEO and not (all(x is None for x in r[:3]) or any(x and x[0] == 'フラグチェック' and x[1][0].endswith('自由行動') for x in r[:3])): continue
        i = hit[0]; talk = '月会話' if r[i][0] == '月会話' else r[i][1][0]
        r[i] = ('施設開始拡張', [talk, 'SortiePlan', ''])
        set_scripts(o, sl, r); n += 1; print(g, s(o + OFF['識別ラベル']), raw(o))
open(P, 'wb').write(F.encode()); print('rows changed', n)
