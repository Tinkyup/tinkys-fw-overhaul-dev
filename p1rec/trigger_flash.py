"""Owner 2026-12-07 ("yes turn the flash on for all , should have icons too"): every mod skill row with a Trigger % shows its name and icon when
it triggers. Skill.bin 表示 bits 0 + 1 (read only by the battle / map animation code; set on the game's own rolled rows) and an icon:
- SID_FW_ucls_* / SID_[e]FW_ucls_* with a stat roll (1016 stat, 1017 stat / 2): bits on; second halves get the icon of the shown half;
- EXTRA: Royal Guard, Raksha's Veil, Killing / Prestige Angle (effective part), the extra rolls of Makeshift and Menace.
Left alone, they already flash through a helper row: Python Technique, Direct Hit, FW_Peppe, FW_Credna_own.
Backup bak_flash/. Idempotent. Run after any script that rebuilds these rows (build_unit_class_abilities*.py, gladius_ucls.py ...)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_flash/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(F, BK + 'Skill.bin')
S = SK(F); V = SK('/home/claude/gd/x/GameData/Skill.bin')
rolled = lambda k: any(S.get(k, j) in (1016, 1017) for j in (23, 27))
EXTRA = {'SID_[e]FW_近衛[効果]': 'SID_FW_近衛', 'SID_[e]FW_近衛[護]': 'SID_FW_近衛', 'SID_[e]FW_Lyrah_veil': 'SID_[e]FW_disp_Lyrah',
         'SID_[e]FW_殺角[特効]': 'SID_FW_殺角', 'SID_[e]FW_P_殺角[特効]': 'SID_FW_P_殺角', 'SID_[e]業師（改）[幸運]': 'SID_業師＋',
         'SID_[e]業師（極）[幸運]': 'SID_業師＋＋', 'SID_[e]業師（極）[力]': 'SID_業師＋＋', 'SID_[e]威迫＋[速さ]': None}
T = {k: k.replace('SID_[e]FW', 'SID_FW') for k in S.rows if k and 'FW_ucls_' in k and rolled(k)}; T.update(EXTRA)
for k, m in T.items():
    assert k not in V.rows and rolled(k), k
    icon = S.get(m, 154) if m else 'IconSkill_SID_威迫＋' if '威迫' in k else None; assert icon, (k, m)
    if S.get(k, 154) != icon: S.sptr(k, 154, icon)
    if not S.get(k, 0): S.sptr(k, 0, S.get(m, 0)); S.sptr(k, 2, S.get(m, 2))
    S.num(k, 140, S.get(k, 140) | 3)
OK = ('ピュトーンの流儀', '直撃（', 'FW_Peppe', 'FW_Credna_own')
left = [k for k in S.rows if k and k not in V.rows and rolled(k) and S.get(k, 140) & 3 != 3 and not any(x in k for x in OK)]; assert not left, left
noicon = [k for k in T if not S.get(k, 154) or not S.get(k, 0)]; assert not noicon, noicon
S.save(F)
A, B = SK(BK + 'Skill.bin'), SK(F); d = [(k, j, A.get(k, j), B.get(k, j)) for k in B.rows for j in range(len(B.F)) if A.get(k, j) != B.get(k, j)]
assert {x[1] for x in d} <= {0, 2, 140, 154} and {x[0] for x in d} <= set(T)
print('rows', len(T), 'ucls', len(T) - len(EXTRA), 'units', len({k.split('ucls_')[1] for k in T if 'ucls_' in k}), 'display changes', sorted({(x[2], x[3]) for x in d if x[1] == 140}))
for x in d:
    if 'ucls' not in x[0]: print(x)
