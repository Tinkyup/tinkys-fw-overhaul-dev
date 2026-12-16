"""Dual Wield: the tome strike shows the tome's own spell (owner 2026-12-15: "Dig deeper for dual wield, weave weapon attack with
tome attack"). Read in main.mem: the battle scene takes a unit's spell set (its cast aura, shot and hit effects, played by the
clip's Signal_Shoot through 0x10F23C0 -> 0x10D4C70 slot 2) from the AssetTable field 魔法 of the unit's look (0x1090FC0 stores it at
+0x2D60). Tomes give it through their own row [[AID_<tome>]] -> 魔法 Magic_<spell>, which only matches when the tome is equipped.
dw_spell_code.py adds the key 'FWDW_' + the Dual Wield tome's アセットフラグ to the unit's look keys while the unit holds
SID_[e]FW_双持[効果]. This script adds, for every legacy tome or white attack spell with an アセットフラグ whose last [[AID]]-only row has a 魔法,
one new last row [['FWDW_<AID>']] -> 魔法 = the same spell (no 武器色, so the weapon keeps its colour), in both AssetTable copies.
A later matching row wins field by field (0x7F1AC0), so these rows override the class's own 魔法 (e.g. WP_Javelin).
Template: an existing row holding only 条件 and 魔法 (as clothfix_rows.py). Backup bak_dwspell/; idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
from isfile import IsFile
from transplant import Merger
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_dwspell/'; os.makedirs(BK, exist_ok=True)
F = {'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin', 'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
I = SK(D + 'Mods/romfs/GameData/Item.bin'); IN = [f[0] for f in I.F]; ki, ai = IN.index('種類'), IN.index('アセットフラグ')
purpose = IN.index('用途')
assert (I.F[ki][3], I.F[purpose][3]) == (0x48, 0x49)
AIDS = sorted({I.get(k, ai) for k in I.rows if I.get(k, ai) and
               (I.get(k, ki) == 5 or (I.get(k, ki) == 6 and I.get(k, purpose) == 1))})
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k, P in F.items():
    if not os.path.exists(BK + k): shutil.copy(P, BK + k)
    if not os.path.exists(BK + k + '.before_white'): shutil.copy(P, BK + k + '.before_white')
    B = rows(SK(BK + k)); T0 = SK(BK + k); names = [f[0] for f in T0.F]; mi = names.index('魔法')
    NEW = []
    for aid in AIDS:
        src = [r for r in B if r[0] == [[aid]] and r[mi]]
        if src: NEW.append(([['FWDW_' + aid]], src[-1][mi]))
    added = 0
    existing = rows(SK(P))
    for cond, mag in NEW:
        if any(x[0] == cond and x[mi] == mag for x in existing): continue
        T = SK(P); R = rows(T); rs = T.t['rs']; m = T.i['count']
        tm = next(r for r in range(len(R)) if R[r][0] and R[r][mi] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(R[r]) if j not in (0, mi)))
        Merger(T.K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [T.i['rows'] + rs * tm], rs)
        U = SK.__new__(SK); U.K = T.K; U.reload(); U.log = []; U.rows = {'x': U.i['rows'] + rs * m}; U.nested('x', 0, cond); U.sptr('x', mi, mag); U.save(P); added += 1
    Z = rows(SK(P)); assert Z[:len(B)] == B and len(Z) == len(B) + len(NEW), (len(B), len(Z))
    assert all(any(x[0] == c and x[mi] == m for x in Z[len(B):]) for c, m in NEW)
    for z in Z[len(B):]: assert all(v in (0, None, [], '', 0.0) for j, v in enumerate(z) if j not in (0, mi)), z
    print(k, 'added now', added, 'total new', len(NEW), [(c[0][0], m) for c, m in NEW])
