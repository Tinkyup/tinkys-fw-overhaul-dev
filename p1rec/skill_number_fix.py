"""The game's skill number is the row's own number (header +0x16), not its place in the file: bit sets (a person's
exclusion set, a class's skill set) and the tier-group walk (0x6FF85C) all go by it. skill_tiers_fix.py only arranged the
file order, so (1) class abilities numbered above the pad row could not be taken off on reclass, (2) + tiers were not
next to their base by number. Here every mod-added row is renumbered 3006.. in file order (families contiguous,
ascending; the pad row last = highest). The game's own rows keep their numbers. + tiers the mod adds to the game's own
families (they sit inside the game's block in the file) are numbered between two rows that have no tier, so they
cannot chain into a neighbour's group."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
from sk import SK
sys.path.insert(0, '/home/claude/p1rec')
from skill_family import famkey
P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'
S = SK(P); V = SK('/home/claude/gd/x/GameData/Skill.bin'); PAD = 'SID_[e]FW_zz_exclpad'
order = [k for k in S.rows if k]; vset = {k for k in V.rows if k}; assert order[-1] == PAD
num = lambda T, k: struct.unpack_from('<H', T.K.data, T.o(k) + 0x16)[0]
VMAX = max(num(V, k) for k in vset)
pr = {k: S.get(k, 12) for k in order}
lastv = max(i for i, k in enumerate(order) if k in vset)
tail = [k for i, k in enumerate(order) if i > lastv]; assert all(k not in vset for k in tail)
segs = []; cur = []
for i, k in enumerate(order[:lastv]):
    if k not in vset: cur.append(k)
    elif cur: segs.append(cur); cur = []
if cur: segs.append(cur)
# families that mix the game's rows and mod rows (a + tier added to one of the game's skills): the whole family moves
fam_all = {}
for k in order:
    if pr[k]: fam_all.setdefault(famkey(S, k), []).append(k)
MOVE_V = set(); segs = []
inside = {k for sg_ in segs for k in sg_} if False else {k for i, k in enumerate(order[:lastv]) if k not in vset}
for nm, ks in fam_all.items():
    if any(k in inside for k in ks):
        ks2 = sorted(ks, key=lambda k: pr[k]); assert len({pr[k] for k in ks2}) == len(ks2), (nm, [(k, pr[k]) for k in ks2])
        segs.append(ks2); MOVE_V |= {k for k in ks2 if k in vset}
left = inside - {k for sg_ in segs for k in sg_}
for k in sorted(left, key=order.index): segs.append([k])          # mod rows in the block with no tier (hidden helpers)
seq = [k for k in tail[:-1] if not any(k in sg_ for sg_ in segs)]; used = set()
for sg in segs:
    j = next(j for j in range(len(seq) - 1) if pr[seq[j]] == 0 and pr[seq[j + 1]] == 0 and seq[j] not in used and seq[j + 1] not in used and seq[j] in tail and seq[j + 1] in tail)
    used |= {seq[j], seq[j + 1]}; seq[j + 1:j + 1] = sg
seq.append(PAD); assert sorted(seq) == sorted([k for k in order if k not in vset] + list(MOVE_V)), (len(seq), len(MOVE_V))
new = {k: VMAX + 1 + n for n, k in enumerate(seq)}
# 12-bit cap (the game reads skill numbers & 0xFFF): when the mod range would pass 4095, hidden helper rows (習得優先 0,
# no tier, not a class-ability row = 表示 bit 15 clear) move from the top of the mod range into numbers the game's rows left
# free when their family moved up (MOVE_V). A 習得優先 0 row cannot join a tier group, only end one: it is taken out of
# seq only where its two neighbours cannot chain, and put only at a free number no chain crosses. Nothing moves when it fits.
def chain(a, b): return a is not None and b is not None and pr[a] > 0 and pr[b] > 0 and pr[a] <= pr[b]
def reloc(over):
    out = {}; occ = {num(V, x): x for x in vset if x not in MOVE_V}
    free = sorted(set(num(V, x) for x in MOVE_V) - set(occ))
    for i in range(len(seq) - 2, 0, -1):
        if len(out) >= over: break
        x = seq[i]
        if pr[x] or S.get(x, 140) & 0x8000 or chain(seq[i - 1], seq[i + 1]): continue
        for f in free:
            lo = max([n for n in occ if n < f], default=None); hi = min([n for n in occ if n > f], default=None)
            if not chain(occ.get(lo), occ.get(hi)): break
        else: return out   # no free number left: the rest goes above 4095 (skill_limit_code.py: 15-bit numbers)
        free.remove(f); occ[f] = x; out[x] = f; del seq[i]
    return out
over = max(new.values()) - 4095; RELOC = reloc(over) if over > 0 else {}
if RELOC: new = {k: VMAX + 1 + n for n, k in enumerate(seq)}; new.update(RELOC)
assert max(new.values()) < 32768   # was 4096 before skill_limit_code.py (2026-12-07)
before = {k: [S.get(k, j) for j in range(len(S.F))] for k in order}
for k, v in new.items(): struct.pack_into('<H', S.K.data, S.o(k) + 0x16, v)
S.save(P); S = SK(P)
assert all([S.get(k, j) for j in range(len(S.F))] == before[k] for k in order)
ids = {k: num(S, k) for k in order}; assert len(set(ids.values())) == len(ids) and ids[PAD] == max(ids.values())
byn = sorted(order, key=lambda k: ids[k])
def groups(keys):
    out = []; prev = 0xff; cur = None
    for k in keys:
        p = pr[k]
        if p == 0: prev = 0xff; cur = None; continue
        if cur is not None and prev <= p: cur.append(k)
        else: cur = [k]; out.append(cur)
        prev = p
    return out
vg = {tuple(g) for g in groups([k for k in V.rows if k])} if False else None
Vp = {k: V.get(k, 12) for k in V.rows if k}
def vgroups():
    out = []; prev = 0xff; cur = None
    for k in [k for k in V.rows if k]:
        p = Vp[k]
        if p == 0: prev = 0xff; cur = None; continue
        if cur is not None and prev <= p: cur.append(k)
        else: cur = [k]; out.append(cur)
        prev = p
    return {tuple(g) for g in out}
vg = vgroups(); G = groups(byn)
mixed = [g for g in G if len({famkey(S, k) for k in g}) > 1 and tuple(g) not in vg and not any(set(g) <= set(x) or set(x) <= set(g) for x in vg)]
fam = {}
for k in order:
    if k not in vset and pr[k]: fam.setdefault(famkey(S, k), []).append(k)
split = [(n, ks) for n, ks in fam.items() if len(ks) > 1 and not any(set(ks) <= set(g) for g in G)]
assert all(ids[k] == num(V, k) for k in order if k in vset and k not in MOVE_V)
# the game's rows that stayed: their groups must be what they are in the game (apart from the moved members)
stay = [k for k in byn if k in vset and k not in MOVE_V]
gs = {tuple(g) for g in groups(stay)}; gv = {tuple(k for k in g if k not in MOVE_V) for g in vg}; gv = {g for g in gv if g}
newmix = [g for g in gs - gv if len({famkey(S, k) for k in g}) > 1]
print('game rows moved with their family:', sorted(k[4:] for k in MOVE_V)); print('new chains among the game rows left behind:', [[(k[4:], pr[k]) for k in g] for g in newmix])
print('renumbered', len(new), 'rows:', VMAX + 1, '..', max(new.values()), '| helpers in freed game numbers', len(RELOC), '| segments placed', len(segs), '| pad', ids[PAD])
print('groups by number', len(G), '| groups mixing different skills:', [[(k[4:], pr[k]) for k in g] for g in mixed])
print('mod families split over several groups:', [(n, [(k[4:], pr[k], ids[k]) for k in ks]) for n, ks in split][:12], len(split))
