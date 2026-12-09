"""Owner 2026-12-09, after the first in-game look at mount_cloth_code.py (capes stiff and floating, taken out): "can you reattempt it then?"
Step 1, smallest change, to be checked in game before anything else: only the game's own switch. 0xA67080 (reads one cloth group) sets group +0x83 = 1
when cloth_param2[2] > 0 (0xA67904); 0xA6B020 then also tests the group's joints against the mount's colliders (tbz w23,#0 at 0xA6B0D0) with the game's
own radius, friction and stiffness. Almost no outfit, hair or accessory has it. Hook 0xA6B80C (the call of 0xA67080) -> S: after the read, for a rider's model
(has a bone Jnt_?_Clav*), +0x83 = 1, except: groups the game keeps free of collision (+0x82 != 0), groups already set, and groups below a Jnt_?_Skir* /
Jnt_?_Apro* bone (skirts and aprons sit on the saddle). Nothing else: no radius, stiffness or position changes. On foot the mount's collider list is empty.
Keeps off ObeliskChamber's inline sites. Idempotent; mount_cloth_code.py must stay --off. Backup bak_mountlite/."""
import os, sys, json, struct, shutil, subprocess, re
BK = '/home/claude/p1rec/bak_mountlite/'; os.makedirs(BK, exist_ok=True); WR = BK + 'written.json'
BP = '/home/claude/out143/04007EF01F8AE000/Mods/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000.ips'
assert json.load(open('/home/claude/p1rec/bak_mountcloth/written.json')) == [], 'run mount_cloth_code.py --off first'
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr): return next((a for a, v in RECS.items() if a <= addr + 0x100 < a + len(v)), None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
if '--off' in sys.argv: json.dump([], open(WR, 'w')); print('mount cloth lite removed'); sys.exit(0)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
H1 = 0xa6b80c; chk(H1, 'bl #0xa67080'); chk(0xa67904, 'strb w8, [x20, #0x83]'); chk(0xa6b0d0, 'tbz w23, #0, #0xa6b148'); chk(0xa68c08, 'ldrb w2, [x20, #0x83]')
assert cover(H1) is None
w4 = lambda r, s: ['movz w%d,#%#x' % (r, struct.unpack('<H', s[:2])[0]), 'movk w%d,#%#x,lsl #16' % (r, struct.unpack('<H', s[2:])[0])]
items = [('L', 'S'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
    'mov x19,x0', 'mov x20,x1', 'mov x21,x2', 'mov x22,x3', 'ldr x23,[x4]', 'bl @0xa67080', 'mov x24,x0',
    'ldrb w8,[x19,#0x82]', 'cbnz w8,{out}', 'ldrb w8,[x19,#0x83]', 'cbnz w8,{out}',
    'ldr x9,[x20]', 'cbz x9,{out}', 'ldr x9,[x9,#8]', 'cbz x9,{out}', 'ldrh w8,[x20,#0x50]', 'mov x10,#1'] + w4(12, b'Clav') + [
    ('L', 'cl'), 'cmp w10,w8', 'b.hs {out}', 'add x11,x9,x10,lsl #4', 'ldr x11,[x11,#0x20]', 'ldr w11,[x11,#8]', 'add x10,x10,#1', 'cmp w11,w12', 'b.ne {cl}',
    'mov x9,#0',                 # x9 = bone index of the group's root
    ('L', 'gl'), 'add x9,x9,#1', 'ldrh w8,[x20,#0x50]', 'cmp w9,w8', 'b.hs {set}', 'str x9,[sp,#0x40]', 'add x10,x23,x9,lsl #4', 'ldp x0,x10,[x10]', 'cmp x10,x22', 'b.ne {gn}',
    'mov x1,x21', 'mov x2,x22', 'bl @0x1a42050', 'ldr x9,[sp,#0x40]', 'cbnz w0,{gl}', 'b {up0}', ('L', 'gn'), 'ldr x9,[sp,#0x40]', 'b {gl}',
    ('L', 'up0'), 'ldr x13,[x20]', 'ldr x13,[x13,#8]', 'ldr x10,[x20,#0x10]', 'ldrh w8,[x20,#0x50]', 'mov w14,#0x60'] + w4(12, b'Skir') + w4(15, b'Apro') + [
    ('L', 'up'), 'add x11,x13,x9,lsl #4', 'ldr x11,[x11,#0x20]', 'ldr w11,[x11,#8]', 'cmp w11,w12', 'b.eq {out}', 'cmp w11,w15', 'b.eq {out}',
    'madd x11,x9,x14,x10', 'ldrh w9,[x11,#0x2a]', 'cbz w9,{set}', 'cmp w9,w8', 'b.lo {up}',
    ('L', 'set'), 'mov w8,#1', 'strb w8,[x19,#0x83]',
    ('L', 'out'), 'mov x0,x24', 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret']
for lo in range(0x900000, 0x1900000, 0x100000):
    G = fwsw.make_gaps2(gapasm)(lo, lo + 0xff000)
    if sum(G.cap[g] - 1 for g in G.G) > len(items) + 10: break
L, code = G.assemble(items); code[H1] = b(H1, L['S'], True); new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
SITES = "/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/ObeliskChamber.sites"
if os.path.exists(SITES):
    s = [int(x, 16) - 0x7100000000 for x in re.findall(r'^inline (0x[0-9a-f]+)', open(SITES).read(), re.M)]
    hit = [hex(x) for x in s if any(cover(x + k) is not None for k in range(4))]; assert not hit, hit; print('ObeliskChamber inline sites clear:', len(s))
print('S', hex(L['S']), 'words', len(new))
r = subprocess.run([sys.executable, '/home/claude/p1rec/skill_limit_code.py', '--check'], capture_output=True, text=True); print(r.stdout[-200:].strip()); assert r.returncode == 0
