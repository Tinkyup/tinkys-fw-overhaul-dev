"""Caladrius armour CD_287: the two long trailing straps (chains Mf_ left / Mt_ right, 1.8 m from the hip to behind the tail) are shortened
and stiffened (owner 2026-12-10, screenshot of Cai on Caladrius: the strap hangs through the bird's wing; "either make it shorter / or make it lie
on top of the saddle").
Mesh (bind pose, vtxw in place): every vertex whose strongest bone is in Mf_ / Mt_ is pulled toward the chain root along the root -> tip axis,
its distance along the axis x K. Bones unchanged. Stiffness (cloth_param[1]) of the roots Mf_00 / Mt_10: 0.07 -> STIFF.
Edits the mod's CD_287 (the 1.4 fan-collider file); always from its backup p1rec/bak_calstraps/CD_287.bfres.zst (first run copies it).
usage: python3 caladrius_straps.py [K] [STIFF]"""
import sys, os, re, shutil, struct, zstandard, numpy as np
sys.path[:0] = ['/home/claude/capework', '/home/claude/blendwork', '/home/claude/p1rec', '/mnt/c/Users/cheng/AppData/Local/Temp']
import skl, ud, vtxw, meshedit
K = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3; STIFF = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/287/CD_287.bfres.zst'; BK = '/home/claude/p1rec/bak_calstraps/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'CD_287.bfres.zst'): shutil.copy(P, BK + 'CD_287.bfres.zst')
d = bytearray(zstandard.ZstdDecompressor().decompress(open(BK + 'CD_287.bfres.zst', 'rb').read(), max_output_size=1 << 28)); d0 = bytes(d)
from gx import Body
b = Body('CD_287', BK + 'CD_287.bfres.zst'); W0 = b.W0
def wpos(n): M = W0[n] if isinstance(W0, dict) else W0[b.NM.index(n)]; return np.array(M[:3, 3], float)
S = vtxw.pos_slots(d); MB = meshedit.main_bone(d); tot = 0
for ch, root, tip in (('Mf_', 'Jnt_L_ClothCD1__Mf_00', 'Jnt_L_ClothCD1__Mf_03'), ('Mt_', 'Jnt_R_ClothCD1__Mt_10', 'Jnt_R_ClothCD1__Mt_13')):
    R = wpos(root); u = wpos(tip) - R; u /= np.linalg.norm(u)
    for n, slot in S.items():
        if n not in MB: continue
        sel = np.nonzero(np.array(['__' + ch in x for x in MB[n]]))[0]
        if not len(sel): continue
        p = vtxw.get_pos(d, slot); q = p.copy(); t = (p[sel] - R) @ u; q[sel] = p[sel] - np.outer(np.clip(t, 0, None) * (1 - K), u)
        vtxw.set_pos(d, slot, q, sel); tot += len(sel); print(ch, n, 'vertices', len(sel), 'length along axis %.2f -> %.2f' % (t.max(), t.max() * K))
B, _, _ = skl.bones(d); bn = {x['name']: x for x in B}
for r in ('Jnt_L_ClothCD1__Mf_00', 'Jnt_R_ClothCD1__Mt_10'):
    k = 0
    for name, ty, v, dp in ud.userdata(d, bn[r]['off']):
        if name == 'cloth_param': print(r, 'cloth_param', [round(x, 3) for x in v], '-> stiffness', STIFF); struct.pack_into('<f', d, dp + 4, STIFF); k += 1
    assert k == 1, (r, k)
assert len(d) == len(d0); print('vertices moved', tot, '| bytes changed', sum(1 for i in range(len(d)) if d[i] != d0[i]))
open(P, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
