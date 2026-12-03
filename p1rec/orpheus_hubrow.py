"""Owner 2026-12-01 (Orpheus normal walking in Dagsion before joining): his own hub row オルフェウス_FW (Hub_000 配置) is
the only source of his data-form flag (asset flag SID_電子兵) but only ran on Fridays (曜日指定 金). With
orpheus_roam_code.py the random free-roam placement no longer takes him before he joins, so this row now runs every day:
the 曜日指定 金 script is replaced by !フラグチェック 加入_オルフェウス (his join variable; 0 before joining, read like the
row's other flag checks), so after joining the row never places him (normal look). Other scripts, flag, spot unchanged.
Backup: bak_orpheushubrow/Hub_000.bin. Idempotent."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude/p1rec')
src = open('/home/claude/p1rec/build_hub2.py').read().split("def append_row")[0]
exec(src)
BK = '/home/claude/p1rec/bak_orpheushubrow/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
rows = [o - 40 for o, (k, v) in F.ptr.items() if k == 's' and s(o) == 'オルフェウス_FW' and s(o - 8) == 'PID_オルフェウス']
assert len(rows) == 1, rows
row = rows[0]; sc = get_scripts(row, CH[1])
OLD = ('曜日指定', ['金']); NEW = ('!フラグチェック', ['加入_オルフェウス'])
before = [tuple((n, tuple(a))) for n, a in sc]
if OLD in [(n, a) for n, a in sc]:
    sc = [NEW if (n, a) == OLD else (n, a) for n, a in sc]
assert NEW in [(n, a) for n, a in sc] and OLD not in [(n, a) for n, a in sc], sc
set_scripts(row, CH[1], sc)
open(P, 'wb').write(F.encode())
# re-read and compare every row of every group with the backup: only this row's scripts may differ
from isfile import IsFile
A = IsFile(open(BK + 'Hub_000.bin', 'rb').read()); B = IsFile(open(P, 'rb').read())
print('row', row, 'scripts now', get_scripts(row, CH[1]))
