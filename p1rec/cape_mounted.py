"""Default outfit loses its cape while the unit is in a mounted class (owner's request).
The game already does this for Jasmine and Centurio: a row [AID_x, デフォルト衣装, SID_乗り降り] -> body 'CD_nnn(-A)'
(the '(-A)' suffix hides the model's part A; Dietrich's own no-cape row and the chariot rows use it the same way).
Rows of that kind are appended for every character whose default-outfit body is a model the game itself uses with
'(-A)' somewhere, i.e. a model known to have that part. Ishmael's no-cape form in the game is '(-AB)', used as is.
usage: cape_mounted.py <AssetTable path> [write]"""
import sys, struct, re, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
P = sys.argv[1]; WRITE = len(sys.argv) > 2
A = SK(P); af = [f[0].replace('\n', ' ') for f in A.F]; bi = af.index('体モデル'); n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']
rows = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
S = Schema(A.K); allb = set()
for inst in S.inst:
    t = S.types[inst['type']]
    for f in t['fields']:
        if f[0] == '体モデル':
            for r in range(inst['count']):
                v = cell(A.K, inst['rows'] + t['rs'] * r, f)
                if v: allb.add(v)
base = lambda b: re.sub(r'\s*\(.*\)$', '', b)
suf = lambda b: (re.search(r'\((-[AB]+)\)$', b) or [None, ''])[1]
hasA = {base(b) for b in allb if 'A' in suf(b)}
MOUNT = 'SID_乗り降り'
NATIVE_OK = {'AID_カイ', 'AID_ティアラ', 'AID_ボナパルテ', 'AID_トビヤス', 'AID_エスメラルダ'}
chars = collections.OrderedDict()
for i, r in enumerate(rows[:2853]):
    if r[bi] and r[0]:
        aid = [c for c in r[0][0] if c.startswith('AID_')]
        if aid: chars.setdefault(aid[0], []).append(i)
plan = []; skipped = []
for aid, idx in chars.items():
    body_rows = [(i, rows[i][bi], [g for g in rows[i][0]]) for i in idx]
    if any(MOUNT in g for _, _, gs in body_rows for g in gs): skipped.append((aid, 'game already has a mounted row')); continue
    for k, (i, body, gs) in enumerate(body_rows):
        if 'A' in suf(body): continue
        # v3: only the two models for which the game itself defines a cape-off form (its マント無し rows): Ishmael's
        # bodies '(-AB)' and Dietrich's CD_019 '(-A)'. On other models '(-A)' hides some other part, not the cape
        # (owner: the first version only took the cape off Ishmael), so those rows are no longer made.
        known = True
        if not (aid == 'AID_イシュマール' or base(body) == 'CD_019'): continue
        for g in gs:
            if 'デフォルト衣装' not in g: continue
            extra = []; dead = False
            for i2, body2, gs2 in body_rows[k + 1:]:
                for g2 in gs2:
                    s1, s2 = set(g), set(g2)
                    if s2 <= s1: dead = True                                   # a later row replaces this body whenever g holds
                    elif s1 < s2 and base(body2) != base(body):
                        d = s2 - s1
                        if len(d) == 1 and next(iter(d)) in ('3部', '!3部', '1部', '2部'):
                            x = next(iter(d)); extra.append(x[1:] if x.startswith('!') else '!' + x)
                        else: dead = 'complex'
            if dead: 
                if dead == 'complex': skipped.append((aid, i, body, 'later row with other conditions'))
                continue
            newb = base(body) + (' (-AB)' if aid == 'AID_イシュマール' or 'B' in suf(body) else '(-A)')
            plan.append((g + sorted(set(extra)) + [MOUNT], newb, i, known))
print(P[-50:], 'rows', n, 'models with a hideable part A', len(hasA), '| new rows', len(plan))
for c, b_, i, kn in plan: print('  ', i, c, '->', b_, '' if kn else '(untried model)')
print('skipped', skipped)
if not WRITE or not plan: sys.exit()
have = {(tuple(map(tuple, r[0])), r[bi]) for r in rows if r[0] and r[bi]}
plan = [p for p in plan if ((tuple(p[0]),), p[1]) not in have]
tmpl = next(r for r in range(2853) if rows[r][0] and rows[r][bi] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(rows[r]) if j not in (0, bi)))
K = A.K; Src = IsFile(open(P, 'rb').read())
Merger(K, Src).insert_rows('アセットテーブル', None, [b0 + rs * tmpl] * len(plan), rs)
A2 = SK.__new__(SK); A2.K = K; A2.reload(); A2.log = []
assert A2.i['count'] == n + len(plan)
for j, (c, b_, _, _k) in enumerate(plan):
    o = A2.i['rows'] + rs * (n + j); A2.rows = {'x': o}; A2.nested('x', 0, [c]); A2.sptr('x', bi, b_)
A2.save(P)
B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
assert after[:n] == rows, 'old rows changed'
for j, (c, b_, _, _k) in enumerate(plan):
    r = after[n + j]; assert r[0] == [c] and r[bi] == b_ and all(v in (0, None, [], '', 0.0) for q, v in enumerate(r) if q not in (0, bi)), r
ids = [struct.unpack_from('<HH', B.K.data, B.i['rows'] + rs * r + 0x10)[0] for r in range(B.i['count'])]
print('written', len(plan), 'rows; old rows equal; index field ok', ids == list(range(B.i['count'])), 'template row', tmpl)
