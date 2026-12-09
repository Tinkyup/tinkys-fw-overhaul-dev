"""picks.json under the look policy (decided 2026-12-09 while the owner slept, see CHANGES.md): no root turned more than 20 degrees,
skirts / aprons (Sk_, Ap_, Sc_) never turned, stiffness at most x2; colliders x1.5 allowed; particle radius not (no record to write in most files). Lysander's mount copy CD_045q is left as the
owner tested it."""
import pickle, glob, os, json, re, numpy as np
ok = lambda k: k[1] != 'rad' and not ((k[1] in ('out', 'up') and (k[2] > 20 or re.match('(Sk|Ap|Sc)_', k[0]))) or (k[1] == 'stiff' and k[2] > 2))
def same(a, b): return np.allclose(np.array(a), np.array(b)) if not isinstance(a, dict) else a == b
P_ = {}
LATE = {'イニオニ_CD_097y', 'オリンピア_CD_050y', 'カーラ_CD_007', 'グラディウス_CD_119', 'ザーコネ_CD_094', 'シンラ_CD_106', 'セテス_CD_040', 'チェイエン_CD_125', 'ヌディーヌ_CD_093y', 'ハルヴィン_CD_054y', 'ベンディッツ_CD_096', 'ミカエラ_CD_049y', 'リリアン_CD_044y'}   # missed by the first survey (short chains)
for f in sorted(glob.glob('/home/claude/blendwork/fix/*.pkl')):
    name = os.path.basename(f)[:-4]
    if name.endswith('CD_045q'): continue
    F = pickle.load(open(f, 'rb')); s0 = F['base']; C = F['C']; good = [k for k in C if ok(k)]
    def allowed(c):
        for r, q in c.get('Q', {}).items():
            if not any(r in C[k].get('Q', {}) and same(C[k]['Q'][r], q) for k in good): return False
        for n, o in c.get('ovr', {}).items():
            if not any(C[k].get('ovr', {}).get(n) == o for k in good): return False
        for n, o in c.get('bcol', {}).items():
            if not any(C[k].get('bcol', {}).get(n) == o for k in good): return False
        return True
    nw = lambda sc: all(sc[1].get(g, 0) <= s0[1].get(g, 0) + 5 for g in s0[1])
    allc = [(v[0], repr(k)) for k, v in F['single'].items() if k in good and nw(v)] + [(sc[0], str(i)) for i, (sc, c) in enumerate(F['combos']) if allowed(c) and nw(sc)]
    allc = [a for a in allc if a[0] <= (0.8 if name in LATE else 0.7) * s0[0]]   # at least 30 % less in the model (20 % for the 13 outfits measured late, decided 2026-12-09 evening), else leave the file alone
    if allc: b = min(allc); P_[name] = {'pick': b[1], 'base': s0[0], 'after': b[0]}
    print(name, s0[0], '->', (b if allc else 'none'))
json.dump(P_, open('/home/claude/blendwork/picks.json', 'w'), ensure_ascii=False, indent=1)
