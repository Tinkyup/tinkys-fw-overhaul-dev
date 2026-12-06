"""Owner 2026-12-06 "Make sure they have proper icons": the three class growth paths (p1rec/class_paths.py rows
SID_FW_神鸵兵の道 / SID_FW_舞者の道 / SID_FW_鍛冶師の道) have no 表示アイコン, so the game looks for IconSkill_<SID>, which
did not exist (blank icon). This adds those three textures to Layout/Textures/Icon_Skill.arc (the mod did not ship this
archive before; source = the update's own file, never modified), built by path_icons.py: the vanilla path style (cream
picture on the brown stripes of IconSkill_SID_戦象兵の道 / 戦車兵の道) with the Caladrius mount head, a dancer and a hammer
taken from vanilla icons of the same style.
Also appends the redesigned ability icons from rd/install.py rd_textures() (--partial: only the batches that exist).
Each new texture = the BRTI of IconSkill_SID_戦象兵の道 (40x40 BC7 sRGB, same size 3072, one mip) with its own name and
data; appended after the 549 originals, which stay byte-identical; dictionary handled as add_mars_icon.py does (original
nodes kept, new entries self-pointing). Rebuilds from the source each run."""
import sys, struct, copy, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/iconjob']
from bntxmerge import unsarc, textures, resarc
import bntx3, path_icons
SRC = '/mnt/user-data/uploads/131072/romfs/Layout/Textures/Icon_Skill.arc.zst'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Textures/Icon_Skill.arc.zst'
d, doff, s, e = unsarc(SRC); x = bytes(d[doff + s:doff + e])
T = textures(x); order = bntx3.str_order(x)
da = struct.unpack_from('<Q', x, 0x38)[0]; n = struct.unpack_from('<I', x, da + 4)[0]; assert n == len(T)
def nm(off):
    ln = struct.unpack_from('<H', x, off)[0]; return x[off + 2:off + 2 + ln]
nodes = []
for i in range(n + 1):
    ref, l, r, k = struct.unpack_from('<iHHQ', x, da + 8 + 16 * i); nodes.append([ref, l, r, nm(k)])
assert [nd[3] for nd in nodes[1:]] == [t.name for t in T]
assert bntx3.build(T, x, order, nodes=[list(v) for v in nodes]) == x, 'rebuild differs'
src = {t.name: t for t in T}; base = src['IconSkill_SID_戦象兵の道'.encode()]
built = path_icons.build(); new = []
for name, (data, img, back, err) in built.items():
    assert name.encode() not in src and len(data) == base.size
    t = copy.copy(base); t.brti = bytearray(base.brti); t.name = name.encode(); t.data = data; new.append(t)
# redesigned ability icons (rd/install.py, owner 2026-12-06), after the three path icons
sys.path.insert(0, '/home/claude/iconjob/rd'); import install as rdi
for name, data in rdi.rd_textures('--partial' not in sys.argv):
    assert name.encode() not in src and len(data) == base.size
    t = copy.copy(base); t.brti = bytearray(base.brti); t.name = name.encode(); t.data = data; new.append(t)
T2 = T + new; nodes2 = [list(v) for v in nodes]
for t in new:
    idx = len(nodes2); nodes2.append([len(t.name) * 8, idx, idx, t.name])
out = bntx3.build(T2, x, order + [t.name for t in new], nodes=nodes2)
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, doff, s, e, out)))
# checks: re-read; originals byte-identical; new data as built; decodes back to the picture
d2, doff2, s2, e2 = unsarc(OUT); y = bytes(d2[doff2 + s2:doff2 + e2]); T3 = textures(y)
assert len(T3) == len(T) + len(new)
for a, b in zip(T, T3): assert a.name == b.name and bytes(a.data) == bytes(b.data) and a.size == b.size
for t, b in zip(new, T3[len(T):]): assert t.name == b.name and bytes(t.data) == bytes(b.data)
print('textures', len(T3), [(t.name.decode(), built[t.name.decode()][3]) for t in T3[len(T):] if t.name.decode() in built], '(name, max decode error)',
      'redesigned', len(new) - len(built))
