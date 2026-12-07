"""Owner 2026-12-07: "solel is not spawning in part 3 like lyrah and gladius". Lyrah / Gladius stand in キャラ_A1_1部
(those rows show in Part 3 too); Solel's row was moved to the Summit group キャラ_A30_1部 (solel_summit.py), which Part 3
does not use: the Summit has its own Part 3 group キャラ_A30_3部 with the same two gate guards at the same spots
(77.0 / 83.0, 4.5, 180). Here: a copy of his row (same spot 80.0 / 4.5 / 184.5, facing 2.1, same scripts: FW_周回,
!キャラ配置済 ソレル, 自由行動, 月会話) is appended to キャラ_A30_3部, label ソレル_FW3部. The Part 1 row stays.
Backup p1rec/Hub_000.before_solelp3.bin. Idempotent."""
import struct, os, shutil
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
BK = '/home/claude/p1rec/Hub_000.before_solelp3.bin'
if not os.path.exists(BK): shutil.copy(P, BK)
rs, sl = CH
G1, G3 = 'キャラ_A30_1部', 'キャラ_A30_3部'
gu = find_rows(G3, rs, 'PID_モブ_重装歩兵_男')
assert sorted(round(struct.unpack_from('<f', F.data, o + 80)[0], 1) for o in gu) == [77.0, 83.0]
src = find_rows(G1, rs, 'ソレル_FW'); assert len(src) == 1
SC = [('フラグチェック', ['FW_周回']), ('!キャラ配置済', ['ソレル']), ('自由行動', []), ('月会話', [])]
assert get_scripts(src[0], sl) == SC
if not find_rows(G3, rs, 'ソレル_FW3部'):
    n = append_row(G3, rs, src[0])
    for r in (32, 40): F.ptr.pop(n + r, None)
    F.set_ptr(n + 32, ('s', 'PID_ソレル')); F.set_ptr(n + 40, ('s', 'ソレル_FW3部')); set_scripts(n, sl, SC)
    struct.pack_into('<4f', F.data, n + 80, 80.0, 4.5, 184.5, 2.1)
    open(P, 'wb').write(F.encode())
F = IsFile(open(P, 'rb').read()); S = Schema(F)
n = find_rows(G3, rs, 'ソレル_FW3部'); assert len(n) == 1; n = n[0]
print(G3, [round(v, 1) for v in struct.unpack_from('<4f', F.data, n + 80)], s(n + 32), s(n + 40), get_scripts(n, sl),
      'A30_1部 row', len(find_rows(G1, rs, 'ソレル_FW')))
