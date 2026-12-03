"""Owner 2026-12-03: command-battle link voice lines for added units. Units with no recorded link lines use substitute
clips from their own voice set: the speaker's line -> Strategy_Join (Strategy_Join_Senior), the partner's reply -> Thanks
(Thanks_Senior).

Game code (traced, see CHANGES.md):
  link step 0xF77C50 (speaker): Arg = é€£æºæŽ›åˆ name from 0xF814C0, else "Call" / "Call_Senior" (Profile ç›®ä¸Šå¯¾è±¡);
  link step 0xF78620 (partner): Arg = "Response" / "Response_Senior".
  Both play it with 'bl 0xE98850' (0xF77F48 / 0xF78978): x0 = unit object, x1 = libc++ std::string Arg, x8 = result slot
  (stored to seq+0x98 right after). 0xE98850 -> 0x10B4190 with sa = [[x0+0xD0]+0x88] and template "V_AV_<VoiceID>_<Arg>"
  (0x1AE2B4B). 0x10B4440 expands <VoiceID> (tag hash 0x88B7FDAD, branch 0x10B47EC) from the C string
  [[[sa+0x28]+0x188]+0] (object [sa+0x28], [sa+0x20] must be non-null: it is loaded through).
  The cue test inside (0x1016B0, '_Rain' variant) only sees registered cues, not missing audio files, so a blind
  existence chain can't be used: Mar0 Smi0 Cla0 Jun0 Car0 Gra0 have a registered but silent Call_Senior cue.

Patch: only the two 'bl 0xE98850' at 0xF77F48 / 0xF78978 are redirected to one gap routine (ordinary function, own
frame, saves what it uses, preserves x0/x8 for the original call). 0xE98850's third caller 0xECF69C is untouched.
  - Arg not exactly Call / Call_Senior / Response / Response_Senior (e.g. é€£æºæŽ›åˆ Name_* lines): original call.
  - VoiceID not exactly 4 characters, or not in the table: original call (units with recorded link lines unchanged).
  - Table mode A (Mar0 Smi0 Cla0 Jun0 Car0 Gra0 Mna0 Lec0 Day0 Sol0 Lyr0 Fot0 Ish0): Call -> Strategy_Join,
    Call_Senior -> Strategy_Join_Senior, Response -> Thanks, Response_Senior -> Thanks_Senior.
  - Table mode K (Kra0: Call audio exists but only the Call_Senior cue name is set): Call -> Call_Senior,
    Call_Senior unchanged, Response -> Thanks, Response_Senior -> Thanks_Senior.
  The new Arg is a short-form libc++ std::string built in the routine's own stack frame (byte0 = len*2, chars, NUL),
  copied from a 24-byte image in a gap; it owns no heap memory, so nothing is freed. The caller's Arg is not touched
  (the caller frees it as before).
  Every target cue was checked in the sound ELFs with EN and JP stream files present (scratchpad fix_voice/cues.py).

Base IPS in place; records in bak_linkvoice/written.json (dropped and rewritten on re-run). Re-run after any script
that rebuilds the base IPS from an older backup."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_linkvoice/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'

def parse(bs):
    assert bs[:5] == b'IPS32'
    out = {}; p = 5
    while bs[p:p + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', bs, p); p += 6; out[a] = bytes(bs[p:p + n]); p += n
    assert p + 4 == len(bs), 'trailing data'
    return out

PRE = parse(open(BP, 'rb').read())                 # state before this run (other scripts' work must survive)
MINE_OLD = json.load(open(WR)) if os.path.exists(WR) else []
RECS = {a: bytearray(v) for a, v in PRE.items()}
for a in MINE_OLD: RECS.pop(a, None)
OTHERS = {a: bytes(v) for a, v in RECS.items()}
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)                                           # own records out, so used() / Gaps don't see them
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)

sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm, re
from gapasm import *
# llvm-mc (gapasm.asm) is not installed on every PC: the few instruction forms used here are hand-encoded, and every
# word is decoded again with capstone and compared with the source text (as skillinfo_rows_code.py does).
def _r(t):
    t = t.strip(); return 31 if t in ('sp', 'xzr', 'wzr') else int(t[1:])
def _n(t): return int(t.lstrip('#'), 0)
def enc(t):
    m = re.match(r'(stp|ldp) ([xw]\d+),([xw]\d+),\[(\w+)(?:,#(-?\w+))?\](!?)(?:,#(-?\w+))?$', t)
    if m:
        op, a, b_, n, off, pre, post = m.groups(); x = a[0] == 'x'; sc = 8 if x else 4
        if post: mode, v = 1, _n(post)
        elif pre: mode, v = 3, _n(off)
        else: mode, v = 2, _n(off or '0')
        assert v % sc == 0 and -64 <= v // sc < 64
        return ((2 if x else 0) << 30) | (0b101 << 27) | (mode << 23) | ((op == 'ldp') << 22) | (((v // sc) & 0x7f) << 15) | (_r(b_) << 10) | (_r(n) << 5) | _r(a)
    m = re.match(r'(ldrb|ldr|ldur) ([xw]\d+),\[(\w+)(?:,#(-?\w+))?\]$', t)
    if m:
        op, a, n, off = m.groups(); v = _n(off or '0')
        if op == 'ldur':
            assert -256 <= v < 256; return (0xF8400000 if a[0] == 'x' else 0xB8400000) | ((v & 0x1ff) << 12) | (_r(n) << 5) | _r(a)
        sc = 1 if op == 'ldrb' else (8 if a[0] == 'x' else 4); assert v % sc == 0 and 0 <= v // sc < 4096
        base = 0x39400000 if op == 'ldrb' else (0xF9400000 if a[0] == 'x' else 0xB9400000)
        return base | ((v // sc) << 10) | (_r(n) << 5) | _r(a)
    m = re.match(r'(movz|movk) ([xw]\d+),#(\w+)(?:,lsl #(\d+))?$', t)
    if m:
        op, d, v, sh = m.groups(); v = _n(v); sh = int(sh or 0); assert 0 <= v < 0x10000 and sh % 16 == 0
        base = {('movz', 'w'): 0x52800000, ('movz', 'x'): 0xD2800000, ('movk', 'w'): 0x72800000, ('movk', 'x'): 0xF2800000}[(op, d[0])]
        return base | ((sh // 16) << 21) | (v << 5) | _r(d)
    m = re.match(r'mov (x\d+|sp),(x\d+|sp)$', t)
    if m:
        d, s = m.groups()
        if 'sp' in (d, s): return 0x91000000 | (_r(s) << 5) | _r(d)
        return 0xAA0003E0 | (_r(s) << 16) | _r(d)
    m = re.match(r'add (x\d+|sp),(x\d+|sp),#(\w+)$', t)
    if m:
        d, n, v = m.groups(); v = _n(v); assert 0 <= v < 4096; return 0x91000000 | (v << 10) | (_r(n) << 5) | _r(d)
    m = re.match(r'cmp ([xw]\d+),#(\w+)$', t)
    if m:
        n, v = m.groups(); v = _n(v); assert 0 <= v < 4096; return (0xF100001F if n[0] == 'x' else 0x7100001F) | (v << 10) | (_r(n) << 5)
    m = re.match(r'cmp ([xw]\d+),([xw]\d+)$', t)
    if m:
        n, mm = m.groups(); assert n[0] == mm[0]; return (0xEB00001F if n[0] == 'x' else 0x6B00001F) | (_r(mm) << 16) | (_r(n) << 5)
    if re.match(r'and (w\d+),(w\d+),#1$', t):
        d, n = re.match(r'and (w\d+),(w\d+)', t).groups(); return 0x12000000 | (_r(n) << 5) | _r(d)
    if re.match(r'lsr (w\d+),(w\d+),#1$', t):
        d, n = re.match(r'lsr (w\d+),(w\d+)', t).groups(); return 0x53000000 | (1 << 16) | (31 << 10) | (_r(n) << 5) | _r(d)
    if t == 'ret': return 0xD65F03C0
    raise ValueError('no encoder for ' + t)
def _norm(t):
    t = t.lower().replace(' ', '')
    t = re.sub(r'^movz', 'mov', t)
    return re.sub(r'#(-?(?:0x[0-9a-f]+|\d+))', lambda m: '#%d' % int(m.group(1), 0), t)
CHECKED = []
def asm_checked(t):
    w = enc(t); i = next(md.disasm(struct.pack('<I', w), 0))
    got = _norm(i.mnemonic + ' ' + i.op_str); want = _norm(t)
    if want.startswith('mov') and want.endswith(',#0') and got == want: pass
    assert got == want, (t, hex(w), i.mnemonic, i.op_str); CHECKED.append(t); return w
gapasm.asm = asm_checked
_asm = gapasm.asm
def chk(a, t):
    assert cover(a) is None, ('already patched', hex(a))
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)

# ---- original code this relies on
SITES = (0xF77F48, 0xF78978); ORIG = 0xE98850
chk(0xF77F3C, 'add x8, sp, #8'); chk(0xF77F40, 'add x1, sp, #0x18'); chk(0xF77F44, 'mov x0, x22'); chk(0xF77F48, 'bl #0xe98850')
chk(0xF77F4C, 'add x0, x19, #0x98'); chk(0xF77F50, 'add x1, sp, #8')
chk(0xF7896C, 'add x8, sp, #8'); chk(0xF78970, 'add x1, sp, #0x18'); chk(0xF78974, 'mov x0, x20'); chk(0xF78978, 'bl #0xe98850')
chk(0xF7897C, 'add x0, x19, #0x98'); chk(0xF78980, 'add x1, sp, #8')
chk(0xF78030, 'mov w8, #8'); chk(0xF7803C, 'mov w8, #0x6143'); chk(0xF78040, 'movk w8, #0x6c6c, lsl #16')     # "Call"
chk(0xF780A8, 'mov w8, #0x16'); chk(0xF780C4, 'add x8, x8, #0x7b2')                                          # "Call_Senior"
assert bytes(mem[0x1AE67B2:0x1AE67BA]) == b'Call_Sen'
chk(0xF788A0, 'mov x9, #0x6552'); chk(0xF788B8, 'mov w9, #0x10')                                             # "Response"
chk(0xE98868, 'mov x19, x8'); chk(0xE9887C, 'ldr x8, [x0, #0xd0]'); chk(0xE98880, 'ldr x21, [x8, #0x88]')
chk(0xE98888, 'ldrb w8, [x1]'); chk(0xE9888C, 'ldr x9, [x1, #0x10]'); chk(0xE9889C, 'csinc x22, x9, x1, ne')
chk(0xE988D8, 'adrp x1, #0x1ae2000'); chk(0xE988DC, 'add x1, x1, #0xb4b'); chk(0xE988EC, 'bl #0x10b4190')
assert bytes(mem[0x1AE2B4B:0x1AE2B4B + 21]) == b'V_AV_<VoiceID>_<Arg>\0'
chk(0x10B4574, 'mov w9, #0xfdad'); chk(0x10B4578, 'movk w9, #0x88b7, lsl #16'); chk(0x10B4580, 'b.eq #0x10b47ec')
chk(0x10B47EC, 'ldp x9, x8, [x22, #0x20]'); chk(0x10B47F0, 'ldr xzr, [x9, #8]'); chk(0x10B47F4, 'ldp x20, x24, [x8, #0x188]')
chk(0x10B482C, 'ldr x24, [x20]'); chk(0x10B44C8, 'mov x0, x24'); chk(0x10B44CC, 'bl #0x1a41fd0')
chk(0x10B42E4, 'add x3, x9, #0x130'); chk(0x10B42E8, 'bl #0x10b4440')
chk(0x10B4468, 'mov x22, x0')

# ---- table
MODE_A = 'Mar0 Smi0 Cla0 Jun0 Car0 Gra0 Mna0 Lec0 Day0 Sol0 Lyr0 Fot0 Ish0'.split()
MODE_K = ['Kra0']
def u32(s): return struct.unpack('<I', s.encode())[0]
def u64(s): return struct.unpack('<Q', s.encode())[0]
def movc(r, v, x=True):
    hs = [(v >> (16 * k)) & 0xffff for k in range(4 if x else 2)]
    out = ['movz %s,#%#x' % (r, hs[0])]
    out += ['movk %s,#%#x,lsl #%d' % (r, h, 16 * k) for k, h in enumerate(hs) if k and h]
    return out

G = Gaps(0x1900000, 0x1A00000); code = {}
def data(bs):
    g = G.G[G.i]; G.i += 1; bs = bs.ljust(28, b'\0'); assert len(bs) == 28
    for k in range(7):
        assert struct.unpack_from('<I', mem, g + 4 * k)[0] == 0; code[g + 4 * k] = struct.unpack_from('<I', bs, 4 * k)[0]
    return g
def sso(s):                                        # libc++ short std::string image (24 bytes)
    b_ = s.encode(); assert len(b_) <= 22
    return bytes([len(b_) << 1]) + b_ + b'\0' * (23 - len(b_))
IMG = {s: data(sso(s)) for s in ('Strategy_Join', 'Strategy_Join_Senior', 'Thanks', 'Thanks_Senior', 'Call_Senior')}
def lea(r, a): return ['adrp %s,%#x' % (r, a & ~0xfff), 'add %s,%s,#%#x' % (r, r, a & 0xfff)]

it = ['stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
      'mov x19,x0', 'mov x20,x1', 'mov x21,x8',
      # Arg: size x11, data x12 (libc++: short if byte0 bit0 clear)
      'ldrb w9,[x20]', 'and w10,w9,#1', 'lsr w11,w9,#1', 'add x12,x20,#1', 'cbz w10,{sz}', 'ldr x11,[x20,#8]', 'ldr x12,[x20,#0x10]',
      ('L', 'sz'), 'cbz x12,{orig}',
      'cmp x11,#4', 'b.ne {a1}', 'ldr w13,[x12]'] + movc('w14', u32('Call'), False) + [
      'cmp w13,w14', 'b.ne {orig}', 'movz w22,#0', 'b {voice}',
      ('L', 'a1'), 'cmp x11,#11', 'b.ne {a2}', 'ldr x13,[x12]'] + movc('x14', u64('Call_Sen')) + [
      'cmp x13,x14', 'b.ne {orig}', 'ldur w13,[x12,#7]'] + movc('w14', u32('nior'), False) + [
      'cmp w13,w14', 'b.ne {orig}', 'movz w22,#1', 'b {voice}',
      ('L', 'a2'), 'cmp x11,#8', 'b.ne {a3}', 'ldr x13,[x12]'] + movc('x14', u64('Response')) + [
      'cmp x13,x14', 'b.ne {orig}', 'movz w22,#2', 'b {voice}',
      ('L', 'a3'), 'cmp x11,#15', 'b.ne {orig}', 'ldr x13,[x12]'] + movc('x14', u64('Response')) + [
      'cmp x13,x14', 'b.ne {orig}', 'ldur x13,[x12,#7]'] + movc('x14', u64('e_Senior')) + [
      'cmp x13,x14', 'b.ne {orig}', 'movz w22,#3',
      # VoiceID, read as 0x10B47EC does: [[[sa+0x28]+0x188]], sa = [[unit+0xD0]+0x88]; any null -> original call
      ('L', 'voice'), 'ldr x9,[x19,#0xd0]', 'cbz x9,{orig}', 'ldr x9,[x9,#0x88]', 'cbz x9,{orig}',
      'ldr x10,[x9,#0x20]', 'cbz x10,{orig}', 'ldr x9,[x9,#0x28]', 'cbz x9,{orig}', 'ldr x9,[x9,#0x188]', 'cbz x9,{orig}',
      'ldr x9,[x9]', 'cbz x9,{orig}',
      'ldrb w10,[x9]', 'cbz w10,{orig}', 'ldrb w10,[x9,#1]', 'cbz w10,{orig}', 'ldrb w10,[x9,#2]', 'cbz w10,{orig}',
      'ldrb w10,[x9,#3]', 'cbz w10,{orig}', 'ldrb w10,[x9,#4]', 'cbnz w10,{orig}', 'ldr w10,[x9]']
for c in MODE_A: it += movc('w11', u32(c), False) + ['cmp w10,w11', 'b.eq {modeA}']
for c in MODE_K: it += movc('w11', u32(c), False) + ['cmp w10,w11', 'b.eq {modeK}']
it += ['b {orig}',
       ('L', 'modeK'), 'cmp w22,#1', 'b.eq {orig}', 'cbnz w22,{modeA}'] + lea('x9', IMG['Call_Senior']) + ['b {copy}',
       ('L', 'modeA'), 'cbnz w22,{m1}'] + lea('x9', IMG['Strategy_Join']) + ['b {copy}',
       ('L', 'm1'), 'cmp w22,#1', 'b.ne {m2}'] + lea('x9', IMG['Strategy_Join_Senior']) + ['b {copy}',
       ('L', 'm2'), 'cmp w22,#2', 'b.ne {m3}'] + lea('x9', IMG['Thanks']) + ['b {copy}',
       ('L', 'm3')] + lea('x9', IMG['Thanks_Senior']) + [
       ('L', 'copy'), 'ldp w10,w11,[x9]', 'stp w10,w11,[sp,#0x30]', 'ldp w10,w11,[x9,#8]', 'stp w10,w11,[sp,#0x38]',
       'ldp w10,w11,[x9,#0x10]', 'stp w10,w11,[sp,#0x40]', 'add x1,sp,#0x30', 'b {call}',
       ('L', 'orig'), 'mov x1,x20',
       ('L', 'call'), 'mov x0,x19', 'mov x8,x21', 'bl @%#x' % ORIG,
       'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret']
n0 = G.i; labels, c = G.assemble([('L', 'LINK')] + it); code.update(c); START = labels['LINK']
for s in SITES:
    code[s] = b(s, START, True)
    i = next(md.disasm(struct.pack('<I', code[s]), s)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START

# ---- overlap checks: every IPS of every folder (own records already removed) and every other written.json
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap with an IPS record'
import glob
for f in glob.glob('/home/claude/p1rec/bak_*/written.json'):
    if f == WR: continue
    try: offs = json.load(open(f))
    except Exception: continue
    if not isinstance(offs, list): continue
    S = set()
    for o in offs:
        if isinstance(o, int): S.update(range(o, o + 4))
    assert not any((a + 0x100 + k) in S for a in code for k in range(4)), ('overlap with', f)

# ---- write
new = {a + 0x100: bytearray(struct.pack('<I', w)) for a, w in code.items()}
for o in new: assert o not in RECS
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))

# ---- verify: result = other scripts' records unchanged + exactly our records
RES = parse(open(BP, 'rb').read())
assert {a: v for a, v in RES.items() if a not in new} == OTHERS, 'other records changed'
assert set(RES) - set(OTHERS) == set(new) and all(RES[o] == bytes(v) for o, v in new.items())
BASE = parse(open(BK + 'base.ips', 'rb').read())
print('records: before', len(PRE), '(own old', len(MINE_OLD), ') after', len(RES), '; new words', len(new), 'gaps', G.i - n0 + len(IMG))
print('vs bak_linkvoice/base.ips: added', len(set(RES) - set(BASE)), 'removed', len(set(BASE) - set(RES)),
      'changed', sum(1 for a in set(RES) & set(BASE) if RES[a] != BASE[a]))
print('stub %#x, images' % START, {k: hex(v) for k, v in IMG.items()})
json.dump({'start': START, 'img': IMG, 'code': {str(a): w for a, w in code.items()}}, open(BK + 'layout.json', 'w'))
