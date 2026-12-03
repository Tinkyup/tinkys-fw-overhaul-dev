"""Owner 2026-12-01 ("move to a free spot"): Orpheus's row オルフェウス_FW (キャラ_A1_1部) stood on Dietrich's Tuesday spot
(-36.5, 73, -188.5), shared with Tialla (Wed) and Anatolia (Sun); since orpheus_hubrow.py made his row run every day, he
could stand on the same point as them. New spot: Fortuna's Part 3 spot in Dagsion (キャラISM_A1_3部, -106.7, 61, -148.7),
a group never active in Part 1; nearest Part 1 point (any Part 1 / part-less A1 character row, any month or chapter group,
any A1 Part 1 locator incl. the 98 free-roam spots ロケータ_A1_V自由行動_1部) is 2.7 away. Copies its 16 bytes
(x, y, z, facing); nothing else changes. Backup bak_orpheusspot/Hub_000.bin. Idempotent."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude/p1rec')
src = open('/home/claude/p1rec/build_hub2.py').read().split("def append_row")[0]
exec(src)
BK = '/home/claude/p1rec/bak_orpheusspot/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
rs = CH[0]
lo, c, b = grp('キャラISM_A1_3部')
srcrow = [b + rs * k for k in range(c) if s(b + rs * k + 32) == 'PID_フォトナ'
          and abs(struct.unpack_from('<f', F.data, b + rs * k + 80)[0] + 106.7) < 0.1]
assert len(srcrow) == 1, srcrow
lo, c, b = grp('キャラ_A1_1部')
row = [b + rs * k for k in range(c) if s(b + rs * k + 40) == 'オルフェウス_FW']
assert len(row) == 1, row
row = row[0]
F.data[row + 80: row + 96] = F.data[srcrow[0] + 80: srcrow[0] + 96]
open(P, 'wb').write(F.encode())
from isfile import IsFile
A = open(BK + 'Hub_000.bin', 'rb').read(); B = open(P, 'rb').read()
FA = IsFile(A); FB = IsFile(B)
diff = [i for i in range(min(len(FA.data), len(FB.data))) if FA.data[i] != FB.data[i]]
assert len(FA.data) == len(FB.data) and all(row + 80 <= i < row + 96 for i in diff), diff[:10]
assert FA.ptr.keys() == FB.ptr.keys() and all(FA.target(k) == FB.target(k) for k in FA.ptr)
print('Orpheus spot now', [round(v, 2) for v in struct.unpack_from('<4f', FB.data, row + 80)], 'bytes changed', len(diff))
