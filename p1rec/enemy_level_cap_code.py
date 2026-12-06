"""Owner 2026-12-04: "Enemy units still have the stats and level cap at 99, remove them as well" -> enemy level cap always
255 (owner's choice, independent of the No Level Cap boon); with Original Difficulty ON (fwsw.py key 6章以降) the game's
behaviour as before ("Mod values only").
Before: level_cap_code.py routes 175 level clamps (p1rec/level_cap_sites.json) to CAP (255 with the No Level Cap boon ON,
else 99), the same for every unit. Enemy levels: a Person has three level pairs, 成長 (growth level, fixed +0x1BA / relative
+0x1BB), 表示 (shown, +0x1BD / +0x1BE, relative to the growth level) and 経験 (EXP level, +0x1BF / +0x1C0); relative =
army base (game state +0x44, + the +0x80 bonus) + offset, each clamped to 1..99 in every spawn / descriptor builder, then
the unit setup (0x6D3200) and the auto level-up (0x6D6BE0) clamp again. All of them must let an enemy through.
Rule: a site becomes enemy-aware when the unit's Person is known there: a Person without the roster flag (フラグ +0x31
bit 0; the 89 roster persons are every playable unit) gets 255 while Original Difficulty is OFF; roster persons, a missing
person and the switch ON go to CAP as before. So your units are unchanged in every path.
Per site (decided by the game code, p1rec/level_flow.py; lists written to bak_enemylvcap/sites.json):
  REG    the person (kind P) or unit (kind U, person = [unit+0x188]) pointer is in a register on every path into the site
         -> stub: stp x0,x30 ; mov x0,xP | ldr x0,[xU,#0x188] ; bl CP ; mov wM,w0 | cmp wN,w0 (+-1) ; ldp ; b back.
  STASH  the person register was overwritten by the offset load itself (ldrsb wR,[xR,#0x1C0] etc.): those loads (and the
         +0x1BF loads on the other paths into the clamp) are hooked to also load the roster byte into w17 (ldrb w17,
         [xR,#0x31] first); x17 is not used in those functions (0x803FA0 only inside a loop that writes it first,
         0x8041E4-0x804290) and every path from a hooked load to the site has no call and no x17 write (checked)
         -> stub as REG with mov w0,w17 ; bl CF.
  PAIR   a 'cmp wN,#99' straight after its clamp's 'mov wM,#99' (wM unchanged in between, no branch into the span) when
         that mov is enemy-aware -> one word 'cmp wN,wM'.
  WIDGET 'mov w3,#99' = the maximum passed to the level number widgets (0x18C4AE0 / 0x18D7630, value = the unit's level)
         -> 'mov w3,#255' (display only; your units never pass CAP).
  left   EXP gain / level from EXP (0x8B49F4, 0x8CD5C4), level-up loops (0x7FFA44, 0x177ACE8), the drill, EXP / level-up
         screens, and clamps of the bare army base (+0x44: 0x9B4914, 0x14DB8B0, 0x15622E8, 0x15C71DC, 0x1684270; the
         base is the average of your levels, so it passes 99 only when CAP is already 255).
Checked: every clamp half that becomes enemy-aware has its partner (the other #99 of the same clamp) enemy-aware too.
CP / CF save the flags (sites sit between a cmp and its csinc) and x16; CAP itself saves everything else.
Base IPS, in place, run after level_cap_code.py: the replaced site words (level_cap_code.py's branches) are kept in
bak_enemylvcap/replaced.json and put back on a re-run; own records bak_enemylvcap/written.json; first-run backup base.ips.
To re-run level_cap_code.py, run this script with --undo first (that script asserts its sites are free)."""
import os, sys, json, struct, shutil, re, collections
sys.path.insert(0, '/home/claude/p1rec'); sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import md, mem, b, used, asm
from ctx import fstart
from fwsw import sw_sub, make_gaps2, DIFF
import level_flow as F
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_enemylvcap/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR, RP = BK + 'written.json', BK + 'replaced.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
if os.path.exists(RP):
    for a, h in json.load(open(RP)).items(): RECS[int(a)] = bytearray(bytes.fromhex(h))
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
if '--undo' in sys.argv:
    for f in (WR, RP):
        if os.path.exists(f): os.remove(f)
    print('enemy level cap: removed, level_cap_code.py words restored'); sys.exit()
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
def ins(a, m=None):
    i = next(md.disasm(bytes(m[a:a + 4]) if m else bytes(mem[a:a + 4]), a)); return i
def chk(a, t):
    i = ins(a); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
cur_mem = bytearray(mem)
for a, v in RECS.items(): cur_mem[a - 0x100:a - 0x100 + len(v)] = v
SITES = [(a, v) for a, v in json.load(open('/home/claude/p1rec/level_cap_sites.json'))]; SD = dict(SITES)
# the CAP routine: every site is level_cap_code.py's 'b stub' whose 2nd word is 'bl CAP'
CAP = None
for a, v in SITES:
    if v[0] == 'L': chk(a, 'mov %s, #0x63' % v[1])
    else: chk(a, 'cmp %s, #%#x' % (v[1], 0x63 + v[2]))
    assert cover(a) == a + 0x100 and len(RECS[a + 0x100]) == 4, ('site not level_cap_code.py\'s', hex(a))
    i = ins(a, cur_mem); assert i.mnemonic == 'b', hex(a); st = int(i.op_str[1:], 16)
    j = ins(st + 4, cur_mem); assert j.mnemonic == 'bl', (hex(a), j.op_str); c = int(j.op_str[1:], 16)
    assert CAP in (None, c); CAP = c
# ---- classify
cls = {}
for a, v in SITES:
    f = fstart(a)
    for Rg, k in F.cands(f, a):
        if Rg in ('x0', 'x30', 'x16', 'x17'): continue
        if F.holds(f, a, Rg, k): cls[a] = ('REG', Rg, k); break
for a, v in SITES:
    if v[0] == 'L' and v[1] == 'w3':
        nx = list(md.disasm(bytes(mem[a + 4:a + 0x24]), a + 4))
        if any(i.mnemonic == 'bl' and int(i.op_str[1:], 16) in (0x18c4ae0, 0x18d7630) for i in nx): cls[a] = ('WIDGET',)
# Owner 2026-12-05 (NG+: enemies still Lv 99 with a Lv 100+ army): the unit setup's own clamp 0x6D357C / 0x6D35AC
# (clamp(descriptor level [x1+0x58], 1, 99) -> w21 -> set level at 0x6D35F8) was missing from level_cap_sites.json.
# level_flow finds no person-field load there, but x22 = [x1] (the descriptor's person, stored to unit +0x188 at
# 0x6D324C) is only read between 0x6D3228 and 0x6D35AC (checked), so the mov is REG on x22; its cmp becomes PAIR below.
if 0x6d357c not in cls: cls[0x6d357c] = ('REG', 'x22', 'P')
for a in (0x178b1fc,):   # EXP gauge screen: EXP-table size clamp (table[min(size, 99) - 1]) whose mov 0x178b1dc stays on CAP
    cls.pop(a, None)
STASH_SITES = [0x73dc00, 0x7e0248, 0x7e04fc, 0x7e06d8, 0x7e08b8, 0x7e09bc, 0x804614, 0x80462c, 0x804980, 0x805138, 0x9b489c, 0x14db85c, 0x1562288]
STASH_EXTRA = [0x8045c0, 0x804600, 0x804934]   # 'ldrb wX,[xP,#0x1bf]' on the fixed-EXP-level paths into 0x80462c / 0x804980
STASH_UNIT = {0x804400: 'x20', 0x80450c: 'x20', 0x80489c: 'x20'}   # 'ldrb wN,[x20,#0x1f2]' (x20 = unit): units of the player forces (mask 0xF1)
# go with their current level straight to the final clamp (0x80462c, 0x804980); roster byte via [unit+0x188] (no person -> 1 = roster)
X17_OK = {0x803fa0: (0x8041e4, 0x804290)}
stash_loads = set()
for s in STASH_SITES:
    assert s not in cls, hex(s)
    f = fstart(s); fi, pr = F.func(f)
    L = {a for a, i in fi.items() if i.mnemonic == 'ldrsb' and re.match(r'w(\d+), \[x\1, #0x(1bb|1be|1c0)\]$', i.op_str)} | \
        {a for a in STASH_EXTRA if a in fi} | {a for a in STASH_UNIT if a in fi}
    for a, i in fi.items():
        if re.search(r'\b[wx]17\b', i.op_str):
            lo, hi = X17_OK.get(f, (0, 0)); assert lo <= a < hi, ('x17 used', hex(f), hex(a))
    seen = set(); stack = [(q, 60) for q in pr[s]]; used_l = set()
    while stack:
        a, d = stack.pop()
        if a in seen: continue
        seen.add(a)
        if a in L: used_l.add(a); continue
        assert 'x17' not in F.regs_written(fi[a]) and d and pr[a], ('stash path', hex(s), hex(a))
        stack += [(q, d - 1) for q in pr[a]]
    stash_loads |= used_l; cls[s] = ('STASH',)
for a in STASH_EXTRA: assert a in stash_loads, hex(a)
AWARE = lambda a: a in cls and cls[a][0] in ('REG', 'STASH', 'WIDGET', 'PAIR')
for a, v in SITES:   # PAIR
    if v[0] != 'C' or v[2] != 0: continue
    for l in range(a - 4, a - 20, -4):
        if l in SD and SD[l][0] == 'L':
            M = SD[l][1]; fi, pr = F.func(fstart(a)); ok = M != v[1]
            for q in range(l + 4, a + 4, 4):
                if pr[q] != [q - 4]: ok = False
                if q < a and ('x' + M[1:]) in F.regs_written(fi[q]): ok = False
            if ok and l in cls and cls[l][0] in ('REG', 'STASH'): cls[a] = ('PAIR', M)
            break
# 0x6D35AC 'cmp w8,#99' is 12 words after its mov 0x6D357C (w10): checked by the loop below (straight-line, w10 unwritten)
if cls.get(0x6d357c, ('',))[0] == 'REG' and 0x6d35ac not in cls:
    fi, pr = F.func(fstart(0x6d35ac))
    for q in range(0x6d3580, 0x6d35b0, 4):
        assert pr[q] == [q - 4], hex(q)
        assert q == 0x6d35ac or 'x10' not in F.regs_written(fi[q]), hex(q)
    cls[0x6d35ac] = ('PAIR', 'w10')
# partner check: sites within 0x40 bytes of each other in one function (a clamp's mov / cmp) are all aware or all left
groups = collections.defaultdict(list)
for a, v in SITES:
    if a in cls and cls[a][0] == 'WIDGET': continue
    partner = [q for q, w in SITES if q != a and abs(q - a) <= 0x40 and fstart(q) == fstart(a) and not (q in cls and cls[q][0] == 'WIDGET')]
    for q in partner: assert AWARE(a) == AWARE(q), ('clamp half', hex(a), cls.get(a), hex(q), cls.get(q))
cnt = collections.Counter(cls[a][0] if a in cls else 'left' for a, _ in SITES)
assert cnt == {'REG': 61, 'PAIR': 60, 'STASH': 13, 'WIDGET': 8, 'left': 35}, cnt
for a in stash_loads: assert cover(a) is None, ('stash load already patched', hex(a))
# ---- code
G = make_gaps2(gapasm)(0x1000000, 0x1100000)
core = [('L', 'CP'), 'cbz x0,{cap}', 'ldrb w0,[x0,#0x31]',
        ('L', 'CF'), 'and w0,w0,#1', 'cbnz w0,{cap}',
        'sub sp,sp,#0x20', 'stp x16,x30,[sp]', 'mrs x16,nzcv', 'str x16,[sp,#0x10]', 'bl {elc}', 'mov w0,w16',
        # owner 2026-12-06 (guest Theodora Lv 255 with Lv 1 stats, switch OFF): in game the flags were lost through
        # this path (probe: 0x6D37A0 saw 'not lo' with w9 = 1 < cap). The decision is now made before the flags are
        # restored, and nothing but loads / b / ret follows the msr, the same shape as CAP (whose identical save works).
        'cbnz w0,{on}', 'mov w0,#0xff',
        'ldr x16,[sp,#0x10]', 'msr nzcv,x16', 'ldp x16,x30,[sp]', 'add sp,sp,#0x20', 'ret',
        ('L', 'on'), 'ldr x16,[sp,#0x10]', 'msr nzcv,x16', 'ldp x16,x30,[sp]', 'add sp,sp,#0x20',
        ('L', 'cap'), 'b @%#x' % CAP] + sw_sub('elc', DIFF)
labels, code = G.assemble(core); CP, CF = labels['CP'], labels['CF']
G2 = make_gaps2(gapasm)(0x1100000, 0x1500000)   # site stubs use only b / bl: any window
replaced = {}
for a, v in SITES:
    if a not in cls: continue
    c = cls[a]; w = None
    if c[0] == 'WIDGET': w = asm('mov w3,#0xff')
    elif c[0] == 'PAIR': w = asm('cmp %s,%s' % (v[1], c[1]))
    else:
        get = ['mov x0,%s' % c[1]] if c[0] == 'REG' and c[2] == 'P' else ['ldr x0,[%s,#0x188]' % c[1]] if c[0] == 'REG' else ['mov w0,w17']
        ent = CF if c[0] == 'STASH' else CP
        if v[0] == 'L': use = ['mov %s,w0' % v[1]]
        else: use = (['add w0,w0,#%d' % v[2]] if v[2] > 0 else ['sub w0,w0,#%d' % -v[2]] if v[2] < 0 else []) + ['cmp %s,w0' % v[1]]
        lb, t = G2.assemble([('L', 'e')] + ['stp x0,x30,[sp,#-0x10]!'] + get + ['bl @%#x' % ent] + use + ['ldp x0,x30,[sp],#0x10', 'b @%#x' % (a + 4)])
        code.update(t); w = b(a, lb['e'], False)
    replaced[str(a + 0x100)] = bytes(RECS.pop(a + 0x100)).hex(); code[a] = w
for a in STASH_UNIT: assert a in stash_loads, hex(a)
for a in sorted(stash_loads):
    i = ins(a); m = re.match(r'(w\d+), \[(x\d+), #(0x[0-9a-f]+)\]$', i.op_str); orig = '%s %s,[%s,#%s]' % (i.mnemonic, m.group(1), m.group(2), m.group(3))
    if a in STASH_UNIT:
        assert m.group(2) == STASH_UNIT[a] and m.group(3) == '0x1f2', hex(a)
        body = ['ldr x17,[%s,#0x188]' % m.group(2), 'cbz x17,{z}', 'ldrb w17,[x17,#0x31]', 'b {d}', ('L', 'z'), 'mov w17,#1', ('L', 'd'), orig]
    else:
        assert int(m.group(3), 16) in (0x1bb, 0x1be, 0x1bf, 0x1c0), hex(a)
        body = ['ldrb w17,[%s,#0x31]' % m.group(2), orig]
    lb, t = G2.assemble([('L', 'e')] + body + ['b @%#x' % (a + 4)])
    code.update(t); code[a] = b(a, lb['e'], False)
U = used(); assert not any((a + k) in U for a in code if str(a + 0x100) not in replaced for k in range(4)), 'overlap'
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump(replaced, open(RP, 'w'))
json.dump({'%#x' % a: cls[a] for a, _ in SITES if a in cls} | {'stash_loads': ['%#x' % a for a in sorted(stash_loads)], 'CAP': '%#x' % CAP,
           'CP': '%#x' % CP, 'CF': '%#x' % CF}, open(BK + 'sites.json', 'w'), indent=0)
m2 = bytearray(mem)
for a, v in RECS.items(): m2[a - 0x100:a - 0x100 + len(v)] = v
assert all(next(md.disasm(bytes(m2[a:a + 4]), a), None) for a in code), 'undecodable word'
print('enemy level cap: %s; %d stash loads; %d words (%d site words replaced); CP %#x CF %#x CAP %#x' % (
    dict(cnt), len(stash_loads), len(new), len(replaced), CP, CF, CAP))
