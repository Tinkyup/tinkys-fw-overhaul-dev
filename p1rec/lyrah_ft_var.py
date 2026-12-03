"""Owner 2026-12-02 (Lyrah as her own character PID_FW_ライラー): Variable.bin ファストトラベル_FW_ライラー (copy of the game's
ファストトラベル_ライラー, 条件 [[面識_FW_ライラー]] with 8-byte elements) inserted after ファストトラベル_ガブリエル (1359) with the
unused number 1360 (next game row 1363), section 限定, like the other added fast-travel rows (var_id_fix.py). Idempotent."""
import sys, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'
K = IsFile(open(G, 'rb').read()); S = Schema(K); i = S.inst[0]; t = S.types[i['type']]; rs = t['rs']; F = t['fields']; b0 = i['rows']
n = i['count']; names = [cell(K, b0 + rs * r, F[0]) for r in range(n)]
if 'ファストトラベル_FW_ライラー' in names: raise SystemExit('already there')
before = [[cell(K, b0 + rs * r, f) for f in F] for r in range(n)]
src = names.index('ファストトラベル_ライラー'); anc = names.index('ファストトラベル_ガブリエル')
num = lambda r: struct.unpack_from('<H', K.data, b0 + rs * r + 0x16)[0]
assert num(anc) == 1359 and num(anc + 1) == 1363
at = b0 + rs * (anc + 1); K.insert(at, rs)
t0 = b0 + rs * src; K.data[at:at + rs] = K.data[t0:t0 + rs]
for sl, v in list(K.ptr.items()):
    if t0 <= sl < t0 + rs: K.ptr[at + sl - t0] = v; K.slot_order.append(at + sl - t0)
K.set_ptr(at + F[0][3], ('s', 'ファストトラベル_FW_ライラー'))
J = [j for j, f in enumerate(F) if f[0] == '条件'][0]; a = at + F[J][3]
no = K.append(bytes(16)); inner = K.append(bytes(8)); K.set_ptr(inner, ('s', '面識_FW_ライラー'))
struct.pack_into('<HH', K.data, no, 1, 8); K.set_ptr(no + 8, ('d', inner)); struct.pack_into('<HH', K.data, a, 1, 16); K.set_ptr(a + 8, ('d', no))
struct.pack_into('<H', K.data, at + 0x16, 1360)
ah = i['at'] + (rs if i['at'] >= at else 0); struct.pack_into('<H', K.data, ah + 0x12, n + 1)
for r in range(n + 1): struct.pack_into('<H', K.data, b0 + rs * r + 0x10, r)
open(G, 'wb').write(K.encode())
K = IsFile(open(G, 'rb').read()); S = Schema(K); i = S.inst[0]
after = [[cell(K, b0 + rs * r, f) for f in F] for r in range(n + 1)]
assert after[:anc + 1] == before[:anc + 1] and after[anc + 2:] == before[anc + 1:]
nums = [struct.unpack_from('<H', K.data, b0 + rs * r + 0x16)[0] for r in range(n + 1)]
assert nums == sorted(nums) and len(set(nums)) == n + 1
sec = sorted(((l - b0) // rs, nm) for l, nm in K.labels if b0 <= l < b0 + rs * (n + 1))
print(after[anc + 1][:2], after[anc + 1][J], nums[anc:anc + 3], [s for s0, s in sec if s0 <= anc + 1][-1])
