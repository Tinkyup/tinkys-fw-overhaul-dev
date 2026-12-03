"""Owner 2026-12-02 "you can make him roam": Orpheus's fixed Dagsion row オルフェウス_FW (Hub_000) is switched off; the
random free-roam placement places him instead (orpheus_roam_code.py no longer blocks him). The row already has
フラグチェック 進行_開始_ダグシオン大剣闘祭_開催; its '!フラグチェック 加入_オルフェウス' script becomes
'!フラグチェック 進行_開始_ダグシオン大剣闘祭_開催', so its checks can never all hold. Other rows unchanged.
Backup: bak_orpheushuboff/Hub_000.bin. Idempotent."""
import sys, os, shutil
sys.path.insert(0, '/home/claude/p1rec')
src = open('/home/claude/p1rec/build_hub2.py').read().split("def append_row")[0]
exec(src)
BK = '/home/claude/p1rec/bak_orpheushuboff/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
rows = [o - 40 for o, (k, v) in F.ptr.items() if k == 's' and s(o) == 'オルフェウス_FW' and s(o - 8) == 'PID_オルフェウス']
assert len(rows) == 1, rows
row = rows[0]; sc = get_scripts(row, CH[1])
FEST = '進行_開始_ダグシオン大剣闘祭_開催'
OLD = ('!フラグチェック', ['加入_オルフェウス']); NEW = ('!フラグチェック', [FEST])
assert ('フラグチェック', [FEST]) in sc
sc = [NEW if (n, a) == OLD else (n, a) for n, a in sc]
assert NEW in sc and OLD not in sc, sc
set_scripts(row, CH[1], sc)
open(P, 'wb').write(F.encode())
print('row', row, 'scripts now', get_scripts(row, CH[1]))
