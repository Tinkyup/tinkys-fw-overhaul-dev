"""Owner 2026-12-02: Mars's dragon form (class JID_FW_マーズ竜) had no class icon. Class icons are textures named by the
class ID in Layout/Textures/Icon_Job.arc (BNTX __Combined, 333 textures; JID_マーズ竜 and JID_マーズ竜_Clr exist).
Adds JID_FW_マーズ竜 and JID_FW_マーズ竜_Clr as byte copies of those two, appended after the 333 originals (indices kept).
The file's _DIC does not validate under the standard name-bit rule for any of the game's Japanese-named icon files
(Icon_Item, Icon_Skill, Icon_Job), so its 333 nodes are kept exactly (only their string offsets follow the moved string
table) and the two new entries get self-pointing nodes. Source: the user's dump (staged copy), never modified."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/iconjob')
from bntxmerge import unsarc, textures, resarc
import bntx3, copy
SRC = '/mnt/user-data/uploads/131072/romfs/Layout/Textures/Icon_Job.arc.zst'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Textures/Icon_Job.arc.zst'
d, doff, s, e = unsarc(SRC); x = bytes(d[doff + s:doff + e])
T = textures(x); order = bntx3.str_order(x)
# original dict nodes
da = struct.unpack_from('<Q', x, 0x38)[0]; n = struct.unpack_from('<I', x, da + 4)[0]; assert n == len(T)
def nm(off):
    ln = struct.unpack_from('<H', x, off)[0]; return x[off + 2:off + 2 + ln]
nodes = []
for i in range(n + 1):
    ref, l, r, k = struct.unpack_from('<iHHQ', x, da + 8 + 16 * i); nodes.append([ref, l, r, nm(k)])
assert [nd[3] for nd in nodes[1:]] == [t.name for t in T]
# sanity: rebuilding with the original nodes reproduces the file
assert bntx3.build(T, x, order, nodes=[list(v) for v in nodes]) == x, 'rebuild differs'
src = {t.name: t for t in T}
new = []
# owner 2026-12-06: Lyrah's dragon form (lyrah_dragon_data.py) JID_FW_ライラー竜 = the game's JID_ライラー竜_３部 icon; the game
# has no JID_ライラー竜_３部_Clr, so _Clr = JID_ライラー竜_オルヘル_Clr (the Orchel-route Lyrah dragon class; not viewed).
PAIRS = (('JID_マーズ竜', 'JID_FW_マーズ竜'), ('JID_マーズ竜_Clr', 'JID_FW_マーズ竜_Clr'),
         ('JID_ライラー竜_３部', 'JID_FW_ライラー竜'), ('JID_ライラー竜_オルヘル_Clr', 'JID_FW_ライラー竜_Clr'))
for a, b in PAIRS:
    t = copy.copy(src[a.encode()]); t.brti = bytearray(t.brti); t.name = b.encode(); new.append(t)
T2 = T + new
nodes2 = [list(v) for v in nodes]
for i, t in enumerate(new):
    idx = len(nodes2); nodes2.append([len(t.name) * 8, idx, idx, t.name])
out = bntx3.build(T2, x, order + [t.name for t in new], nodes=nodes2)
arc = resarc(d, doff, s, e, out)
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(arc))
# check: re-read, originals byte-identical (data), names and count
d2, doff2, s2, e2 = unsarc(OUT); y = bytes(d2[doff2 + s2:doff2 + e2]); T3 = textures(y)
assert len(T3) == len(T) + len(PAIRS)
for a, b in zip(T, T3): assert a.name == b.name and bytes(a.data) == bytes(b.data) and a.size == b.size
for (a, b), t in zip(PAIRS, T3[len(T):]): assert t.name.decode() == b and bytes(t.data) == bytes(src[a.encode()].data), b
print('textures', len(T3), [t.name.decode() for t in T3[len(T):]], 'data equal to their sources')
print('BRTD/RLT 4K aligned', struct.unpack_from('<I', y, 0x18)[0] % 0x1000 == 0, 'size', len(y))
