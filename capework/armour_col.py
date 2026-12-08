"""Horse and dark pegasus armour: cloth colliders ('col' user data) that follow the armour, so long capes rest on it.
Owner 2026-12-08: "check all units that have mounted class in their class ability pool and find any clipping into the mount and fix".
Measured on the game's files: the armours repeat the bare horse's colliders. The armour stands 0.02-0.15 above them over the rump
and nothing covers it behind z -0.76 (the armour ends at about z -1.0).
  Loc_C_HipCol   [0.37, 0.08] (CD_288: [0.32, 0.16]) -> wider and running backwards (negative length, as on the pegasi)
  Jnt_L/R_Hip    [0.22, +-0.3] -> radius 0.28 (armour flanks)
  CD_296 / 296f  Jnt_C_Spine2 [0.32, 0.22] -> radius 0.40 (Fianna's long skirt against the barding)
Two floats per collider, in place; a third value is kept. Source: the mod's CD_298 / 298m (backup in bak_armourcol/), the update's
romfs for the others. After any script that rewrites CD_298 / 298m (cavalier_*.py, glow_lines_colour.py): delete bak_armourcol/, run again.
Values picked with a small cloth model (neighbouring chains linked, hanging by gravity on the colliders), not the game's simulation.
Also here: CD_043y (Tobias, Part 3 outfit) gets Eshmel's cape values with cape_eshmel_grow.py."""
import sys, struct, zstandard, os, shutil, subprocess
sys.path.insert(0, '/home/claude/capework')
import skl, ud
SRC = '/mnt/user-data/uploads/131072/romfs/Character/CD/'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/'
BAK = '/home/claude/capework/bak_armourcol/'; os.makedirs(BAK, exist_ok=True)
A, B_ = (0.40, -0.25), (0.42, -0.35)
HIP = {'288': (0.37, -0.25), '289': B_, '290': (0.43, -0.35), '291': A, '292': B_, '293': B_, '298': (0.40, -0.10)}   # 298: longer ones made Eshmel's cape bunch up at the sides in the model
JOB = {}
for k, v in HIP.items():
    for m in (k, k + 'm'): JOB[m] = {'Loc_C_HipCol': v, 'Jnt_L_Hip': (0.28, 0.3), 'Jnt_R_Hip': (0.28, -0.3)}
for m in ('296', '296f'): JOB[m] = {'Jnt_C_Spine2': (0.40, 0.22)}
VAN = {'Jnt_L_Hip': (0.22, 0.3), 'Jnt_R_Hip': (0.22, -0.3), 'Jnt_C_Spine2': (0.32, 0.22)}
for m, new in JOB.items():
    fn = 'CD_%s.bfres.zst' % m; dst = OUT + m + '/' + fn; src = SRC + m + '/' + fn
    if m[:3] == '298':  # always from the backup; delete the backup first when another script changed CD_298 since
        src = BAK + fn
        if not os.path.exists(BAK + fn): shutil.copy2(dst, BAK + fn)
    d = skl.load(src); d0 = bytes(d); n = 0; log = []
    for b in skl.bones(d)[0]:
        if b['name'] not in new: continue
        for name, ty, v, dp in ud.userdata(d, b['off']):
            if name != 'col': continue
            w = new[b['name']]; old = VAN.get(b['name'], (0.32, 0.16) if m == '288' else (0.37, 0.08))
            assert ty == 1 and len(v) in (2, 3) and any(all(abs(x - y) < 1e-3 for x, y in zip(v, o)) for o in (old, w)), (m, b['name'], v)
            struct.pack_into('<2f', d, dp, *w); n += 1; log.append((b['name'], v[:2], '->', w))
    assert n == len(new), (m, n)
    diff = [i for i in range(len(d)) if d[i] != d0[i]]; assert len(d) == len(d0) and len(diff) <= 8 * n
    if diff or not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
    assert bytes(skl.load(dst)) == bytes(d); print(fn, 'bytes changed', len(diff), log)
r = subprocess.run(['python3', '/home/claude/capework/cape_eshmel_grow.py', SRC + '043y/CD_043y.bfres.zst', OUT + '043y/CD_043y.bfres.zst', '__Mt_'], check=True, capture_output=True, text=True)
print('CD_043y', r.stdout.splitlines()[-1])
