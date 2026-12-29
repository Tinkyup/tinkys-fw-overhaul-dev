"""Boon menu: Growth Method stands with the mod's other boons (owner 2026-12-28: "i want all switches grouped together").
The menu lists Reward.bin 因果報酬 in table order. Kind 70 (3 rows, 10章以降) moves from after Increased Exp to just above No Level Cap (62),
so every boon and recruit switch of the pack is one block. Only the row positions change. Run after growth_method.py, which puts it after
Increased Exp. Idempotent. argv: Reward.bin (default: the pack's); backup bak_boonorder/ for the pack's file."""
import struct, sys, shutil
from pathlib import Path
R = '/home/claude'
sys.path[:0] = [R + '/' + p for p in ('', 'gd', 'work72', 'work33', 'p1rec')]
from isfile import IsFile
from isschema import Schema
from dump import cell, key
KIND, NEXT, PACK = 70, 62, range(33, 73)
def table(K):
    S = Schema(K); x, = [x for x in S.inst if x['name'] == '因果報酬']; return x, S.types[x['type']]
def look(b):
    """every row without its position: values, key, id"""
    K = IsFile(b); x, t = table(K); out = []
    for r in range(x['count']):
        o = x['rows'] + r * t['rs']; assert struct.unpack_from('<H', K.data, o + 16)[0] == r
        out.append((K.data[o + 0x38], key(K, o), struct.unpack_from('<H', K.data, o + 22)[0], tuple(str(cell(K, o, f)) for f in t['fields'])))
    others = [(y['name'], y['count']) for y in Schema(K).inst]
    return out, others
def move(b):
    K = IsFile(b); x, t = table(K); rs, base, n = t['rs'], x['rows'], x['count']; assert rs == 64
    kinds = [K.data[base + rs * r + 0x38] for r in range(n)]
    mine = [r for r in range(n) if kinds[r] == KIND]; rest = [r for r in range(n) if kinds[r] != KIND]; assert len(mine) == 3
    j = rest.index(kinds.index(NEXT)); order = rest[:j] + mine + rest[j:]
    if order == list(range(n)): return b
    at = {base + rs * r: base + rs * p for p, r in enumerate(order)}
    def new(a): return at[a - (a - base) % rs] + (a - base) % rs if base <= a < base + rs * n else a
    assert not any(v[0] == 'd' and base < v[1] < base + rs * n for v in K.ptr.values())      # nothing points into the middle of the rows
    data = bytes(K.data)
    for a, c in at.items(): K.data[c:c + rs] = data[a:a + rs]
    for p in range(n): struct.pack_into('<H', K.data, base + rs * p + 16, p)
    K.ptr = {new(a): v for a, v in K.ptr.items()}; K.slot_order = [new(a) for a in K.slot_order]
    K.labels = sorted([[new(a), l] for a, l in K.labels], key=lambda l: l[0])
    out = bytes(K.encode()); (v0, o0), (v1, o1) = look(b), look(out)
    assert o0 == o1 and v1 == [v0[r] for r in order]
    block = [r for r, v in enumerate(v1) if v[0] in PACK]; assert block == list(range(block[0], n)) and v1[block[0]][0] == KIND
    assert move(out) == out
    return out
if __name__ == '__main__':
    p = Path(sys.argv[1] if len(sys.argv) > 1 else R + '/out143/04007EF01F8AE000/Mods/romfs/GameData/Reward.bin')
    a = p.read_bytes(); b = move(a)
    if len(sys.argv) < 2 and a != b:
        k = Path(R + '/p1rec/bak_boonorder'); k.mkdir(exist_ok=True)
        if not (k / 'Reward.bin').exists(): shutil.copy2(p, k / 'Reward.bin')
    if a != b: p.write_bytes(b)
    print('Growth Method moved' if a != b else 'already in place', [v[0] for v in look(b)[0]])
