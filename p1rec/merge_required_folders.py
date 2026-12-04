"""Owner 2026-12-04: three optional code folders become required -> merged into the base IPS (Mods/exefs), folders removed:
'Class Abilities Follow Class' (69 records, builder exefs/class_abil_patch.py), 'Keep Own Mount' (3, exefs/keep_mount.py /
p1rec/keep_mount.py), 'Dining Invite Anyone' (1). All records are 4-byte words.
Checked before merging (2026-12-04): no byte of them is patched by the base IPS or by any other folder in out143.
How it runs: if a folder exists (first run, or its builder was run again and recreated it), its IPS is copied to
p1rec/bak_reqmerge/<folder>.ips (the source from then on) and the folder is deleted. Then the records of all three copies
go into the base IPS in place: the script's own previous records (bak_reqmerge/written.json) are dropped first, every new
word is asserted not to touch a base record or another folder, then written. First-run base backup bak_reqmerge/base.ips.
Run after any script that rebuilds the base IPS from an older backup (CHANGES gives the order)."""
import os, sys, json, struct, shutil, glob
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000.ips'
BP = R + 'Mods/exefs/' + bid; BK = '/home/claude/p1rec/bak_reqmerge/'; os.makedirs(BK, exist_ok=True)
FOLDERS = ('Class Abilities Follow Class', 'Keep Own Mount', 'Dining Invite Anyone')
COUNT = {'Class Abilities Follow Class': 69, 'Keep Own Mount': 3, 'Dining Invite Anyone': 1}
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
def load(p):
    b = open(p, 'rb').read(); assert b[:5] == b'IPS32', p; r = {}; q = 5
    while b[q:q + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', b, q); q += 6; r[a] = bytearray(b[q:q + n]); q += n
    return r
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
for d in FOLDERS:
    src = R + d + '/exefs/' + bid
    if os.path.isdir(R + d):
        assert os.path.exists(src) and sorted(os.listdir(R + d)) == ['exefs'] and os.listdir(R + d + '/exefs') == [bid], d
        shutil.copy(src, BK + d + '.ips'); shutil.rmtree(R + d)
    assert os.path.exists(BK + d + '.ips'), ('no source for', d)
RECS = load(BP)
WR = BK + 'written.json'
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
base_bytes = {a + k for a, v in RECS.items() for k in range(len(v))}
other = {}
for p in glob.glob(R + '*/exefs/' + bid):
    d = p[len(R):].split('/')[0]
    if d == 'Mods': continue
    for a, v in load(p).items():
        for k in range(len(v)): other[a + k] = d
new = {}
for d in FOLDERS:
    r = load(BK + d + '.ips'); assert len(r) == COUNT[d], (d, len(r))
    for a, v in r.items():
        assert len(v) == 4, (d, hex(a))
        for k in range(4):
            assert a + k not in base_bytes, (d, 'base overlap', hex(a - 0x100))
            assert a + k not in other, (d, 'overlap with folder', other[a + k], hex(a - 0x100))
        assert a not in new, (d, 'two merged folders write', hex(a - 0x100))
        new[a] = v
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
chk = load(BP)
for d in FOLDERS:
    for a, v in load(BK + d + '.ips').items(): assert chk[a] == v, (d, hex(a))
print('merged into base IPS:', ', '.join('%s %d' % (d, COUNT[d]) for d in FOLDERS), '- words', len(new),
      '- folders left:', [d for d in FOLDERS if os.path.isdir(R + d)])
