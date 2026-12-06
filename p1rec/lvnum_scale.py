"""Level number drawn smaller (owner 2026-12-06: 3-digit levels are too big for the UI and cover other words; "Unit info view
for example. Scale it down a bit").
Common.arc blyt/Common_UnitInfoLv.bflyt is the level part ("Lv" title T_Title, number L_Num = Common_StatusNum, gauge
L_Gauge). It is used for the level on the unit info pages (Common_UnitInfoFull / Common_UnitInfo / Common_UnitInfoSimple /
Common_UnitInfoStatus L_LvGroup), the map unit window (Battle_UnitInfoSimple L_Lv), the unit command menu
(Common_UnitCommand L_Lv), Battle_CmdBtl_ActionUnit, the before/after compare (Common_UnitInfoLv_BeforAfter) and others;
only Common.arc holds it. The parents' overrides of L_Num set its position only (basic usage flag 8 = translate, 16 = size;
no scale), so the part's own scale applies everywhere. Common_StatusNum itself (also used for stats) is not touched.
Change: L_Num pane scale (pane +0x44 / +0x48) 1.0 x 1.0 -> SC x SC. Origin is the centre (pane +0x9 = 0), so the number
shrinks toward the middle of its box. Same-size in-place edit of the archive; backup p1rec/bak_lvscale/Common.arc.zst
(first run); idempotent; diffs against the backup (only those 8 bytes may differ)."""
import sys, os, struct, shutil, zstandard
sys.path.insert(0, '/home/claude/exefs'); import sarc, bflyt
SC = 0.9
Z = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Common.arc.zst'; BK = '/home/claude/p1rec/bak_lvscale/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Common.arc.zst'): shutil.copy(Z, BK + 'Common.arc.zst')
D = zstandard.ZstdDecompressor()
orig = D.decompress(open(BK + 'Common.arc.zst', 'rb').read(), max_output_size=500_000_000)
d = bytearray(D.decompress(open(Z, 'rb').read(), max_output_size=500_000_000))
NAME = 'blyt/Common_UnitInfoLv.bflyt'
ents, _, _ = sarc.parse(bytes(d)); n, h, s, e = next(x for x in ents if x[0] == NAME)
b = bytes(d[s:e]); hits = [p for m, p, sz in bflyt.sections(b) if m == 'prt1' and b[p + 0xc:p + 0x24].split(b'\0')[0] == b'L_Num']
assert len(hits) == 1; p = hits[0]
assert b[p + 9] == 0, 'origin'
assert struct.unpack_from('<ff', b, p + 0x4c) == (136.0, 40.0)
F32 = struct.unpack('<f', struct.pack('<f', SC))[0]
OLD = [struct.unpack('<f', struct.pack('<f', v))[0] for v in (0.8,)]   # earlier value (owner 2026-12-06: 0.8 -> 0.9)
assert struct.unpack_from('<ff', b, p + 0x44) in [(1.0, 1.0), (F32, F32)] + [(v, v) for v in OLD]
struct.pack_into('<ff', d, s + p + 0x44, SC, SC)
assert len(d) == len(orig)
diff = [i for i in range(len(d)) if d[i] != orig[i]] if d != orig else []
assert all(s + p + 0x44 <= i < s + p + 0x4c for i in diff), diff[:10]
open(Z, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
chk = D.decompress(open(Z, 'rb').read(), max_output_size=500_000_000); e2, _, _ = sarc.parse(chk)
x = next(q for q in e2 if q[0] == NAME)
print('L_Num scale', struct.unpack_from('<ff', chk, x[2] + p + 0x44), 'bytes changed vs backup', len(diff))
