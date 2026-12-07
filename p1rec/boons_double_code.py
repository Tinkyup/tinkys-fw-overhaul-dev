"""Owner 2026-12-07: "in the boons it shows +40 because of double boon so pls fix". The "Boons Double Bonus" folder
(2026-11-26, no script then) doubles 値 (Reward 因果報酬 row +0x3A) at the menu's seven print sites and in the plain getter
0x9EC2E4 through 3-word stubs (ldrb ; lsl #1 ; b back). The Enemy Level Bonus row (kind 68 at row +0x38,
enemy_level_boon.py) is read from its レベル, never doubled, so its menu value must not be doubled either.
This script rewrites those 8 stubs: ldrb wX,[xR,#0x38] ; cmp wX,#68 ; ldrb wX,[xR,#0x3a] ; b.eq back ; lsl #1 ; b back
(for 0x9EC2E4, where wX is the base register, the kind goes to w16 - the getter returns at once; flags are not live after any of the 8 sites: checked, the next flag user is preceded by its own cmp / none before a call).
The apply-routine records (0x9EC758 / 0x9EC774 / 0x9EC78C / 0x9EC7B0 / 0x9EC7CC) stay as they are (kind 68 has no game effect;
fwsw.el_sub reads レベル). Folder IPS backup p1rec/bak_dblboon/folder.ips; own stub records p1rec/bak_dblboon/written.json.
Idempotent (rebuilds from the backup)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
FP = R + 'Boons Double Bonus/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_dblboon/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'folder.ips'): shutil.copy(FP, BK + 'folder.ips')
def load(b):
    R_ = {}; p = 5
    while b[p:p + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', b, p); p += 6; R_[a] = bytearray(b[p:p + n]); p += n
    return R_
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(FP, 'wb').write(bytes(o + b'EEOF'))
ORIG = load(open(BK + 'folder.ips', 'rb').read())
# sites: (hook, reg, base reg) - the original word is 'ldrb wX,[xR,#0x3a]', the backup's word is 'b <old stub>'
SITES = [(0x9ec2e4, 0, 0), (0x9ecae0, 2, 0), (0x1963ae4, 2, 22), (0x19645f0, 2, 24), (0x19647c8, 1, 8), (0x19647f8, 1, 23),
         (0x1964890, 2, 25), (0x1964964, 2, 24)]
RECS = {a: bytearray(v) for a, v in ORIG.items()}
sys.path.insert(0, '/home/claude/p1rec'); sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import md, mem, b
def dis(a, w): return next(md.disasm(w, a))
old_stubs = set()
for h, x, r in SITES:
    i = dis(h, bytes(mem[h:h + 4])); assert (i.mnemonic, i.op_str) == ('ldrb', 'w%d, [x%d, #0x3a]' % (x, r)), (hex(h), i.op_str)
    assert h + 0x100 in RECS and len(RECS[h + 0x100]) == 4, hex(h)
    t = int(dis(h, bytes(RECS[h + 0x100])).op_str[1:], 16)
    st = [dis(t + 4 * k, bytes(RECS[t + 4 * k + 0x100][:4]) if t + 4 * k + 0x100 in RECS else None) for k in range(3)]
    assert [(s.mnemonic, s.op_str) for s in st] == [('ldrb', 'w%d, [x%d, #0x3a]' % (x, r)), ('lsl', 'w%d, w%d, #1' % (x, x)),
                                                    ('b', '#%#x' % (h + 4))], (hex(h), st)
    for k in range(3): old_stubs.add(t + 4 * k + 0x100)
for o in old_stubs: RECS.pop(o)
for h, x, r in SITES: RECS.pop(h + 0x100)
wr(RECS)                                   # folder without the 8 sites, so gapasm.used() sees only the others
import importlib; importlib.reload(gapasm)
G = fwsw.make_gaps2(gapasm)(0x1900000, 0x1a00000)
items = []
for h, x, r in SITES:
    t = 'D%x' % h
    k_ = 16 if x == r else x               # 0x9EC2E4 (w0 from [x0]): kind into w16 (the getter returns at once, 0x9EC2E8-F4)
    items += [('L', t), 'ldrb w%d,[x%d,#0x38]' % (k_, r), 'cmp w%d,#68' % k_, 'ldrb w%d,[x%d,#0x3a]' % (x, r), 'b.eq {%so}' % t,
              'lsl w%d,w%d,#1' % (x, x), ('L', t + 'o'), 'b @%#x' % (h + 4)]
labels, code = G.assemble(items)
for h, x, r in SITES: code[h] = b(h, labels['D%x' % h], False)
new = {}
for a, w in code.items():
    o = a + 0x100; assert o not in RECS, hex(a); new[o] = bytearray(struct.pack('<I', w))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(BK + 'written.json', 'w'))
print('sites', len(SITES), 'words', len(new), 'records', len(RECS))
