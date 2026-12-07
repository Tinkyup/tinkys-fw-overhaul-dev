"""Owner 2026-12-04: prestige personal abilities (design/prestige_abilities.md; entries in prestige_data.py).
For each entry:
- Skill.bin: the prestige row = a clone of its base (the unit's top tier) with new name / help labels MSID_FW_P_<n> /
  MSID_H_FW_P_<n> and the entry's edits. 習得優先: base 0 -> base 1 and prestige 2; otherwise prestige = base + 1. The
  tier scripts (skill_tiers_fix.py -> skill_number_fix.py, family key skill_family.famkey) then place and number the
  prestige row right after its base, so the game (0x6ff7c0 family walk, 0x8535ac unit skill add) replaces the base
  with it on the unit instead of stacking.
- Growth.bin: a row at Lv 100 (prestige_data.LV) in the unit's learnset (bytes of the list's last row; new row id =
  highest id in the file + 1; rows renumbered).
- Skill.msbt USen / CNzh: name + help (limits checked: 3 lines, 55 / 24 characters; no Latin letters in CNzh).
Backups p1rec/bak_prestige/ (first run). Idempotent (existing rows / labels are updated in place). Runs skill_tiers_fix.py
and check_class_abilities.py afterwards."""
import sys, os, shutil, struct, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
import msbtx
from prestige_data import E, LV
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
BK = '/home/claude/p1rec/bak_prestige/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'GameData/Growth.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
# ---- text checks first
for e in E:
    sid, base, lid, en, enh, cn, cnh, ed = e
    for txt, lim in ((en, 55), (enh, 55), (cn, 24), (cnh, 24)):
        ls = txt.split('\n'); assert len(ls) <= 3 and max(len(l) for l in ls) <= lim, (sid, txt)
    assert not any(c.isascii() and c.isalpha() for c in (cn + cnh).replace('HP', '')), ('English in CNzh', sid)   # 'HP': the game's own CN term
# ---- learnset of each unit: an entry names the PID (or the LID directly)
PP = SK(G + 'Person.bin')
def lid_of(x):
    if x.startswith('LID_'): return x
    ls = [l for l in (PP.get(x, 12) or []) if l != 'LID_汎用']; assert len(ls) == 1, (x, ls); return ls[0]
E = [(e[0], e[1], lid_of(e[2])) + tuple(e[3:]) for e in E]
# ---- Skill
S = SK(G + 'Skill.bin')
assert [S.F[j][0] for j in (0, 2, 3, 12, 22, 23, 24, 25, 57, 58, 61, 63, 76)] == \
    ['名前', 'ヘルプ', '引数0', '習得優先', '対象', '引数１', '比較', '引数２', '物攻', '魔攻', '命中', '必殺', '力']
TAG = {e[0]: 'FW_P_' + ''.join(c for c in e[3].replace('Prestige ', '') if c.isalnum()) for e in E}   # msbt labels must be ASCII
assert len(set(TAG.values())) == len(TAG), 'duplicate label'
lab = lambda sid: TAG[sid]
HELPERS = []
BASELAB = []; BASELAB_OLD = {}
FAMILY_BASE = {e[0]: e[1] for e in E}
def add_alt(row, j, alt):   # data[,] field: add one alternative (outer list = any of)
    cur = S.get(row, j) or []
    if alt not in cur: S.nested(row, j, cur + [alt])
def apply(sid, P, ed):
    for x in ed:
        # list / value fields are rewritten only when they differ: each write appends a new array (re-runs stay byte-identical)
        if x[0] == 'num': S.num(sid, x[1], x[2])
        elif x[0] == 'strs':
            if (S.get(sid, x[1]) or []) != x[2]: S.strs(sid, x[1], x[2])
        elif x[0] == 'nested':
            if (S.get(sid, x[1]) or []) != x[2]: S.nested(sid, x[1], x[2])
        elif x[0] == 'req':
            if (S.get(sid, 30) or []) != x[1]: S.nested(sid, 30, x[1])
        elif x[0] == 'val':
            if (S.get(sid, 39) or []) != [struct.pack('<h', x[1]).hex()]: S.val(sid, x[1])
        elif x[0] == 'flt':
            assert S.F[x[1]][1] == 'float', x; struct.pack_into('<f', S.K.data, S.o(sid) + S.F[x[1]][3], x[2])
        elif x[0] == 'str':   # string field (e.g. 154 表示アイコン); written only when it differs
            assert S.F[x[1]][1] == 'string', x
            if S.get(sid, x[1]) != x[2]: S.sptr(sid, x[1], x[2])
        elif x[0] == 'trig_off':
            S.num(sid, 22, 3); S.num(sid, 23, 0); S.num(sid, 24, 0); S.num(sid, 25, 0)
        elif x[0] == 'trig2_off':
            S.num(sid, 26, 3); S.num(sid, 27, 0); S.num(sid, 28, 0); S.num(sid, 29, 0)
        elif x[0] == 'clr':
            a = S.o(sid) + S.F[x[1]][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
        elif x[0] == 'helper':   # ('helper', src, new, edits): hidden helper row of the prestige ability
            _, src, new, hed = x; assert src in S.rows, src
            if new not in S.rows: S.clone(src, new)
            S.num(new, 8, 0); S.num(new, 12, 0)
            S.sptr(new, 0, 'MSID_' + lab(P)); S.sptr(new, 2, 'MSID_H_' + lab(P))
            apply(new, P, hed); HELPERS.append(new)
        elif x[0] == 'base_label':   # the base gets its own name label (same text): its name was shared with another family
            b_, new = FAMILY_BASE[P], 'MSID_' + x[1]; cur = S.get(b_, 0)
            if cur != new: BASELAB_OLD[new] = cur; S.sptr(b_, 0, new)
            BASELAB.append(new)
        elif x[0] == 'disable':  # an old helper that could stay on the unit: off once the prestige row is owned
            add_alt(x[1], 31, [P])
        else: raise ValueError(x)
for sid, base, lid, en, enh, cn, cnh, ed in E:
    assert base in S.rows, base
    if sid not in S.rows: S.clone(base, sid)
    S.sptr(sid, 0, 'MSID_' + lab(sid)); S.sptr(sid, 2, 'MSID_H_' + lab(sid))
    apply(sid, sid, ed)
    if not S.get(base, 154) and S.get(sid, 154) != 'IconSkill_' + base: S.sptr(sid, 154, 'IconSkill_' + base)   # base icon by SID (prestige_icons.py)
    bp = S.get(base, 12)
    if bp == 0: S.num(base, 12, 1); bp = 1
    S.num(sid, 12, bp + 1)
    for r in list(S.rows):   # lower tiers switched off by the base (e.g. 弓姫 / 弓姫＋ by 弓姫＋＋) are switched off by the prestige too
        if r != sid and [base] in (S.get(r, 31) or []): add_alt(r, 31, [sid])
S.save(G + 'Skill.bin')
# ---- Growth (learnset rows at LV)
K = IsFile(open(G + 'Growth.bin', 'rb').read()); RS = 72
name = lambda n: K.pstr(n) if not isinstance(n, str) else n
def hdr(l): return next(lo for lo, n in K.labels if name(n) == l)
def rows(l):
    a = hdr(l); return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 0x20)[1]
def allids():
    out = []
    for lo, n in K.labels:
        if name(n).startswith('LID_'):
            a, c, b = rows(name(n)); out.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
            out += [struct.unpack_from('<H', K.data, b + RS * i + 0x16)[0] for i in range(c)]
    return out
added = 0
for sid, base, lid, en, enh, cn, cnh, ed in E:
    a, c, b = rows(lid)
    if sid in [K.target(b + RS * i + 40)[1] for i in range(c)]: continue
    src = b + RS * (c - 1); ROW = bytearray(K.data[src:src + RS]); end = b + RS * c
    ROW[0x20] = LV; ROW[0x21] = 0; ROW[0x22] = 0; gid = max(allids()) + 1; struct.pack_into('<H', ROW, 0x16, gid)
    K.insert(end, RS); K.data[end:end + RS] = ROW
    K.set_ptr(end + 8, ('s', lid)); K.set_ptr(end + 40, ('s', sid)); K.ptr.pop(end + 0x40, None)
    a, c2, b = rows(lid); struct.pack_into('<H', K.data, a + 0x12, c + 1)
    for i in range(c + 1): struct.pack_into('<H', K.data, b + RS * i + 0x10, i)
    added += 1
open(G + 'Growth.bin', 'wb').write(K.encode())
# ---- text
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for nl in BASELAB:   # new base name label: same text and template as the label it replaces (first run only)
        if nl not in M.labels: ol = BASELAB_OLD[nl]; M.add(nl, M.texts[M.labels[ol]], ol)
    for sid, base, lid, en, enh, cn, cnh, ed in E:
        for l, txt, tmpl in (('MSID_' + lab(sid), en if lang == 'USen' else cn, S.get(base, 0)),
                             ('MSID_H_' + lab(sid), enh if lang == 'USen' else cnh, S.get(base, 2))):
            b_ = txt.encode() + b'\0'
            if l in M.labels: M.texts[M.labels[l]] = b_
            else: M.add(l, b_, tmpl)
    blob = C.compress(M.encode()); open(p, 'wb').write(blob)   # encode first: open() truncates
# ---- tiers + checks
r = subprocess.run([sys.executable, '/home/claude/p1rec/skill_tiers_fix.py'], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
print(r.stdout.strip().split('\n')[-3:])
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', R], capture_output=True, text=True); print(r.stdout.strip()[-200:])
S2 = SK(G + 'Skill.bin'); num = lambda k: struct.unpack_from('<H', S2.K.data, S2.o(k) + 0x16)[0]
for h in HELPERS: assert S2.get(h, 12) == 0 and S2.get(h, 8) == 0, h
for sid, base, *_ in E:
    assert num(sid) == num(base) + 1 and S2.get(sid, 12) == S2.get(base, 12) + 1, (sid, num(sid), num(base))
print('prestige rows', len(E), 'helpers', len(set(HELPERS)), 'learnset rows added', added, 'Lv', LV)
