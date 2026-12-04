"""Owner 2026-12-04: "do the prestige skills have icons - they should be the same icon as their original skill".
The game takes a skill's icon from Skill.bin 表示アイコン (field 154); when that is empty it looks for the texture
IconSkill_<SID> (CHANGES "Icons for created skills"). Prestige rows are clones of their base, so the 45 whose base has
表示アイコン set already carry the same icon; the other 44 bases rely on IconSkill_<base SID>, which does not exist for the
prestige row's own SID (SID_FW_P_...), so those showed no icon.
This script: every prestige row (prestige_data.E) with no 表示アイコン gets 'IconSkill_' + its base SID, after checking that
texture name is in the game's Layout/Textures/Icon_Skill.arc (update 131072; names also kept in ICON_NAMES_CHECKED for runs
without the dump). Rows that already have one are left as they are (asserted equal to the base's).
Backup p1rec/bak_prestige_icons/Skill.bin (first run). Idempotent. Checks against the backup: only field 154 of those rows
changed, row count and skill numbers unchanged."""
import sys, os, shutil, re, struct, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from prestige_data import E
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_prestige_icons/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
ARC = '/mnt/user-data/uploads/131072/romfs/Layout/Textures/Icon_Skill.arc.zst'
if os.path.exists(ARC):
    d = zstandard.ZstdDecompressor().decompress(open(ARC, 'rb').read(), max_output_size=1 << 31)
    TEX = set(x.decode() for x in re.findall(rb'IconSkill_[^\x00-\x20]+?(?=[\x00-\x1f])', d))
else:
    TEX = None
S = SK(G + 'Skill.bin'); assert S.F[154][0] == '表示アイコン'
set_ = kept = 0
for e in E:
    sid, base = e[0], e[1]
    cur, bic = S.get(sid, 154), S.get(base, 154)
    if bic:
        assert cur == bic, (sid, cur, bic); kept += 1; continue
    want = 'IconSkill_' + base
    if TEX is not None: assert want in TEX, ('no texture', want)
    if cur != want: S.sptr(sid, 154, want)
    set_ += 1
S.save(G + 'Skill.bin')
# ---- checks against the backup
A, B = SK(BK + 'Skill.bin'), SK(G + 'Skill.bin')
assert list(A.rows) == list(B.rows)
num = lambda X, k: struct.unpack_from('<H', X.K.data, X.o(k) + 0x16)[0]
P = {e[0] for e in E}
for k in A.rows:
    if k is None: continue
    assert num(A, k) == num(B, k), k
    for j in range(len(A.F)):
        if (j == 154 and k in P): continue
        assert A.get(k, j) == B.get(k, j), (k, j)
for e in E:
    assert B.get(e[0], 154) == (A.get(e[1], 154) or 'IconSkill_' + e[1]), e[0]
print('prestige icons: set', set_, 'already from base', kept, 'textures checked' if TEX is not None else 'textures not checked (no dump)')
