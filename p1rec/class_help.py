"""Owner 2026-12-08: the help text of a paired class ability (class_pairs.py): "can it still only show the current class they are in".
Read in code: every help box gets the text through 0x6FE1E0(skill, level), which looks the label at Skill +0x30 up each time. All views that
list a unit's class abilities (Stats page, Abilities menu, unit panel, battle unit window) first call 0x6D9940(unit, kind, callback).
Data: per unit and class a text MSID_H_FW_UCls_<x>_<class key> (USen / CNzh). Skill.bin row SID_[e]FW_clshelp (inert, on no unit; takes over
an unused SID_FW_cls_* row) holds in 引数0 triples (ability row, class marker SID_[e]FW_job_<class>, label).
Code: 0x6D9A38 (in 0x6D9940) -> stub: for each class ability (kind 11, 表示 bit 15) in the unit's list +0x6F0 that is in the triples, the
label whose marker the unit's class (+0x190) has goes into Skill +0x30. Display only. The ability is not listed outside its classes, so the text
naming all classes (the one in the file) is only seen where no unit was viewed before. Row match = same string pointer (one string pool).
Run after class_pairs.py (data) and after the other code scripts; then skill_limit_code.py. Idempotent; backups bak_clshelp/."""
import os, sys, json, struct, shutil, re, subprocess
src = open('/home/claude/p1rec/class_pairs.py', encoding='utf-8').read(); i = src.index('for n, p in F.items():')
exec(src[:i].replace('bak_clspair', 'bak_clshelp'))           # tables, wen / wcn, OWN, F, BK
bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'; BP = R + '../exefs/%s.ips' % bid; WR = BK + 'written.json'
RF = R; F = {k: v for k, v in F.items() if 'Skill' in k}; F['base.ips'] = BP
for n, p in F.items():
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
CAR = 'SID_[e]FW_clshelp'; M1 = lambda c: 'SID_[e]FW_job_' + C[c]
exec(src[src.index('def take('):src.index('for p in PAIRS:')])
# ---- Skill.bin
S = SK(F['Skill.bin']); assert S.F[3][0] == '引数0' and S.F[3][1] == 'string[]' and S.F[3][3] == 0x38 and S.F[2][3] == 0x30 and S.F[8][3] == 0x68
DSP = next(j for j, f in enumerate(S.F) if f[0] == '表示'); assert S.F[DSP][3] == 0x2f2
before = {k: [S.get(k, j) for j in range(len(S.F))] for k in S.rows}
if CAR not in S.rows: take(next(k for k in S.rows if k and k.startswith('SID_FW_cls_')), CAR, M1('BM'))
T = []; LB = {}
for u, p in U.items():
    base = S.get('SID_FW_ucls_' + u, 2)
    for c in p: LB[u, c] = '%s_%s' % (base, c); assert M1(c) in S.rows
    for k in [k for k in S.rows if k and re.fullmatch(r'SID_FW_ucls_%s(\[.*\])?' % u, k)]:
        if S.get(k, 8) != 11 and k != 'SID_FW_ucls_' + u: continue   # hidden part, not listed
        assert S.get(k, 8) == 11 and S.get(k, DSP) >> 15 and S.get(k, 2) == base, k
        T += [x for c in p for x in (k, M1(c), LB[u, c])]
if S.get(CAR, 3) != T: S.strs(CAR, 3, T); S.save(F['Skill.bin'])
S = SK(F['Skill.bin']); a = S.o(CAR); arr = S.K.ptr[a + 0x40][1]; assert S.get(CAR, 3) == T and struct.unpack_from('<HH', S.K.data, a + 0x38) == (len(T), 8)
for n in range(0, len(T), 3): assert S.K.ptr[arr + 8 * n] == S.K.ptr[S.o(T[n]) + 8], T[n]
print('triples', len(T) // 3, 'units', len(U), 'rows changed', [k for k in S.rows if before.get(k) != [S.get(k, j) for j in range(len(S.F))]])
# ---- texts
for n, (l, f, wd) in enumerate((('USen', wen, 55), ('CNzh', wcn, 24))):
    M, _ = msbtx.load(F[l + '_Skill.msbt.zst']); ch = 0; keep = {k: M.texts[i] for k, i in M.labels.items() if k not in LB.values()}
    for (u, c), lab in LB.items():
        b0 = S.get('SID_FW_ucls_' + u, 2); old = M.texts[M.labels[b0]].decode().rstrip('\0')
        t = re.sub('^【[^】]+】', '【%s】' % CN[c], old) if n and OWN.get(u, (None, None))[1] else '\n'.join(f((c,), old))
        q = t.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= wd, (u, c, q); x = t.encode() + b'\0'
        if lab not in M.labels: M.add(lab, x, b0); ch += 1
        elif M.texts[M.labels[lab]] != x: M.texts[M.labels[lab]] = x; ch += 1
        if '-v' in sys.argv: print(lab, '|', t.replace('\n', ' / '))
    if ch: open(F[l + '_Skill.msbt.zst'], 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    M, _ = msbtx.load(F[l + '_Skill.msbt.zst']); assert all(M.texts[M.labels[k]] == v for k, v in keep.items()) and len(M.labels) == len(keep) + len(LB)
    print(l, 'texts', len(LB), 'changed', ch, 'others unchanged', len(keep))
# ---- code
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
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
H = 0x6d9a38; chk(H, 'ldrh w8, [x19, #0x720]'); chk(0x6d9960, 'mov x19, x0'); chk(0x6d9a34, 'stp x8, x2, [sp]'); assert cover(H) is None
td = open('/home/claude/p1rec/tier_drop_code.py', encoding='utf-8').read(); exec(td[td.index('LOOK = ['):td.index('TBL = [')])
TBL = ['adrp x0,0x2209000', 'add x0,x0,#0x9f0']
# x20-x23 are saved by 0x6D9940 and not set yet at H; w11 (kind mask) is still needed after it; x0 = sp too: the empty-list exit (0x6D9AFC) calls through it
# (missing in 1.9.8: crash on a unit without skills of the kind asked for, owner 2026-12-09)
items = [('L', 'S'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x24,x25,[sp,#0x10]', 'stp x26,x11,[sp,#0x20]',
         'ldr x20,[x19,#0x190]', 'cbz x20,{out}', 'ldr x20,[x20,#0x18]', 'cbz x20,{out}'] + fwsw.mov64(1, fwsw.fnv(CAR)) + TBL + ['bl {LOOK}', 'cbz x0,{out}',
         'ldrh w8,[x0,#0x38]', 'ldr x21,[x0,#0x40]', 'cbz x21,{out}', 'add x22,x21,x8,lsl #3', 'ldr x23,[x19,#0x6f0]', 'ldr x24,[x19,#0x6f8]',
         ('L', 'lp'), 'cmp x23,x24', 'b.hs {out}', 'ldr w9,[x23],#4', 'and x9,x9,#0x7fff', 'adrp x10,0x2209000', 'ldr x10,[x10,#0x9f0]', 'ldr x10,[x10,#0x40]',
         'ldr x25,[x10,x9,lsl #3]', 'cbz x25,{lp}', 'ldrh w9,[x25,#0x2f2]', 'lsr w9,w9,#15', 'cbz w9,{lp}', 'ldrb w9,[x25,#0x68]', 'cmp w9,#0xb', 'b.ne {lp}',
         'mov x26,x21', ('L', 'tn'), 'ldr x9,[x25,#8]',
         ('L', 'tl'), 'cmp x26,x22', 'b.hs {lp}', 'ldr x10,[x26],#24', 'cmp x10,x9', 'b.ne {tl}',
         'ldur x0,[x26,#-16]', 'bl @0x7ac700', 'mov x1,x0'] + TBL + ['bl {LOOK}', 'cbz x0,{tn}', 'ldrh w10,[x0,#0x10]', 'and w10,w10,#0x7fff',
         'ldp x8,x9,[x20]', 'lsr w12,w10,#5', 'sub x9,x9,x8', 'cmp x12,x9,asr #2', 'b.hs {tn}', 'ldr w8,[x8,x12,lsl #2]', 'lsr w8,w8,w10', 'and w8,w8,#1', 'cbz w8,{tn}',
         'ldur x8,[x26,#-8]', 'str x8,[x25,#0x30]', 'b {lp}',
         ('L', 'out'), 'ldp x26,x11,[sp,#0x20]', 'ldp x24,x25,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'mov x0,sp', 'ldrh w8,[x19,#0x720]', 'ret'] + LOOK
for lo in range(0x900000, 0x1900000, 0x100000):   # one 1 MB window (conditional branches)
    G = fwsw.make_gaps2(gapasm)(lo, lo + 0xff000)
    if sum(G.cap[g] - 1 for g in G.G) > sum(isinstance(i, str) for i in items) + 10: break
else: sys.exit('no window with enough gaps')
L, code = G.assemble(items); code[H] = b(H, L['S'], True); new = {}; old = dict(RECS)
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('window', hex(lo), 'stub', hex(L['S']), 'words', len(new), 'earlier records', len(old))
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', RF], ['skill_loop_check.py', RF], ['skill_limit_code.py'], ['skill_limit_code.py', '--check']):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); print(s[0], r.returncode, r.stdout[-300:].strip(), r.stderr[-900:]); assert r.returncode == 0
