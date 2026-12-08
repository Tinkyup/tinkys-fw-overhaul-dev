"""Owner 2026-12-08: Cavalier mount "armor plates secondary, cloth secondary, glow primary, dissolve edge primary". CD_298 / CD_298m colour mask (Dress_CM): the cloth (red channel = first colour)
joins the plates (green channel = second colour): G = R + G, R = 0, all 12 mips, ASTC 8x8; every other byte of the files unchanged. Run after w_armor/armor_colour.py. Idempotent.
(The dissolve edge is in cavalier_glow.py; the rider's armour files 426 / 427 are not touched.) Previous models: git."""
import sys; sys.path.insert(0, '/home/claude/p1rec')
import numpy as np, bfresw as B
for c in ('298', '298m'):
    p = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/%s/CD_%s.bfres.zst' % (c, c); d = B.zread(p); _, o, n = B.bfres_bntx(d); x = d[o:o + n]
    t = next(t for t in B.bntx_parse(x)['texs'] if t.name.endswith(b'_CM')); assert t.fmt == 0x3406 and t.mips == 12 and x.count(t.data) == 1
    if B.astc_decode(B.level_blocks(t, 0))[..., 0].max() < 20: print(c, 'already done'); continue
    data = t.data; ref = []
    for lv in range(t.mips):
        im = B.astc_decode(B.level_blocks(t, lv)).astype(int).copy(); im[..., 1] = np.minimum(255, im[..., 0] + im[..., 1]); im[..., 0] = 0; ref.append(im)
        data = B.put_level_blocks(data, t, lv, B.astc_encode(im.astype(np.uint8)))
    q = o + x.find(t.data); new = d[:q] + data + d[q + len(data):]; assert len(new) == len(d) and new[:q] == d[:q] and new[q + len(data):] == d[q + len(data):]
    B.zwrite(p, new); e = B.zread(p); t2 = next(z for z in B.bntx_parse(e[o:o + n])['texs'] if z.name == t.name)
    print(c, 'mean abs err per mip', [round(float(np.abs(B.astc_decode(B.level_blocks(t2, lv)).astype(int) - ref[lv]).mean()), 2) for lv in range(t.mips)], 'R max', B.astc_decode(B.level_blocks(t2, 0))[..., 0].max(), 'G>127', round(float((ref[0][..., 1] > 127).mean()), 4))
