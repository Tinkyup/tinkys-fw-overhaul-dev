"""Battle EXP screen: level number drawn smaller (owner 2026-12-07: "the level number is also overflowing next to the exp
bar", screenshot of the post-battle EXP window, "L108 ... 还差 82").
Found: Battle.arc blyt/Battle_Exp.bflyt part L_Lv (scale 1.16) = layout Battle_Exp_StatusNum (used by no other layout);
its text pane T_Lv_Num (box 79 x 84, origin centre, font size 39.2 x 56.0) is sized for 2 digits, so 3-digit levels run
past it toward the EXP gauge L_Lv_Gauge. The pane's scale can't be used: anim Battle_Exp_StatusNum_LvUp (FLPA on
T_Lv_Num) animates it 1.0 -> 1.4 -> 1.0 and would reset it after the first level-up. So the font size is changed:
txt1 +0x70 / +0x74 (font size x / y) -> FS x the vanilla values. Text stays centred in its box (origin 0).
The mod had no Battle.arc: the update's romfs Layout/Battle.arc.zst is the base (also the backup p1rec/bak_explv/, first
run); same-size in-place edit; idempotent; diff vs the base: only those 8 bytes."""
import sys, os, struct, shutil, zstandard
sys.path.insert(0, '/home/claude/exefs'); import sarc, bflyt
FS = 0.8
VAN = '/mnt/user-data/uploads/131072/romfs/Layout/Battle.arc.zst'
Z = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Battle.arc.zst'; BK = '/home/claude/p1rec/bak_explv/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Battle.arc.zst'): shutil.copy(VAN, BK + 'Battle.arc.zst')
if not os.path.exists(Z): shutil.copy(BK + 'Battle.arc.zst', Z)
D = zstandard.ZstdDecompressor()
orig = D.decompress(open(BK + 'Battle.arc.zst', 'rb').read(), max_output_size=500_000_000)
d = bytearray(D.decompress(open(Z, 'rb').read(), max_output_size=500_000_000))
NAME = 'blyt/Battle_Exp_StatusNum.bflyt'
ents, _, _ = sarc.parse(bytes(d)); n, h, s, e = next(x for x in ents if x[0] == NAME)
b = bytes(d[s:e])
hits = [p for m, p, sz in bflyt.sections(b) if m == 'txt1' and b[p + 0xc:p + 0x24].split(b'\0')[0] == b'T_Lv_Num']
assert len(hits) == 1; p = hits[0]
assert b[p + 9] == 0 and tuple(round(v) for v in struct.unpack_from('<ff', b, p + 0x4c)) == (79, 84)
f32 = lambda v: struct.unpack('<f', struct.pack('<f', v))[0]
VX, VY = f32(39.2), 56.0
assert struct.unpack_from('<ff', b, p + 0x70) in [(VX, VY), (f32(VX * FS), f32(VY * FS))], struct.unpack_from('<ff', b, p + 0x70)
struct.pack_into('<ff', d, s + p + 0x70, VX * FS, VY * FS)
assert len(d) == len(orig)
diff = [i for i in range(len(d)) if d[i] != orig[i]] if d != orig else []
assert all(s + p + 0x70 <= i < s + p + 0x78 for i in diff), diff[:10]
open(Z, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
chk = D.decompress(open(Z, 'rb').read(), max_output_size=500_000_000); e2, _, _ = sarc.parse(chk)
x = next(q for q in e2 if q[0] == NAME)
print('T_Lv_Num font size', struct.unpack_from('<ff', chk, x[2] + p + 0x70), 'bytes changed vs vanilla', len(diff))
