"""Owner 2026-12-14: "guard - change menu text to "Protect"". Renames the Shield Ally command in English (US; UK = US at
packaging): battle menu MID_BtlMenu_Skill_ShieldAlly and the skill name MSID_FW_ShieldAlly -> "Protect". CN (守护) unchanged.
Backup bak_protect/ (first run). In place, idempotent; shield_ally.py carries the same text so a rerun keeps it."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; BK = '/home/claude/p1rec/bak_protect/'
os.makedirs(BK, exist_ok=True)
ROWS = {'Skill': {'MSID_FW_ShieldAlly': 'Protect'}, 'System_Bmap': {'MID_BtlMenu_Skill_ShieldAlly': 'Protect'}}
C = zstandard.ZstdCompressor(level=19)
for fn, rows in ROWS.items():
    p = R + 'Msg/USen/%s.msbt.zst' % fn; b = BK + 'USen_%s.msbt.zst' % fn
    if not os.path.exists(b): shutil.copy(p, b)
    MB, _ = msbtx.load(p)
    for l, v in rows.items():
        MB.texts[MB.labels[l]] = v.encode() + b'\0'
    open(p, 'wb').write(C.compress(MB.encode()))
    # check against the backup: only the named labels changed
    O, _ = msbtx.load(b); N, _ = msbtx.load(p)
    assert set(O.labels) == set(N.labels)
    d = [l for l in N.labels if N.texts[N.labels[l]] != O.texts[O.labels[l]]]
    assert set(d) <= set(rows), d
    print(fn, 'changed:', d, [N.texts[N.labels[l]] for l in d])
