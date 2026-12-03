"""Owner 2026-12-03 ("Make FW_周回 saved"): a user's NG+ save showed the Dagsion vendor without its NG+ rows. The save set
(72 files) holds no variable of Variable.bin section MS限定 at all (0 of 447, game rows included), while 限定 / 状況 / 共有 /
日時 variables are there; FW_周回 sat in MS限定, so after every load it was 0 until the hub stub ran again, and the vendor's
restock (chapter change, 0x8B1DA0) and stock check (0x8A9F20) read 0. Section list 0x1FDBBF0 (index 9 = 状況, 16 = MS限定);
the variable store registers each section separately at 0x82F3E0.
This moves FW_周回 from MS限定 into section 状況 (where the saved 兵種_許可_最上 is), behind the game row
進行_容姿変化_同期_イシュマールがフードの姿 (number 1733), with the unused number 1734, so file order, section and number agree
(the rule var_id_fix.py / var_ms_fix.py follow). Every other row keeps its content, number and section. Code finds the
variable by name hash, so the hub stub (orpheus_roam_code.py), the shop rows and the hub rows are unaffected.
Backup p1rec/Variable.before_ngsaved.bin (first run). Idempotent (already in 状況 -> no change).
ORDER: re-run after any script that rewrites Variable.bin from an older backup (var_ms_fix.py, var_id_fix.py, ...)."""
import sys, struct, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'
import os, shutil
BK = '/home/claude/p1rec/Variable.before_ngsaved.bin'
if not os.path.exists(BK): shutil.copy(P, BK)
VAN = '/home/claude/gd/x/GameData/Variable.bin'
def load(p):
    K = IsFile(open(p, 'rb').read()); S = Schema(K); i = S.inst[0]; t = S.types[i['type']]; return K, i, t
KV, iv, tv = load(VAN); vn = {cell(KV, iv['rows'] + tv['rs'] * r, tv['fields'][0]) for r in range(iv['count'])}
vmax = max(struct.unpack_from('<H', KV.data, iv['rows'] + tv['rs'] * r + 0x16)[0] for r in range(iv['count']))
K, i, t = load(P); rs = t['rs']; n = i['count']; base = i['rows']; F = t['fields']
rows = lambda K: [[cell(K, base + rs * r, f) for f in F] for r in range(n)]
before = rows(K); names = [r[0] for r in before]
num = lambda K, r: struct.unpack_from('<H', K.data, base + rs * r + 0x16)[0]
ANCHOR, VNAME, SEC = '進行_容姿変化_同期_イシュマールがフードの姿', 'FW_周回', '状況'
def secs(K):
    return sorted(((l - base) // rs, K.pstr(nm) if not isinstance(nm, str) else nm) for l, nm in K.labels if base <= l < base + rs * n and (l - base) % rs == 0)
def section_of(K, r): return [nm for s_, nm in secs(K) if s_ <= r][-1]
v = names.index(VNAME); assert VNAME not in vn
if section_of(K, v) == SEC:
    print('already in', SEC, 'number', num(K, v)); sys.exit()
assert section_of(K, v) == 'MS限定', section_of(K, v)
a = names.index(ANCHOR); assert section_of(K, a) == SEC and names[a] in vn
assert num(K, a + 1) - num(K, a) >= 2 and section_of(K, a + 1) == SEC, (num(K, a), num(K, a + 1))
order = [r for r in range(n) if r != v]; order.insert(order.index(a) + 1, v); newnum = {v: num(K, a) + 1}
added = [v]
MAXNUM = max(num(K, r) for r in range(n))
sec = sorted(((l - base) // rs, nm) for l, nm in K.labels if base <= l < base + rs * n and (l - base) % rs == 0)
old = [base + rs * r for r in range(n)]; blob = [bytes(K.data[o:o + rs]) for o in old]
slots = collections.defaultdict(dict)
for s_ in [s_ for s_ in K.ptr if base <= s_ < base + rs * n]: slots[(s_ - base) // rs][(s_ - base) % rs] = K.ptr.pop(s_)
mapslot = {}; newaddr = {}
for j, r in enumerate(order):
    na = base + rs * j; K.data[na:na + rs] = blob[r]; struct.pack_into('<H', K.data, na + 0x10, j); newaddr[old[r]] = na
    if r in newnum: struct.pack_into('<H', K.data, na + 0x16, newnum[r])
    for off, pv in slots[r].items(): K.ptr[na + off] = pv; mapslot[old[r] + off] = na + off
K.slot_order = [mapslot.get(s_, s_) for s_ in K.slot_order]
for l in K.labels:
    if l[0] in newaddr: l[0] = newaddr[l[0]]
K.labels.sort(key=lambda l: l[0])
open(P, 'wb').write(K.encode())
K2, i2, t2 = load(P); after = rows(K2)
assert after == [before[r] for r in order]
nums = [num(K2, r) for r in range(n)]
assert nums == sorted(nums) and len(set(nums)) == n and max(nums) == MAXNUM, max(nums)
sec2 = sorted(((l - base) // rs, K2.pstr(nm) if not isinstance(nm, str) else nm) for l, nm in K2.labels if base <= l < base + rs * n and (l - base) % rs == 0)
def section(r): return [nm for s, nm in sec2 if s <= r][-1]
# game rows: same order, same numbers, same section as in the game's file
gv = [(cell(KV, iv['rows'] + tv['rs'] * r, tv['fields'][0]), struct.unpack_from('<H', KV.data, iv['rows'] + tv['rs'] * r + 0x16)[0]) for r in range(iv['count'])]
gm = [(after[r][0], nums[r]) for r in range(n) if after[r][0] in vn]
assert gv == gm
r2 = [after[r][0] for r in range(n)].index(VNAME)
assert section(r2) == SEC and nums[r2] == newnum[v], (section(r2), nums[r2])
print('moved', VNAME, 'to', section(r2), 'row', r2, 'number', nums[r2])
