"""Variable.bin is divided into sections by labels on rows (ゲーム, 環境設定, デバッグ, 限定, 共有, 実績, 中継, 状況, 日時, MS限定).
Rows appended at the end land in the last section, MS限定, which the game does not keep in the save: the added
fast-travel variables (Maria, Gilchris, Lechner, Baozi, Dyan, Orpheus) fell back to OFF, so those people left the
People tab and their names went back to 'not met'. Here every ファストトラベル_ row that sits after the last one of the
game's own block is moved right behind that block (section 限定). Rows move whole; section labels stay on their rows."""
import sys, struct, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'
K = IsFile(open(P, 'rb').read()); S = Schema(K); i = S.inst[0]; t = S.types[i['type']]; rs = t['rs']; n = i['count']; base = i['rows']; F = t['fields']
rows = lambda K: [[cell(K, base + rs * r, f) for f in F] for r in range(n)]
before = rows(K); names = [r[0] for r in before]
sec = sorted(((l - base) // rs, nm) for l, nm in K.labels if base <= l < base + rs * n and (l - base) % rs == 0)
def section(r): return [nm for s, nm in sec if s <= r][-1]
PREFIX = sys.argv[2] if len(sys.argv) > 2 else 'ファストトラベル_'
ft = [r for r, x in enumerate(names) if x and x.startswith(PREFIX)]
if len(sys.argv) > 3: block_end = names.index(sys.argv[3]); home = section(block_end)
else: home = section(ft[0]); block_end = max(r for r in ft if section(r) == home)
stray = [r for r in ft if section(r) != home]
print('section of the game block:', home, '| last row', block_end, '| stray rows', [(r, names[r], section(r)) for r in stray])
if not stray: sys.exit()
order = [r for r in range(n) if r not in stray]; at = order.index(block_end) + 1; order[at:at] = stray
old = [base + rs * r for r in range(n)]
blob = [bytes(K.data[o:o + rs]) for o in old]
slots = collections.defaultdict(dict)
for s_ in [s_ for s_ in K.ptr if base <= s_ < base + rs * n]: slots[(s_ - base) // rs][(s_ - base) % rs] = K.ptr.pop(s_)
mapslot = {}; newaddr = {}
for j, r in enumerate(order):
    na = base + rs * j; K.data[na:na + rs] = blob[r]; struct.pack_into('<H', K.data, na + 0x10, j); newaddr[old[r]] = na
    for off, v in slots[r].items(): K.ptr[na + off] = v; mapslot[old[r] + off] = na + off
K.slot_order = [mapslot.get(s_, s_) for s_ in K.slot_order]
for l in K.labels:
    if l[0] in newaddr: l[0] = newaddr[l[0]]
K.labels.sort(key=lambda l: l[0])
open(P, 'wb').write(K.encode())
K2 = IsFile(open(P, 'rb').read()); after = rows(K2)
assert after == [before[r] for r in order]
sec2 = sorted(((l - base) // rs, nm) for l, nm in K2.labels if base <= l < base + rs * n and (l - base) % rs == 0)
assert [nm for _, nm in sec2] == [nm for _, nm in sec] and all(before[a][0] == after[b][0] for (a, _), (b, _) in zip(sec, sec2))
raw = open(P, 'rb').read(); s0, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
def section2(r): return [nm for s, nm in sec2 if s <= r][-1]
print('now:', [(r, x, section2(r)) for r, x in enumerate(a[0] for a in after) if x and x.startswith(PREFIX) and r > block_end], sec2)
