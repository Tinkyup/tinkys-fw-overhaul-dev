"""Owner 2026-12-04: enemy growths tiered 400 / 450 / 500 "depending on the size and rank" (chosen: rank + monster size;
Balor's dragon 500, Underworld Pillar 400); named enemies with their own growth rates +10 on each stat ("flat +10%"), not
for characters the player uses ("don't duplicate this if I am using a non-player character in vanilla, like maria and
lyrah"); with Original Difficulty ON enemies use the base game's values (owner's choice "Mod values only").
Job.bin (enemy generic growth, fields 56-63 HP..Res, used when a person has no growth of its own for that stat:
0x6D77C0 / 0x6D6EB0, CHANGES "Enemy growth"):
  - tier T: classes with rank (+0x31) 1-2 -> 400, 3 -> 450, 4-5 -> 500; rank 0 (monsters) by move type (+0x30):
    small (1 foot, 5, 7, 12 wolves, 13 small Titanis) 400, flyers (8) 450, large (10, 14, 15, 16) 500;
    JID_バロール竜 500, JID_冥界の柱 400. The current spread (mod values, totals 350 / 450 / 340) is scaled to T
    (largest remainder, exact total). Cha (field 64) unchanged.
  - the base game's HP..Res generic growths (gd/x Job.bin; JID_FW_マーズ竜 = JID_マーズ竜's) packed for the Original
    Difficulty hook: value/5 in 4 bits each (all base values are multiples of 5 in 0..65, asserted), stat i in bits 4i..4i+3;
    low 16 bits -> field 65 (視界 generic growth, +0x174), high 16 bits -> field 76 (視界 class growth, +0x18A). Both
    cells are 0 in every class (vanilla and mod) and the game never asks for growth index 9 (sight): level-up loops use
    0..8, the status screen asks 0..8 / 10 / 11 (table 0x1C1A1A8, 0x18C3150). Checked 2026-12-04.
Person.bin (own growth, fields 87-95 HP..Cha): +10 on each stat whose own growth is non-zero (a zero stat uses the class
  growth instead, so it is left at 0), and field 96 (視界 own growth, +0x22E, same never-read index 9) = 10 as the marker
  the Original Difficulty hook subtracts. Who: persons without the roster flag (フラグ bit 0) that have an own growth and
  appear on an enemy side - Dispos 軍 1 (mod maps over the base game's), Gmap.bin 勢力 メンバー, CmdBtl member groups
  *_E / *_B (enemy side; B side holds the enemy copies, CHANGES "command battles") - or are world-map enemies by ID
  (PID_EN_*, PID_GM_*), and never on the player side: Dispos 軍 0 (includes guests), CmdBtl *_P / *_A groups and
  進撃固定. Left out: roster characters (the playable Maria / Lyrah / Solel rows are roster rows), test rows (テスト),
  PID_DN_* (not referenced by any table checked here; side unknown), anything only placed on other sides (軍 2 / 3), and
  rows whose own growth is not a full sheet (fewer than 8 of HP..Res set): generic monsters and soldiers with one or a few
  per-stat overrides (PID_EN_* / PID_GM_* encounter monsters, PID_SL_01 wolves, skeleton soldiers, the low-HP priest); their
  other stats already use the tiered class growth. 替 stand-ins of named characters (full sheets copied from them) count.
In place, idempotent (recomputed from the first-run backups p1rec/bak_enemytiers/Job.bin, Person.bin); writes
p1rec/bak_enemytiers/buffed.json (the person list) and checks every other cell against the backups."""
import sys, os, shutil, json, glob, struct, collections
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'
BK = '/home/claude/p1rec/bak_enemytiers/'; os.makedirs(BK, exist_ok=True)
for f in ('Job.bin', 'Person.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
J0 = SK(BK + 'Job.bin'); JV = SK(V + 'Job.bin'); J = SK(BK + 'Job.bin')
assert [J0.F[56 + i][0] for i in range(11)] == ['HP', '力', '魔力', '技', '速さ', '幸運', '守備', '魔防', '魅力', '視界', '移動']
assert J0.F[65][3] == 0x174 and J0.F[76][3] == 0x18a and J0.F[3][0] == 'ランク' and J0.F[2][0] == '移動タイプ'
SMALL, FLY, LARGE = {1, 5, 7, 12, 13}, {8}, {10, 14, 15, 16}
SPECIAL = {'JID_バロール竜': 500, 'JID_冥界の柱': 400}
def tier(k):
    if k in SPECIAL: return SPECIAL[k]
    r, mv = J0.get(k, 3), J0.get(k, 2)
    if r in (1, 2): return 400
    if r == 3: return 450
    if r in (4, 5): return 500
    assert r == 0, (k, r)
    if mv in SMALL: return 400
    if mv in FLY: return 450
    assert mv in LARGE, (k, mv); return 500
def scale(vals, T):
    s = sum(vals); raw = [v * T / s for v in vals]; out = [int(x) for x in raw]
    for i in sorted(range(len(vals)), key=lambda i: -(raw[i] - out[i]))[:T - sum(out)]: out[i] += 1
    assert sum(out) == T; return out
tiers = collections.Counter(); jobs = []
for k in J0.rows:
    if not isinstance(k, str): continue
    cur = [J0.get(k, 56 + i) for i in range(8)]
    if sum(cur) == 0: continue
    assert J0.get(k, 65) == 0 and J0.get(k, 76) == 0, k
    T = tier(k); new = scale(cur, T); tiers[T] += 1
    for i in range(8): J.num(k, 56 + i, new[i])
    src = 'JID_マーズ竜' if k == 'JID_FW_マーズ竜' else k
    van = [JV.get(src, 56 + i) for i in range(8)]
    assert all(v % 5 == 0 and 0 <= v <= 75 for v in van), (k, van)
    pk = sum((v // 5) << (4 * i) for i, v in enumerate(van))
    lo, hi = pk & 0xffff, pk >> 16
    J.num(k, 65, lo - 0x10000 if lo >= 0x8000 else lo); J.num(k, 76, hi - 0x10000 if hi >= 0x8000 else hi)
    jobs.append((k, T, cur, new, van))
J.save(G + 'Job.bin')
# ---- who gets +10
def groups(path):
    K = IsFile(open(path, 'rb').read()); Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; rs = t['rs']; out = []
    for lo, nm in K.labels:
        try: c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; slot = K.target(lo + 0x20)
        except Exception: continue
        if not slot or slot[0] != 'd': continue
        for k in range(c):
            o = slot[1] + rs * k; d = {}
            for f in t['fields']:
                if f[0] in ('個人', '軍'):
                    d[f[0]] = cell(K, o, f)
            out.append(d)
    return out
side = collections.defaultdict(set)
files = {os.path.basename(f): f for f in glob.glob(V + 'Dispos/*.bin')}
files.update({os.path.basename(f): f for f in glob.glob(G + 'Dispos/*.bin')})
for n, f in sorted(files.items()):
    for d in groups(f):
        p = d.get('個人')
        if isinstance(p, str) and p: side[p].add('m%d' % (d.get('軍') or 0))
K = IsFile(open(G + 'Gmap.bin' if os.path.exists(G + 'Gmap.bin') else V + 'Gmap.bin', 'rb').read()); Sc = Schema(K)
for ins in Sc.inst:
    t = Sc.types[ins['type']]; fd = {f[0]: f for f in t['fields']}
    if 'メンバー' not in fd: continue
    for r in range(ins['count']):
        for p in (cell(K, ins['rows'] + t['rs'] * r, fd['メンバー']) or []):
            if isinstance(p, str): side[p].add('gmap')
CB = G + 'CmdBtl.bin' if os.path.exists(G + 'CmdBtl.bin') else V + 'CmdBtl.bin'
K = IsFile(open(CB, 'rb').read()); Sc = Schema(K); T = {i['name']: Sc.types[i['type']] for i in Sc.inst}
tm, ts = T['パーティメンバー'], T['パーティ設定']; fm = {f[0]: f for f in tm['fields']}; fs = {f[0]: f for f in ts['fields']}
for lo, nm in K.labels:
    nm = nm if isinstance(nm, str) else K.pstr(nm)
    c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; tg = K.target(lo + 0x20)
    if not tg or tg[0] != 'd': continue
    if nm.startswith('Member'):
        suf = nm.rsplit('_', 1)[-1]; tag = {'E': 'cE', 'B': 'cB', 'P': 'cP', 'A': 'cA'}.get(suf, 'c?')
        for k in range(c):
            p = cell(K, tg[1] + tm['rs'] * k, fm['個人'])
            if isinstance(p, str): side[p].add(tag)
    else:
        if not (nm.startswith('BD') or nm.startswith('WD')): continue   # パーティ設定 labels (the フィールド sheet has others)
        for k in range(c):
            for p in (cell(K, tg[1] + ts['rs'] * k, fs['進撃固定']) or []):
                if isinstance(p, str): side[p].add('cP')
P0 = SK(BK + 'Person.bin'); P = SK(BK + 'Person.bin')
assert P0.F[3][0] == 'フラグ' and [P0.F[87 + i][0] for i in range(10)] == ['HP', '力', '魔力', '技', '速さ', '幸運', '守備', '魔防', '魅力', '視界']
assert P0.F[87][3] == 0x21c and P0.F[96][3] == 0x22e
ENEMY, PLAYER = {'m1', 'gmap', 'cE', 'cB'}, {'m0', 'cP', 'cA'}
buffed = []
for k in P0.rows:
    if not isinstance(k, str) or P0.get(k, 3) & 1 or 'テスト' in k: continue
    g = [P0.get(k, 87 + i) or 0 for i in range(9)]
    if sum(1 for x in g[:8] if x) < 8: continue   # partial sheets = generic per-stat overrides (monsters, skeletons), not characters
    s = side.get(k, set())
    if s & PLAYER: continue
    if not (s & ENEMY or k.startswith('PID_EN_') or k.startswith('PID_GM_')): continue
    assert (P0.get(k, 96) or 0) == 0, k
    for i in range(9):
        if g[i]: P.num(k, 87 + i, g[i] + 10)
    P.num(k, 96, 10); buffed.append(k)
P.save(G + 'Person.bin')
json.dump(buffed, open(BK + 'buffed.json', 'w'), ensure_ascii=False, indent=0)
# ---- checks against the backups
JA, JB = SK(BK + 'Job.bin'), SK(G + 'Job.bin'); assert list(JA.rows) == list(JB.rows)
jk = {j[0] for j in jobs}
for k in JA.rows:
    if k is None: continue
    for c in range(len(JA.F)):
        if k in jk and c in list(range(56, 64)) + [65, 76]: continue
        assert JA.get(k, c) == JB.get(k, c), (k, c)
for k, T_, cur, new, van in jobs:
    assert [JB.get(k, 56 + i) for i in range(8)] == new
    pk = (JB.get(k, 65) & 0xffff) | ((JB.get(k, 76) & 0xffff) << 16)
    assert [((pk >> (4 * i)) & 15) * 5 for i in range(8)] == van, k
PA, PB = SK(BK + 'Person.bin'), SK(G + 'Person.bin'); assert list(PA.rows) == list(PB.rows); bs = set(buffed)
for k in PA.rows:
    if k is None: continue
    for c in range(len(PA.F)):
        if k in bs and 87 <= c <= 96: continue
        assert PA.get(k, c) == PB.get(k, c), (k, c)
for k in bs:
    for i in range(9):
        a = PA.get(k, 87 + i) or 0; assert PB.get(k, 87 + i) == (a + 10 if a else a), (k, i)
    assert PB.get(k, 96) == 10
print('Job: %d classes tiered %s; Person: %d named enemies +10' % (len(jobs), dict(sorted(tiers.items())), len(buffed)))
for k, T_, cur, new, van in jobs[:0]: pass
