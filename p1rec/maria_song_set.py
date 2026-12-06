"""Owner 2026-12-06: "when she uses songs with weapons equipped, the animation does not fire (with nothing but moonstone
equipped, the animation works as usual)".
Cause (data): her song plays BlazeArts1, which only the battle AnimSet row AB_104FA_W0 maps ('&' -> AB_104FA_W0_BlazeArts1,
BlazeArts2 '&BlazeArts1' on the 冥将 row; update romfs: BlazeArts1 exists only in Animation/AB/104FA/W0). Since 1.8.3 the
AssetTable row listing AB_104FA_W0 is gated to magic / nothing equipped (outfit_alt_data.py MARIA_CASTOR), so with a
weapon no listed set has BlazeArts1.
Fix (AnimSet.bin, backup p1rec/AnimSet.before_mariasongset.bin): new row AB_104cFA_W0 (兵種名 マリア女歌), a clone of
AB_104FA_W0 with every slot empty except BlazeArts1 = BlazeArts2 = AB_104FA_W0_BlazeArts1 (explicit clip name, the form
the game's rows use for other sets' clips). outfit_alt_data.py lists it on her ungated head rows, so the song clip is
found with any weapon while her idles stay gated. Idempotent; diffs against the backup."""
import sys, os, shutil, struct
sys.path[:0] = ['/home/claude/work72', '/home/claude', '/home/claude/gd']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/AnimSet.before_mariasongset.bin'
if not os.path.exists(BK): shutil.copy(G + 'AnimSet.bin', BK)
SRC, NEW, CLIP = 'AB_104FA_W0', 'AB_104cFA_W0', 'AB_104FA_W0_BlazeArts1'
A = SK(G + 'AnimSet.bin'); FN = {f[0]: j for j, f in enumerate(A.F)}
assert A.get(SRC, FN['BlazeArts1']) == '&', A.get(SRC, FN['BlazeArts1'])
KEEP = {FN['兵種名']: 'マリア女歌', FN['BlazeArts1']: CLIP, FN['BlazeArts2']: CLIP}
if NEW not in A.rows:
    A.clone(SRC, NEW); o = A.o(NEW)
    for j, f in enumerate(A.F):
        if f[1] != 'string': continue
        if j in KEEP: A.sptr(NEW, j, KEEP[j])
        else: A.K.ptr.pop(o + f[3], None); A.K.data[o + f[3]:o + f[3] + 8] = bytes(8)
    A.save(G + 'AnimSet.bin')
A = SK(G + 'AnimSet.bin'); B = SK(BK)
got = {A.F[j][0]: A.get(NEW, j) for j in range(len(A.F)) if A.F[j][1] == 'string' and A.get(NEW, j) not in (None, '')}
assert got == {A.F[j][0]: v for j, v in KEEP.items()}, got
assert [k for k in A.rows if k != NEW] == list(B.rows)
for k in B.rows:
    for j in range(len(B.F)): assert A.get(k, j) == B.get(k, j), (k, B.F[j][0])
print(NEW, got)
