"""Skill tier groups, the way the game builds them (0x6FF85C, used by the unit skill set at 0x8535A0):
rows are read in table order; 習得優先 0 = no group and ends the run; a row with 習得優先 >= the previous row's joins the
previous row's group. On a unit only the highest tier of a group stays (equal tier: the first one stays).
Rows added at the end of the table had made groups out of unrelated neighbours (a personal skill followed by the
unit's Lv 20 / Lv 35 ability), so the Lv 35 ability pushed the personal skill off the unit.
Fix: (1) every family (rows sharing 名前 with 習得優先 > 0) is made contiguous and ascending, right after its lowest tier;
(2) a skill with no tiers gets 習得優先 0 (the game's own value for those) if the mod had raised it or added it;
(3) the pad row SID_[e]FW_zz_exclpad goes back to the last place (the class-ability code patch needs it to carry the
highest number).  Rows are moved whole (bytes, pointer slots, label); the row number at +0x10 follows the new place."""
import sys, struct, collections
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/p1rec')
from sk import SK
sys.path.insert(0, '/home/claude/p1rec')
from skill_family import famkey
import tier_groups as T
G = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P = G + 'Skill.bin'
S = SK(P); V = SK('/home/claude/gd/x/GameData/Skill.bin')
PAD = 'SID_[e]FW_zz_exclpad'
names = list(S.rows)
def dump(S): return {k: [S.get(k, j) for j in range(len(S.F))] for k in S.rows}
before = dump(S)
vprio = {k: V.get(k, 12) for k in V.rows}
touched = lambda k: k not in vprio or vprio[k] != S.get(k, 12)
fam = collections.defaultdict(list)
for k in names:
    if S.get(k, 12) > 0: fam[famkey(S, k)].append(k)
order = list(names); zero = []
for nm, mem in fam.items():
    if not any(touched(k) for k in mem): continue                    # the game's own families stay as they are
    if len(mem) == 1:
        zero.append(mem[0]); continue
    core = {S.get(k, 12) for k in mem if not touched(k)}
    mem = [k for k in mem if not touched(k) or S.get(k, 12) not in core]   # a variant row that copies a game tier stays put
    if not any(touched(k) for k in mem): continue
    mem = sorted(mem, key=lambda k: (S.get(k, 12), order.index(k)))
    ps = [S.get(k, 12) for k in mem]; assert len(set(ps)) == len(ps), (nm, mem, ps)
    for k in mem[1:]: order.remove(k)
    at = order.index(mem[0]) + 1; order[at:at] = mem[1:]
order.remove(PAD); order.append(PAD)
for k in zero: S.num(k, 12, 0)
# ---- move rows
K = S.K; rs = S.t['rs']; base = S.i['rows']; n = S.i['count']; assert sorted(order) == sorted(names) and len(order) == n
old = {k: S.rows[k] for k in names}
blob = {k: bytes(K.data[old[k]:old[k] + rs]) for k in names}
slots = collections.defaultdict(dict)
for t in [t for t in K.ptr if base <= t < base + rs * n]:
    r = (t - base) // rs; slots[names[r]][t - old[names[r]]] = K.ptr.pop(t)
mapslot = {}
for j, k in enumerate(order):
    na = base + rs * j; K.data[na:na + rs] = blob[k]; struct.pack_into('<H', K.data, na + 0x10, j)
    for off, v in slots[k].items(): K.ptr[na + off] = v; mapslot[old[k] + off] = na + off
K.slot_order = [mapslot.get(t, t) for t in K.slot_order]
newaddr = {old[k]: base + rs * j for j, k in enumerate(order)}
for l in K.labels:
    if l[0] in newaddr and base <= l[0] < base + rs * n: l[0] = newaddr[l[0]]
K.labels.sort(key=lambda l: l[0])
open(P, 'wb').write(K.encode())
# ---- checks
S2 = SK(P); after = dump(S2)
assert list(S2.rows) == order
diff = [(k, S2.F[j][0]) for k in before for j in range(len(S2.F)) if before[k][j] != after[k][j]]
assert all(f == '習得優先' and k in zero for k, f in diff) and len(diff) == len(zero), diff[:10]
raw = open(P, 'rb').read(); s_, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
assert all(struct.unpack_from('<H', S2.K.data, S2.i['rows'] + rs * r + 0x10)[0] == r for r in range(n))
vg = {tuple(g) for g in T.groups(V)}
bad = [g for g in T.groups(S2) if tuple(g) not in vg and (len({famkey(S2, k) for k in g}) > 1 or [S2.get(k, 12) for k in g] != sorted(set(S2.get(k, 12) for k in g)))]
print('rows', n, 'moved', sum(1 for j, k in enumerate(order) if names[j] != k), 'set to 0:', [k[4:] for k in zero])
print('groups', len(T.groups(S2)), 'still mixed:', [[(k[4:], S2.get(k, 12)) for k in g] for g in bad])
print('pad at', order.index(PAD), 'of', n)
import subprocess; print(subprocess.run([sys.executable, '/home/claude/p1rec/skill_number_fix.py', P], capture_output=True, text=True).stdout)
