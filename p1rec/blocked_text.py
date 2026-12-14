"""Owner 2026-12-14: "instead of "NO DAMAGE" it should show "BLOCKED" for all attacks blocked by this command" (Shield Ally /
Protect). Adds MID_Battle_Damage_Blocked to System_Bmap.msbt (attributes copied from MID_Battle_Damage_NoDamage): "Blocked!" in US
and CN (the pop-up font shows it in capitals, as "No Damage!" shows NO DAMAGE). CN: the game's own CN file has these combat pop-ups
in English (MID_Battle_Damage_NoDamage "No Damage!", _Critical "Critical!", _Miss "Miss!", _Guard "Guard!"; checked 2026-12-14), so
"Blocked!" follows the game's own wording there; the owner plays in CN and asked for BLOCKED. Used by blocked_code.py. UK = US.
Backup bak_blockedtext/ (first run). In place, idempotent."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; BK = '/home/claude/p1rec/bak_blockedtext/'
os.makedirs(BK, exist_ok=True)
L, LIKE = 'MID_Battle_Damage_Blocked', 'MID_Battle_Damage_NoDamage'
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = R + '%s/System_Bmap.msbt.zst' % lang; b = BK + '%s_System_Bmap.msbt.zst' % lang
    if not os.path.exists(b): shutil.copy(p, b)
    MB, _ = msbtx.load(p)
    x = b'Blocked!\0'
    if L in MB.labels: MB.texts[MB.labels[L]] = x
    else: MB.add(L, x, LIKE)
    open(p, 'wb').write(C.compress(MB.encode()))
    O, _ = msbtx.load(b); N, _ = msbtx.load(p)
    assert set(N.labels) - set(O.labels) <= {L} and set(O.labels) <= set(N.labels)
    assert all(N.texts[N.labels[l]] == O.texts[O.labels[l]] for l in O.labels)
    print(lang, L, N.texts[N.labels[L]])
