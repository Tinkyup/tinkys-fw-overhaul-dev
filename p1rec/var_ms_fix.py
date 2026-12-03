"""(var_ms_fix.py, owner 2026-12-02: Solel / Lyrah showed but were not recruitable.) The three mod rows FW_周回,
FW_オルフェウス電子, FW_非周回 sat at the end of section MS限定 with numbers 2754-2756, above every game row (the same
state that broke the added fast-travel rows at a talk, see var_id_fix). Moved behind MS限定_第一部_初期クラン_ハルヴィン
(2744), numbers 2745-2747 (unused; next game row 2751), still in section MS限定. Based on var_id_fix.py:
Variable.bin rows carry their own number in the row header (+0x16), rising with file order and with gaps (the game's
rows end at 2753). The mod's added rows had numbers 2754+, above every game row, although they sit in section 限定.
Here each block of added rows is moved behind a game row that is followed by enough unused numbers, and gets those
numbers, so file order, section and number agree: usage none (fixed plan below)."""
import sys, struct, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'
VAN = '/home/claude/gd/x/GameData/Variable.bin'
def load(p):
    K = IsFile(open(p, 'rb').read()); S = Schema(K); i = S.inst[0]; t = S.types[i['type']]; return K, i, t
KV, iv, tv = load(VAN); vn = {cell(KV, iv['rows'] + tv['rs'] * r, tv['fields'][0]) for r in range(iv['count'])}
vmax = max(struct.unpack_from('<H', KV.data, iv['rows'] + tv['rs'] * r + 0x16)[0] for r in range(iv['count']))
K, i, t = load(P); rs = t['rs']; n = i['count']; base = i['rows']; F = t['fields']
rows = lambda K: [[cell(K, base + rs * r, f) for f in F] for r in range(n)]
before = rows(K); names = [r[0] for r in before]
num = lambda K, r: struct.unpack_from('<H', K.data, base + rs * r + 0x16)[0]
PLAN = [('MS限定_第一部_初期クラン_ハルヴィン', 'FW_')]
added = [r for r in range(n) if names[r] not in vn and names[r].startswith('FW_')]
assert [names[r] for r in added] == ['FW_周回', 'FW_オルフェウス電子', 'FW_非周回'], [names[r] for r in added]
order = [r for r in range(n) if r not in added]; newnum = {}
for anchor, pre in PLAN:
    blk = [r for r in added if names[r].startswith(pre)]; a = names.index(anchor); at = order.index(a) + 1; nxt = order[at]
    free = num(K, nxt) - num(K, a) - 1; assert names[nxt] in vn and free >= len(blk), (anchor, free, len(blk))
    for k, r in enumerate(blk): newnum[r] = num(K, a) + 1 + k
    order[at:at] = blk
sec = sorted(((l - base) // rs, nm) for l, nm in K.labels if base <= l < base + rs * n and (l - base) % rs == 0)
old = [base + rs * r for r in range(n)]; blob = [bytes(K.data[o:o + rs]) for o in old]
slots = collections.defaultdict(dict)
for s_ in [s_ for s_ in K.ptr if base <= s_ < base + rs * n]: slots[(s_ - base) // rs][(s_ - base) % rs] = K.ptr.pop(s_)
mapslot = {}; newaddr = {}
for j, r in enumerate(order):
    na = base + rs * j; K.data[na:na + rs] = blob[r]; struct.pack_into('<H', K.data, na + 0x10, j); newaddr[old[r]] = na
    if r in newnum: struct.pack_into('<H', K.data, na + 0x16, newnum[r])
    for off, v in slots[r].items(): K.ptr[na + off] = v; mapslot[old[r] + off] = na + off
K.slot_order = [mapslot.get(s_, s_) for s_ in K.slot_order]
for l in K.labels:
    if l[0] in newaddr: l[0] = newaddr[l[0]]
K.labels.sort(key=lambda l: l[0])
open(P, 'wb').write(K.encode())
K2, i2, t2 = load(P); after = rows(K2)
assert after == [before[r] for r in order]
nums = [num(K2, r) for r in range(n)]
assert nums == sorted(nums) and len(set(nums)) == n and max(nums) == vmax, (max(nums), vmax)
sec2 = sorted(((l - base) // rs, nm) for l, nm in K2.labels if base <= l < base + rs * n and (l - base) % rs == 0)
def section(r): return [nm for s, nm in sec2 if s <= r][-1]
# game rows: same order, same numbers, same section as in the game's file
gv = [(cell(KV, iv['rows'] + tv['rs'] * r, tv['fields'][0]), struct.unpack_from('<H', KV.data, iv['rows'] + tv['rs'] * r + 0x16)[0]) for r in range(iv['count'])]
gm = [(after[r][0], nums[r]) for r in range(n) if after[r][0] in vn]
assert gv == gm
print('sections', sec2)
for r in range(n):
    if after[r][0] not in vn: print(r, section(r), nums[r], after[r][0])
