"""Owner 2026-12-09: "dancer's path still looks kind of low res or pixelated", then "the arm is too straight . try a diiferent
dancing pose" / "ornius neck looks cut off which doesnt match the horse". path_icons.py v3 draws the dancer as vectors
(path_icons.dancer()) and continues the Ornius neck to the bottom edge (ornius_neck()). This puts both images into the shipped
Icon_System.arc in place: IconRD_PathDancer^q and IconRD_PathCaladrius^q (RGBA8, same size and layout as install.py wrote them);
every other texture byte-identical (checked).
ORDER: after install.py and restyle_install.py (restyle_install.py rebuilds from its own older backup, which holds the old dancer);
install.py itself also takes the new image from path_icons.build(). Backup p1rec/bak_pathdancer/Icon_System.arc.zst (first run);
idempotent."""
import sys, os, shutil, struct, zstandard, numpy as np
sys.path[:0] = ['/home/claude', '/home/claude/iconjob', '/home/claude/iconjob/rd', '/home/claude/work72']
import bntx3, bc7view, path_icons
from bntxmerge import unsarc, textures, resarc
from install import lookup_ok, encode_rgba
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; OUT = R + 'Layout/Textures/Icon_System.arc.zst'
BK = '/home/claude/p1rec/bak_pathdancer/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Icon_System.arc.zst'): shutil.copy(OUT, BK + 'Icon_System.arc.zst')
B = path_icons.build(); WANT = {b'IconRD_PathDancer^q': B['IconSkill_SID_FW_舞者の道'][1], b'IconRD_PathCaladrius^q': B['IconSkill_SID_FW_神鸵兵の道'][1]}
d, doff, s, e = unsarc(OUT); x = bytes(d[doff + s:doff + e]); T = textures(x); order = bntx3.str_order(x)
assert lookup_ok(x) and bntx3.build(T, x, order) == x
byname = {t.name: t for t in T}; NEW = {}; ch = []
for nm, img in WANT.items():
    t = byname[nm]; bh = 1 << struct.unpack_from('<I', t.brti, 0x34)[0]
    data = encode_rgba(img, bh); data += bytes(len(t.data) - len(data)); assert len(data) == len(t.data)
    assert np.array_equal(np.array(bc7view.decode_rgba(data, 40, 40, bh), np.uint8), img)
    if bytes(t.data) != data: ch.append(nm.decode())
    t.data = data; NEW[nm] = data
out = bntx3.build(T, x, order); assert lookup_ok(out)
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, doff, s, e, out)))
d2, o2, s2, e2 = unsarc(OUT); T2 = textures(bytes(d2[o2 + s2:o2 + e2]))
Z = {u.name: bytes(u.data) for u in textures(x)}
diff = [u.name for u in T2 if bytes(u.data) != NEW.get(u.name, Z[u.name])]; assert not diff and len(T2) == len(T), diff
print('replaced', ch or 'none (already current)', '| textures', len(T2))
