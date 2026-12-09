"""Owner 2026-12-08: "fix ALL units with a cape, even like long hair and 系带s on ALL mount classes".
Read in code: 0xA67080(group, skeleton, name, len, &names) reads one cloth group; group +0x83 = collide with the mount (cloth_param2[2] > 0).
0xA6B020 (only called at 0xA68C10, x20 = group) tests a joint against the rider's colliders and, with the flag, the mount's (call at 0xA6B13C).
Almost no outfit, hair or accessory in the game's files has the flag. Code, both in place:
 0xA6B80C -> S: after the read, if the model is a rider's (has a bone Jnt_?_Clav*: no mount model has one; 10 bird / head models of riders lack it):
             +0x83 = 3, or 7 if a bone above the group is Jnt_?_Skir* / Jnt_?_Apro*. Groups the game keeps free of all collision (+0x82 = 1) get +0x82 = 2, +0x84 = 0: mount only.
 0xA6B13C -> T (joint against a mount collider): for these groups (+0x83 bit 1) radius >= 0.12 (skirts and aprons, bit 2: 0), friction >= 0.3, capsule; but the first joint below the
             fixed root as a point (its upper end cannot move, a capsule there makes skirts shake). Only for this one call.
             After a contact the joint may not end above its parent, nor the parent above its own (y clamp): the mount holds cloth up, it does not lift it.
 0xA6B0C4 -> O (joint against the rider's own colliders): skipped for +0x82 = 2, as in the game.
Owner 2026-12-09 "there is still clippings": skirts, aprons and the no-collision groups added, 0.08 -> 0.12, y clamp.
Owner 2026-12-09 "I want 0 clipping on idle at the very least": +0x83 is now 3 | capsule-all <<2 | radius index <<3 | stiffness index <<5
 (radius 0 / 0.06 / 0.12 / 0.2, stiffness game / 0.15 / 0.3 / 0.7). Default: skirts and aprons radius 0, the rest 0.12. Per outfit and group a table (TABLE, from the
 idle survey on all 20 mounts) gives other values: S hashes the skeleton's bone names and the group name (HASH below) and looks the key up.
Before that, 2026-12-09 "New cd133 still clipping": Dyan's cape (model with the bone CD_133_Body, group below Jnt_C_Mant*) gets +0x83 = 11: T also tests its first joint as a capsule, and
 0xA686D4 (fneg s0,s3; moved from 0xA686EC on 2026-12-09, an ObeliskChamber inline site) -> Q (0xA68640, s15 = the group's stiffness for this frame, x1 = colliders): with the mount's list filled, stiffness >= 0.15 (game 0.05). Other units: it lifts too much.
On foot the mount's collider list is empty, so nothing changes. Idempotent; run any time after the other code scripts. Backup bak_mountcloth/."""
import os, sys, json, struct, shutil, subprocess, pickle
TABLE = pickle.load(open('/home/claude/p1rec/mount_cloth_table.pkl', 'rb'))   # key -> +0x83 value
M32 = 0xffffffff
def HASH(names, tag):
    h = 0x811C9DC5
    for n in names:
        e = n.encode(); a = int.from_bytes(e[:4], 'little'); b_ = int.from_bytes(e[-4:], 'little'); h = (h * 33) & M32; h ^= a; h ^= ((b_ >> 7) | (b_ << 25)) & M32
    return ((h * 33) & M32) ^ int.from_bytes(tag.encode()[:4].ljust(4, b'\0'), 'little')
BK = '/home/claude/p1rec/bak_mountcloth/'; os.makedirs(BK, exist_ok=True); WR = BK + 'written.json'
BP = '/home/claude/out143/04007EF01F8AE000/Mods/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000.ips'
if not os.path.exists(BP): sys.exit('IPS not found ' + BP)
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
if "--off" in sys.argv:          # owner 2026-12-09, first in-game look (screenshots): capes stiff / floating over the mount -> code removed until reworked
    json.dump([], open(WR, "w")); print("mount cloth code removed:", len(RECS), "records left"); sys.exit(0)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
H1, H2, H3 = 0xa6b80c, 0xa6b13c, 0xa6b0c4; chk(H3, 'bl #0xa69e40'); chk(0xa68bf4, 'tbnz w8, #0, #0xa68c14'); chk(H1, 'bl #0xa67080'); chk(H2, 'bl #0xa69e40'); chk(0xa6b03c, 'stp x20, x19, [sp, #0x50]'); chk(0xa68c08, 'ldrb w2, [x20, #0x83]')
H4 = 0xa686d4; chk(H4, 'fneg s0, s3'); chk(0xa686d0, 'fcsel s15, s0, s1, ne'); chk(0xa686d8, 'fmov s1, w9')   # not 0xa686ec: an inline site of ObeliskChamber (main.sites), whose Set up then leaves out the whole IPS
for a in (H1, H2, H3, H4): assert cover(a) is None
w4 = lambda r, s: ['movz w%d,#%#x' % (r, struct.unpack('<H', s[:2])[0]), 'movk w%d,#%#x,lsl #16' % (r, struct.unpack('<H', s[2:])[0])]
f4 = lambda r, v: w4(r, struct.pack('<f', v))
items = [('L', 'S'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
    'stp x25,x26,[sp,#0x40]', 'mov x19,x0', 'mov x20,x1', 'mov x21,x2', 'mov x22,x3', 'ldr x23,[x4]', 'bl @0xa67080', 'mov x24,x0',
    'ldr x9,[x20]', 'cbz x9,{out}', 'ldr x9,[x9,#8]', 'cbz x9,{out}', 'ldrh w8,[x20,#0x50]', 'mov x10,#1'] + w4(12, b'Clav') + [
    ('L', 'cl'), 'cmp w10,w8', 'b.hs {out}', 'add x11,x9,x10,lsl #4', 'ldr x11,[x11,#0x20]', 'ldr w11,[x11,#8]', 'add x10,x10,#1', 'cmp w11,w12', 'b.ne {cl}',
    'mov w8,#3', 'strb w8,[x19,#0x83]', 'ldrb w8,[x19,#0x82]', 'cbz w8,{sk}', 'mov w8,#2', 'strb w8,[x19,#0x82]', 'strb wzr,[x19,#0x84]',
    ('L', 'sk'), 'mov w26,#19', 'mov x25,#0',
    ('L', 'gl'), 'add x25,x25,#1', 'ldrh w8,[x20,#0x50]', 'cmp w25,w8', 'b.hs {hash}', 'add x9,x23,x25,lsl #4', 'ldp x0,x9,[x9]', 'cmp x9,x22', 'b.ne {gl}',
    'mov x1,x21', 'mov x2,x22', 'bl @0x1a42050', 'cbnz w0,{gl}',
    'ldr x9,[x20]', 'ldr x9,[x9,#8]', 'ldr x10,[x20,#0x10]', 'ldrh w8,[x20,#0x50]', 'mov w13,#0x60'] + w4(12, b'Skir') + w4(14, b'Apro') + [
    ('L', 'up'), 'add x11,x9,x25,lsl #4', 'ldr x11,[x11,#0x20]', 'ldr w11,[x11,#8]', 'cmp w11,w12', 'b.eq {set}', 'cmp w11,w14', 'b.eq {set}',
    'madd x11,x25,x13,x10', 'ldrh w25,[x11,#0x2a]', 'cbz w25,{hash}', 'cmp w25,w8', 'b.lo {up}', 'b {hash}',
    ('L', 'set'), 'mov w26,#3',
    ('L', 'hash'), 'ldr x9,[x20]', 'ldr x9,[x9,#8]', 'ldrh w8,[x20,#0x50]', 'mov x10,#0'] + w4(15, struct.pack('<I', 0x811C9DC5)) + [
    ('L', 'hl'), 'cmp w10,w8', 'b.hs {hg}', 'add x11,x9,x10,lsl #4', 'ldr x11,[x11,#0x20]', 'ldrh w12,[x11]', 'ldur w13,[x11,#2]', 'add x12,x11,x12', 'ldur w14,[x12,#-2]',
    'add w15,w15,w15,lsl #5', 'eor w15,w15,w13', 'eor w15,w15,w14,ror #7', 'add x10,x10,#1', 'b {hl}',
    ('L', 'hg'), 'ldr w11,[x21]', 'cmp x22,#4', 'b.hs {hm}', 'lsl w12,w22,#3', 'mov w13,#1', 'lsl w13,w13,w12', 'sub w13,w13,#1', 'and w11,w11,w13',
    ('L', 'hm'), 'add w15,w15,w15,lsl #5', 'eor w15,w15,w11', 'b @TABLE0',
    ('L', 'hd'), 'strb w26,[x19,#0x83]',
    ('L', 'out'), 'mov x0,x24', 'ldp x25,x26,[sp,#0x40]', 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret',
    # T: x0 collider, x1 joint, s0 scale; [sp,#0x50] = the group (x20 of 0xA68640, saved by 0xA6B020)
    ('L', 'T'), 'ldr x9,[sp,#0x50]', 'ldrb w13,[x9,#0x83]', 'lsr w9,w13,#1', 'cbz w9,{tn}',
    'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'ldr w9,[x1,#0x68]', 'ldr w10,[x1,#0x78]', 'ldrb w11,[x1,#0x98]', 'str x1,[sp,#0x10]', 'stp w9,w10,[sp,#0x18]', 'str w11,[sp,#0x20]',
    'ldr x12,[x1,#0x40]', 'str x12,[sp,#0x28]', 'ldr w12,[x1,#0x48]', 'str w12,[sp,#0x30]',
    'str wzr,[x1,#0x68]', 'ubfx w12,w13,#3,#2', 'cbz w12,{fr}', 'cmp w12,#2', 'b.eq {r2}', 'b.hi {r3}'] + f4(12, .06) + ['b {rs}', ('L', 'r2')] + f4(12, .12) + ['b {rs}', ('L', 'r3')] + f4(12, .2) + [
    ('L', 'rs'), 'fmov s1,w9', 'fmov s2,w12', 'fmaxnm s1,s1,s2', 'str s1,[x1,#0x68]',
    ('L', 'fr')] + f4(12, .3) + ['fmov s1,w10', 'fmov s2,w12', 'fmaxnm s1,s1,s2', 'str s1,[x1,#0x78]',
    'and w12,w13,#4', 'cbnz w12,{c1}', 'ldr x9,[x1]', 'cbz x9,{pt}', 'ldr x9,[x9]', 'cbz x9,{pt}', ('L', 'c1'), 'mov w9,#1', ('L', 'pt'), 'strb w9,[x1,#0x98]', 'bl @0xa69e40',
    'ldr x1,[sp,#0x10]', 'ldp w9,w10,[sp,#0x18]', 'ldr w11,[sp,#0x20]', 'str w9,[x1,#0x68]', 'str w10,[x1,#0x78]', 'strb w11,[x1,#0x98]',
    'ldr x9,[x1,#0x40]', 'ldr x10,[sp,#0x28]', 'cmp x9,x10', 'b.ne {hit}', 'ldr w9,[x1,#0x48]', 'ldr w10,[sp,#0x30]', 'cmp w9,w10', 'b.eq {te}',
    ('L', 'hit'), 'ldr x9,[x1]', 'cbz x9,{te}', 'ldr s1,[x9,#0x44]', 'ldr x10,[x9]', 'cbz x10,{jy}', 'ldr s2,[x10,#0x44]', 'fminnm s1,s1,s2', 'str s1,[x9,#0x44]',
    ('L', 'jy'), 'ldr s2,[x1,#0x44]', 'fminnm s1,s1,s2', 'str s1,[x1,#0x44]',
    ('L', 'te'), 'ldp x29,x30,[sp],#0x40', 'ret', ('L', 'tn'), 'b @0xa69e40',
    ('L', 'O'), 'ldr x9,[sp,#0x50]', 'ldrb w9,[x9,#0x82]', 'lsr w9,w9,#1', 'cbz w9,{tn}', 'ret',
    ('L', 'Q'), 'ldrb w12,[x20,#0x83]', 'lsr w10,w12,#1', 'cbz w10,{qe}', 'ubfx w12,w12,#5,#2', 'cbz w12,{qe}', 'ldp x10,x11,[x1,#0x30]', 'cmp x10,x11', 'b.eq {qe}',
    'cmp w12,#2', 'b.eq {q2}', 'b.hi {q3}'] + f4(10, .15) + ['b {qs}', ('L', 'q2')] + f4(10, .3) + ['b {qs}', ('L', 'q3')] + f4(10, .7) + [('L', 'qs'), 'fmov s1,w10', 'fmaxnm s15,s15,s1', ('L', 'qe'), 'fneg s0,s3', 'ret']
KEYS = sorted(TABLE.items()); VALS = sorted(set(TABLE.values())); used_lo = []
def chunk_items(ks, nxt):
    it = []
    for k, v in ks: it += w4(12, struct.pack('<I', k)) + ['cmp w15,w12', 'b.eq {v%d}' % v]
    it += ['b @' + nxt]
    for v in VALS: it += [('L', 'v%d' % v), 'mov w26,#%d' % v, 'b @HD']
    return it
for lo in range(0x900000, 0x1900000, 0x100000):
    G = fwsw.make_gaps2(gapasm)(lo, lo + 0xff000)
    if sum(G.cap[g] - 1 for g in G.G) > sum(isinstance(i, str) for i in items) + 10: break
else: wr({**RECS}); sys.exit('no window with enough gaps')
TL = []; rest = KEYS; tcode = {}; los = [l for l in range(0x600000, 0x1900000, 0x100000) if l != lo]
while rest:
    l = los.pop(0); Gt = fwsw.make_gaps2(gapasm)(l, l + 0xff000); cap = sum(Gt.cap[g] - 1 for g in Gt.G) - 2 * len(VALS) - 12
    n = min(len(rest), max(0, cap // 4))
    if n < 8: continue
    TL.append((Gt, rest[:n])); rest = rest[n:]
items = [x.replace('@TABLE0', '@0x%x' % 0x0) if isinstance(x, str) else x for x in items]
L, code = G.assemble(items)
starts = []
for i, (Gt, ks) in enumerate(TL):
    pass
# two passes: chunk addresses are only known after assembly, so assemble back to front
nxt = '0x%x' % L['hd']; addrs = []
for Gt, ks in reversed(TL):
    it = [x.replace('@HD', '@0x%x' % L['hd']) if isinstance(x, str) else x for x in chunk_items(ks, nxt)]
    Lt, ct = Gt.assemble([('L', 'start')] + it); tcode.update(ct); nxt = '0x%x' % Lt['start']; addrs.append(Lt['start'])
items2 = [x.replace('@0x0', '@' + nxt) if isinstance(x, str) and x == 'b @0x0' else x for x in items]
G = fwsw.make_gaps2(gapasm)(lo, lo + 0xff000); L, code = G.assemble(items2); assert all(c not in tcode for c in code); code.update(tcode); code[H1] = b(H1, L['S'], True); code[H2] = b(H2, L['T'], True); code[H3] = b(H3, L['O'], True); code[H4] = b(H4, L['Q'], True); new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
n0 = len(RECS); RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('window', hex(lo), 'S', hex(L['S']), 'T', hex(L['T']), 'O', hex(L['O']), 'Q', hex(L['Q']), 'words', len(new), 'table', len(KEYS), 'entries in', len(TL), 'windows', [hex(a) for a in addrs], 'earlier records', n0)
r = subprocess.run([sys.executable, '/home/claude/p1rec/skill_limit_code.py', '--check'], capture_output=True, text=True); print(r.stdout[-300:].strip(), r.stderr[-600:]); assert r.returncode == 0
# ObeliskChamber (the owner's runtime) leaves out a whole IPS that patches one of its inline sites (main.sites): check every record
SITES = '/mnt/c/Switch/Fire Emblem Fortune\'s Weave/ObeliskChamber-0.2.0/ObeliskChamber.sites'
if os.path.exists(SITES):
    import re as _re
    _s = [int(x, 16) - 0x7100000000 for x in _re.findall(r'^inline (0x[0-9a-f]+)', open(SITES).read(), _re.M)]
    _hit = [hex(s) for s in _s if any(cover(s + k) is not None for k in range(4))]
    assert not _hit, ('records on ObeliskChamber inline sites', _hit)
    print('ObeliskChamber inline sites clear:', len(_s))
