"""run fixer.py for every flagged (unit, body) in survey.pkl: groups with >= 40 vertices and idle body > 3 % / mount > 2 % or attack > 10 %"""
import pickle, collections, subprocess, sys, os
X = pickle.load(open(os.environ.get('SURVEY', '/home/claude/blendwork/survey.pkl'), 'rb'))
R = collections.defaultdict(list)
for x in X:
    u, j, W = x['key']; bd = (x['look'].get('体モデル') or '').split('(')[0]
    for (pn, fr), res in x['poses'].items():
        if isinstance(res, dict):
            for g, (rb, rm, wx, n) in res.items(): R[(u, bd, g)].append((pn, rb, rm or 0, n))
T = collections.defaultdict(list)
for (u, bd, g), L in R.items():
    I = [l for l in L if l[0] == 'IdleLoop']; ib = max([l[1] for l in I] or [0]); im = max([l[2] for l in I] or [0])
    ab = max(l[1] for l in L); am = max(l[2] for l in L)
    if L[0][3] >= 40 and (ib > 3 or im > 2 or ab > 10 or am > 10): T[(u, bd)].append(g)
skip = set(sys.argv[1:])
for (u, bd), gs in sorted(T.items()):
    if u in skip or os.path.exists('/home/claude/blendwork/fix/%s_%s.pkl' % (u, bd)): continue
    print('==', u, bd, gs, flush=True)
    r = subprocess.run(['python3', '/home/claude/blendwork/fixer.py', u, bd, ','.join(gs)], capture_output=True, text=True)
    print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('base', 'combo', 'Trace', 'Error')) or 'Error' in l), flush=True)
