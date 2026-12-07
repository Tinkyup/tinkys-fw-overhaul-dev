"""Installs bonds.py + personals.py (owner 2026-12-07): textures IconRD_B<nn>^q / IconRD_P<nn>^q appended to the mod's Icon_System.arc (from
bak_rdicons2/, i.e. the file install.py left; same method) and Skill.bin 表示アイコン:
1. display rows (配置確率 0xED): the design with the row's EN name; Herald of the Games = its own IconRD_161, Qi Mastery = the game's own
   IconSkill_SID_気の熟知; Rampage keeps the game's Rampage icon;
2. mod helper rows SID_[e]* with a name: the icon of the ability with the same EN name (class ability second halves, [h] / [効果] status rows,
   hidden effects). Status conditions (Beckoned) are left alone. Backups p1rec/bak_rdicons2/. Idempotent. Run after hidden_display.py."""
import sys, os, re, copy, shutil, struct, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/iconjob', '/home/claude/iconjob/rd', '/home/claude/work72']
import numpy as np, bntx3, bc7view, msbtx, bonds, personals
from bntxmerge import unsarc, textures, resarc
from install import lookup_ok, encode_rgba
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; BK = '/home/claude/p1rec/bak_rdicons2/'; os.makedirs(BK, exist_ok=True)
OUT = R + 'Layout/Textures/Icon_System.arc.zst'; G = R + 'GameData/Skill.bin'
for p in (OUT, G):
    if not os.path.exists(BK + os.path.basename(p)): shutil.copy(p, BK + os.path.basename(p))
NAME = {}; IMG = {}
for pre, D in (('B', bonds.DESIGNS), ('P', personals.DESIGNS)):
    for i, (n, f) in enumerate(D): assert n not in NAME, n; NAME[n] = 'IconRD_%s%02d' % (pre, i); IMG[NAME[n]] = np.clip(np.round(f()), 0, 255).astype(np.uint8)
d, doff, s, e = unsarc(BK + 'Icon_System.arc.zst'); x = bytes(d[doff + s:doff + e]); T = textures(x); order = bntx3.str_order(x)
assert lookup_ok(x) and bntx3.build(T, x, order) == x
old = {t.name: t for t in T}; base = old[b'IconSkill_Enemy^q']; bh = 1 << struct.unpack_from('<I', base.brti, 0x34)[0]; new = []
for n, img in IMG.items():
    nm = (n + '^q').encode(); assert nm not in old; data = encode_rgba(img, bh); data += bytes(base.size - len(data)); assert np.array_equal(np.array(bc7view.decode_rgba(data, 40, 40, bh), np.uint8), img)
    t = copy.copy(base); t.brti = bytearray(base.brti); t.name = nm; t.data = data; new.append(t)
out = bntx3.build(T + new, x, order + [t.name for t in new]); assert lookup_ok(out)
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, doff, s, e, out)))
d2, o2, s2, e2 = unsarc(OUT); T2 = textures(bytes(d2[o2 + s2:o2 + e2])); assert [(t.name, bytes(t.data)) for t in T2] == [(t.name, bytes(t.data)) for t in T + new]
S = SK(G); V = SK('/home/claude/gd/x/GameData/Skill.bin'); M = msbtx.Msbt(msbtx.raw(R + 'Msg/USen/Skill.msbt.zst'))
def en(k): l = S.get(k, 0); return re.sub(r'[\x00-\x1f]', '', M.texts[M.labels[l]].decode('utf8', 'replace')).strip() if l in M.labels else ''
mod = [k for k in S.rows if k and k not in V.rows]; want = {}; main = {}; used = set()
for k in mod:
    if S.get(k, 130) == 0xED:
        n = en(k); want[k] = {'Herald of the Games': 'IconRD_161', 'Qi Mastery': 'IconSkill_SID_気の熟知', 'Rampage': S.get(k, 154)}.get(n) or NAME[n]; main[n] = want[k]; used.add(n)
assert set(NAME) <= used, set(NAME) - used
for k in mod:
    if not k.startswith('SID_[e]') and S.get(k, 154) and en(k): main.setdefault(en(k), S.get(k, 154))
for k in mod:
    if k.startswith('SID_[e]') and k not in want and en(k) in main and S.get(k, 8) == 0 and '誘引' not in k and (S.get(k, 154) or S.get(k, 140) & 0x3B): want[k] = main[en(k)]
for k, v in want.items():
    if S.get(k, 154) != v: S.sptr(k, 154, v)
S.save(G); A, B = SK(BK + 'Skill.bin'), SK(G); ch = [k for k in B.rows if A.get(k, 154) != B.get(k, 154)]
assert all(A.get(k, j) == B.get(k, j) for k in B.rows for j in range(len(B.F)) if j != 154) and set(ch) <= set(want)
print('textures', len(T), '+', len(new), '| display rows', sum(B.get(k, 130) == 0xED for k in ch), '| helper rows', sum(B.get(k, 130) != 0xED for k in ch))
names = {t.name.decode() for t in T2}; vs = set(__import__('redesign').SK); assert all(v in vs or v + '^q' in names for v in want.values())
vi = {V.get(k, 154) or 'IconSkill_' + k for k in V.rows if k}; print('still a game icon:', sorted({(en(k), B.get(k, 154)) for k in mod if k.startswith('SID_[e]') and en(k) and B.get(k, 154) in vi and B.get(k, 140) & 0x3B and B.get(k, 154) is not None}))
