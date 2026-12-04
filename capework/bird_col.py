"""Ornius mounts (BD_270a/b, 271a/b, 272a/b and the armour CD_277 that repeats them): the cloth colliders a rider's cape
rests on are 'col' user data on Jnt_C_Hip [radius 0.37, length 0.05] and Jnt_C_Tail [0.21, 0.3]. The body with folded
wings and the tail fan are wider than that, so capes sink into the rump. Colliders enlarged (floats in place)."""
import sys, struct, zstandard, os, glob
sys.path.insert(0, '/home/claude/capework')
import skl, ud
NEW = {'Jnt_C_Hip': (0.49, 0.15), 'Jnt_C_Tail': (0.33, 0.34)}   # 0.66 covered the fan but was one wide dome: the cape slid off to one side
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/'
for p in sorted(glob.glob('/home/claude/capein/20990bc6-272b/*/BD_*.bfres.zst')) + ['/home/claude/capein/32c213f2-287/277/CD_277.bfres.zst']:
    d = skl.load(p); B, _, _ = skl.bones(d); n = 0
    for b in B:
        if b['name'] in NEW:
            for name, ty, v, dp in ud.userdata(d, b['off']):
                if name == 'col':
                    assert ty == 1 and len(v) == 3; struct.pack_into('<2f', d, dp, *NEW[b['name']]); n += 1
    assert n == 2, (p, n)
    fn = os.path.basename(p); kind, num = fn[:2], fn[3:].split('.')[0]
    dst = OUT + kind + '/' + num + '/' + fn; os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d))); print(fn, 'colliders', n, '->', dst[len(OUT):])
