"""Owner 2026-12-02: Solel's Part 1 spot moves from the Smyrnos / Solel temple street (キャラ_A1_1部, 23.8 / 73 / -185.8,
not reachable to talk) to the Summit (キャラ_A30_1部), in front of the two Part 1 gate guards 富裕区警備員4 / 5
(77.0 / 4.5 / 180.0 and 83.0 / 4.5 / 179.9, facing 2.1): Solel at 80.0 / 4.5 / 184.5, same facing. Same row scripts
(FW_周回, !キャラ配置済 ソレル, 自由行動, 月会話). Backup p1rec/Hub_000.before_solelsummit.bin. Idempotent."""
import struct
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('配置座標', 'y', 'z', '角度')}
assert [OFF[k] for k in ('配置座標', 'y', 'z', '角度')] == [80, 84, 88, 92], OFF
G1, G3 = 'キャラ_A1_1部', 'キャラ_A30_1部'
gu = [o for o in find_rows(G3, rs, 'PID_モブ_重装歩兵_男')]
assert len(gu) == 2 and [round(struct.unpack_from('<f', F.data, o + 80)[0], 1) for o in gu] == [77.0, 83.0]
if not find_rows(G3, rs, 'ソレル_FW'):
    old = find_rows(G1, rs, 'ソレル_FW'); assert len(old) == 1
    sc = get_scripts(old[0], sl); assert sc == [('フラグチェック', ['FW_周回']), ('!キャラ配置済', ['ソレル']), ('自由行動', []), ('月会話', [])], sc
    n = append_row(G3, rs, old[0])          # copied pointer slots to arrays are stale after the insert: rewrite them
    for r in (32, 40): F.ptr.pop(n + r, None)
    F.set_ptr(n + 32, ('s', 'PID_ソレル')); F.set_ptr(n + 40, ('s', 'ソレル_FW')); set_scripts(n, sl, sc)
    delete_rows(G1, rs, find_rows(G1, rs, 'ソレル_FW'))
n = find_rows(G3, rs, 'ソレル_FW'); assert len(n) == 1 and not find_rows(G1, rs, 'ソレル_FW'); n = n[0]
struct.pack_into('<4f', F.data, n + 80, 80.0, 4.5, 184.5, 2.1)
open(P, 'wb').write(F.encode())
F = IsFile(open(P, 'rb').read()); S = Schema(F)
n = find_rows(G3, rs, 'ソレル_FW')[0]
print(G3, [round(v, 1) for v in struct.unpack_from('<4f', F.data, n + 80)], s(n + 32), get_scripts(n, sl), 'A1 rows', len(find_rows(G1, rs, 'ソレル_FW')))
