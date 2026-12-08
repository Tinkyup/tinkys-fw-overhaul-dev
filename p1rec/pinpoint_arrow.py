"""Owner 2026-12-08: Diego's third personal, "halves enemies' avoid with arrow attacks and arts" + "apply a debuff on enemies so allies can take
advantage of it too" ("approve diego"). Pinpoint Arrow, only PID_ディエゴ (強制スキル: no save edits):
- SID_[e]FW_Pinpoint (clone of Prestige Ambition): bow equipped, unit attacks (self 1026 >= 1, as Vulgar Conduct) -> foe's Avo x0.5 in combat; off when the
  foe already has the debuff (対象側 無効スキル), so it isn't halved twice.
- SID_[e]FW_Pinpoint[付与] (clone of Encloser's): bow equipped, hit (timing 18, 1021) -> debuff + stat-down effect; 有効行動 of the game's worm weapon effect.
- SID_[e]FW_Pinpoint[効果] (clone of Encloser's Mov-3: 周期 04 寿命 1 = until unit's next phase): Avo x0.5 (timing 2, unit+0x2B0, read by 0x79EE00), 重複数 1.
- display row SID_[e]FW_disp_Diego_arrow (0xED, third personal row; also in hidden_display_data.py), icon IconRD_P63 (iconjob/rd/personals.py).
Backups bak_pinpoint/ (first run). Idempotent. Runs skill_tiers_fix.py, check_class_abilities.py, skill_loop_check.py."""
import sys, os, copy, struct, shutil, subprocess, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/iconjob', '/home/claude/iconjob/rd', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
import numpy as np, bntx3, bc7view, msbtx, personals
from bntxmerge import unsarc, textures, resarc
from install import lookup_ok, encode_rgba
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_pinpoint/'; os.makedirs(BK, exist_ok=True)
FS = ('GameData/Skill.bin', 'GameData/Person.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst', 'Layout/Textures/Icon_System.arc.zst')
for f in FS:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
H = {}; exec(open('/home/claude/p1rec/hidden_display_data.py').read()); D = [h for h in H if h[1] == 'Diego_arrow'][0]; ICON = D[6]
# icon
OUT = R + FS[4]; d, doff, s, e = unsarc(OUT); x = bytes(d[doff + s:doff + e]); T = textures(x); order = bntx3.str_order(x); nm = (ICON + '^q').encode(); old = {t.name: t for t in T}
img = np.clip(np.round(personals.DESIGNS[int(ICON[-2:])][1]()), 0, 255).astype(np.uint8); assert personals.DESIGNS[int(ICON[-2:])][0] == D[2]
if nm not in old:
    assert lookup_ok(x) and bntx3.build(T, x, order) == x
    base = old[b'IconSkill_Enemy^q']; bh = 1 << struct.unpack_from('<I', base.brti, 0x34)[0]; data = encode_rgba(img, bh); data += bytes(base.size - len(data))
    assert np.array_equal(np.array(bc7view.decode_rgba(data, 40, 40, bh), np.uint8), img)
    t = copy.copy(base); t.brti = bytearray(base.brti); t.name = nm; t.data = data; out = bntx3.build(T + [t], x, order + [nm]); assert lookup_ok(out)
    open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, doff, s, e, out)))
    d2, o2, s2, e2 = unsarc(OUT); assert [(q.name, bytes(q.data)) for q in textures(bytes(d2[o2 + s2:o2 + e2]))] == [(q.name, bytes(q.data)) for q in T + [t]]
# skills
A, B, C = 'SID_[e]FW_Pinpoint', 'SID_[e]FW_Pinpoint[付与]', 'SID_[e]FW_Pinpoint[効果]'; E = 'SID_[e]FW_Pinpoint[演出]'; V = 'SID_[e]FW_disp_Diego_arrow'
N, HL, HR = 'MSID_FW_Disp_Diego_arrow', 'MSID_H_FW_Disp_Diego_arrow', 'MSID_H_R_FW_Pinpoint'; NEW = [A, B, C, E, V]
S = SK(G + 'Skill.bin')
for new, src in ((A, 'SID_FW_P_覇気'), (B, 'SID_[e]囲いの矢[付与]'), (C, 'SID_[e]囲いの矢[効果]'), (E, 'SID_[e]囲いの矢[演出]'), (V, 'SID_[e]FW_disp_Diego')):
    if new not in S.rows: S.clone(src, new)
def flt(k, j, v): struct.pack_into('<f', S.K.data, S.o(k) + S.F[j][3], v)
def lst(k, j, v):
    if (S.get(k, j) or []) != v: (S.nested if v and isinstance(v[0], list) else S.strs)(k, j, v)
for k, h in ((A, HL), (B, HL), (C, HR), (E, HR), (V, HL)):
    S.sptr(k, 0, N); S.sptr(k, 2, h); S.sptr(k, 154, ICON); lst(k, 3, [])
for j, v in ((8, 0), (12, 0), (22, 0), (23, 0), (24, 0), (25, 0), (26, 3), (27, 1026), (28, 4), (29, 1)): S.num(A, j, v)
flt(A, 70, 1); flt(A, 71, .5); lst(A, 30, [['SID_弓']]); lst(A, 34, [[C]])
lst(B, 30, [['SID_弓']]); lst(B, 120, [C, E]); S.num(B, 37, 0xB03); S.num(B, 140, 12)
S.num(C, 85, 0); flt(C, 71, .5); S.num(C, 49, 1); S.num(C, 37, 3039)
S.save(G + 'Skill.bin')
P = SK(G + 'Person.bin'); f = P.get('PID_ディエゴ', 13)
if A not in f: P.strs('PID_ディエゴ', 13, f[:f.index('SID_[e]FW_disp_Diego')] + [A, B] + f[f.index('SID_[e]FW_disp_Diego'):] + [V]); P.save(G + 'Person.bin')
# text
TX = {N: (D[2], D[3], 'MSID_FW_Disp_Diego'), HL: (D[4], D[5], 'MSID_H_FW_Disp_Diego'), HR: ('Halves Avo.', '回避减半。', 'MSID_H_FW_Disp_Diego')}
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, v in TX.items():
        q = v[n].split('\n'); assert len(q) <= 3 and max(map(len, q)) <= (55, 24)[n] and (n == 0 or not any(c.isascii() and c.isalpha() for c in v[n])), v
        if l in M.labels: M.texts[M.labels[l]] = (v[n] + '\0').encode()
        else: M.add(l, (v[n] + '\0').encode(), v[2])
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
for c in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + c[0]] + c[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-260:])
X, Y = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin'); one = struct.unpack('<i', struct.pack('<f', 1))[0]; assert set(NEW) <= set(Y.rows) - set(X.rows)
print('new rows', set(Y.rows) - set(X.rows), '| old cells changed', sum(X.get(k, j) != Y.get(k, j) for k in X.rows if k for j in range(len(Y.F))))
for k in NEW: print(k, {Y.F[j][0] + '/%d' % j: Y.get(k, j) for j in range(len(Y.F)) if Y.get(k, j) not in (None, 0, '', [], one)})
U, W = SK(BK + 'GameData_Person.bin'), SK(G + 'Person.bin'); print([(k, W.F[j][0], W.get(k, j)) for k in W.rows if k for j in range(len(W.F)) if U.get(k, j) != W.get(k, j)])
