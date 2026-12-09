"""Owner 2026-12-09: Cai's cape on the Ornius "is clipping a bit again. lift cai's cape a bit higher on ornius" (Caladrius is fine).
The Ornius class rides BD_270a (BD_270b white-feather Ornius); a rider's cape meets the bird's 'col' colliders only, not the armour.
Jnt_C_Hip / Jnt_C_Tail col (bird_col.py values) -> Hip [0.60, 0.15], Tail [0.36, 0.34] in BD_270a and BD_270b only. Cloth model, Cai
(CD_017y) on BD_270a, riding idle: hem about 9 cm higher, no cape vertex inside the bird (was 1.6-2.4 %). Floats in place; always from
the backup bak_orniuslift/ (the pack's files before this script)."""
import sys, struct, zstandard, os, shutil
sys.path.insert(0, '/home/claude/capework')
import skl, ud
NEW = {'Jnt_C_Hip': (0.60, 0.15), 'Jnt_C_Tail': (0.36, 0.34)}
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/BD/'; BK = '/home/claude/capework/bak_orniuslift/'; os.makedirs(BK, exist_ok=True)
for k in ('270a', '270b', '271a', '271b'):   # 271a / 271b: the armoured Ornius class (騎甲駝兵), added 2026-12-09 (owner: Cai's cape clipping with the saddle; model 1.6-3.4 % -> 0)
    fn = 'BD_%s.bfres.zst' % k; dst = OUT + k + '/' + fn
    if not os.path.exists(BK + fn): shutil.copy(dst, BK + fn)
    d = skl.load(BK + fn); d0 = bytes(d); B, _, _ = skl.bones(d); n = 0
    for b in B:
        if b['name'] in NEW:
            for name, ty, v, dp in ud.userdata(d, b['off']):
                if name == 'col':
                    assert ty == 1 and len(v) == 3; print(fn, b['name'], [round(x, 3) for x in v[:2]], '->', NEW[b['name']]); struct.pack_into('<2f', d, dp, *NEW[b['name']]); n += 1
    assert n == 2, (fn, n)
    diff = [i for i in range(len(d)) if d[i] != d0[i]]; assert len(d) == len(d0) and len(diff) <= 16, len(diff)
    open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d))); print(fn, 'bytes changed', len(diff))
