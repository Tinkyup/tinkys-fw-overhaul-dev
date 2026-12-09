"""Installs the restyled icons (owner 2026-12-09: "draw a matching custom one for Juggler / also all icons you designed are a bit too
cartoonish, can you redesign them to fit the existing icons' theme").
- Icon_System.arc: the pixel data of every mod icon texture is replaced in place, names / order / sizes unchanged:
  IconRD_000..163 (ability families, install.py), IconRD_B00..22 (bonds) and IconRD_P00..63 (personals, install2.py / pinpoint_arrow.py).
  Image = vdesigns.REDRAW[name]() for the 40 redrawn bond / personal subjects, else restyle.restyled(design) (shading, echo, bloom);
  an icon whose recorded paint calls don't replay exactly keeps its current image (listed).
- New texture IconRD_P64^q (Halvin's Juggler, vstyle.juggler), appended like install2.py (RGBA8 with IconSkill_Enemy^q's BRTI, whole
  _DIC rebuilt, every name checked to resolve). Its Skill.bin rows get the name through halvin_juggler.py (hidden_display_data.py icon).
- Class path icons (IconRD_Path*) are left as they are.
Backup p1rec/bak_restyle/ (first run). Idempotent: images are rebuilt from the design files each run.
ORDER: after install.py, install2.py and pinpoint_arrow.py (they write the old images); then p1rec/halvin_juggler.py."""
import sys, os, copy, shutil, struct, zstandard, numpy as np
sys.path[:0] = ['/home/claude', '/home/claude/iconjob', '/home/claude/iconjob/rd', '/home/claude/work72']
import bntx3, bc7view, bonds, personals, restyle, vdesigns, vstyle
from bntxmerge import unsarc, textures, resarc
from install import lookup_ok, encode_rgba, designs, tex_name
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; OUT = R + 'Layout/Textures/Icon_System.arc.zst'; BK = '/home/claude/p1rec/bak_restyle/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Icon_System.arc.zst'): shutil.copy(OUT, BK + 'Icon_System.arc.zst')
want = {}; kept = []
def put(name, fn, key):
    if key in vdesigns.REDRAW: img = vdesigns.REDRAW[key](); st = 'redrawn'
    else:
        img, st = restyle.restyled(fn)
        if st != 'ok': kept.append((name, key, st))
    want[name] = np.clip(np.round(np.asarray(img, float)), 0, 255).astype(np.uint8)
for k, fn in designs().items(): put(tex_name(k), fn, k)
for pre, D in (('B', bonds.DESIGNS), ('P', personals.DESIGNS)):
    for i, (n, f) in enumerate(D): put('IconRD_%s%02d' % (pre, i), f, n)
JUG = 'IconRD_P64'; want[JUG] = np.clip(np.round(vstyle.juggler()), 0, 255).astype(np.uint8)
d, doff, s, e = unsarc(BK + 'Icon_System.arc.zst'); x = bytes(d[doff + s:doff + e]); T = textures(x); order = bntx3.str_order(x)
assert lookup_ok(x) and bntx3.build(T, x, order) == x
byname = {t.name: t for t in T}; base = byname[b'IconSkill_Enemy^q']; bh = 1 << struct.unpack_from('<I', base.brti, 0x34)[0]
new = []; changed = 0
for n, img in want.items():
    nm = (n + '^q').encode(); data = encode_rgba(img, bh); data += bytes(base.size - len(data))
    assert np.array_equal(np.array(bc7view.decode_rgba(data, 40, 40, bh), np.uint8), img)
    if nm in byname:
        t = byname[nm]; assert len(t.data) == len(data), n; t.data = data; changed += 1
    else:
        assert n == JUG; t = copy.copy(base); t.brti = bytearray(base.brti); t.name = nm; t.data = data; new.append(t)
out = bntx3.build(T + new, x, order + [t.name for t in new]); assert lookup_ok(out)
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, doff, s, e, out)))
d2, o2, s2, e2 = unsarc(OUT); T2 = textures(bytes(d2[o2 + s2:o2 + e2])); assert [(t.name, bytes(t.data)) for t in T2] == [(t.name, bytes(t.data)) for t in T + new]
Z = {t.name: bytes(t.data) for t in textures(x)}; other = [t.name for t in T2 if t.name in Z and t.name.decode()[:-2] not in want and bytes(t.data) != Z[t.name]]
assert not other, other
nred = sum(1 for n in bonds.DESIGNS + personals.DESIGNS if n[0] in vdesigns.REDRAW)
print('textures', len(T), '+', len(new), '| replaced', changed, '| redrawn', nred, '| shading pass', changed - nred - len(kept), '| kept as before', len(kept))
for k in kept: print('  kept', k)
