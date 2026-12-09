"""Greedy combo search under the pickfix2 look policy, for outfits where no single candidate or fixer combo passed:
start from nothing, add the allowed single candidate (top 6 by single score) that lowers the total most with no group more
than 5 worse than base; up to 4 steps. Each tested combo is appended to fix/<name>.pkl 'combos' (pickfix2 then picks)."""
import sys, pickle, re
sys.path[:0] = ['/home/claude/blendwork']
import fixer
ok = lambda k: k[1] != 'rad' and not ((k[1] in ('out', 'up') and (k[2] > 20 or re.match('(Sk|Ap|Sc)_', k[0]))) or (k[1] == 'stiff' and k[2] > 2))   # pickfix2's policy
if __name__ == '__main__':
    for name in sys.argv[1:]:
        f = '/home/claude/blendwork/fix/%s.pkl' % name; F = pickle.load(open(f, 'rb')); s0 = F['base']; C = F['C']
        u, body = name.split('_', 1)
        nw = lambda sc: all(sc[1].get(g, 0) <= s0[1].get(g, 0) + 5 for g in s0[1])
        good = sorted([k for k in C if ok(k)], key=lambda k: F['single'][k][0])[:6]
        cur, cs, curk = {}, s0, []
        for step in range(4):
            best = None
            for k in good:
                if k in curk: continue
                cand = fixer.merge(cur, C[k]) if cur else fixer.merge(C[k])
                sc = fixer.score(fixer.run(F['keys'], body, cand)); F['combos'].append((sc, cand))
                print(name, step, curk + [k], sc[0], flush=True)
                if nw(sc) and sc[0] < cs[0] and (best is None or sc[0] < best[0][0]): best = (sc, cand, k)
            if best is None: break
            cs, cur = best[0], best[1]; curk.append(best[2])
            pickle.dump(F, open(f, 'wb'))
        pickle.dump(F, open(f, 'wb'))
        print('==', name, s0[0], '->', cs[0], curk, flush=True)
