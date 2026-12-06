"""Owner 2026-12-06: "Only in 000 slot, replace one of nydine's equipped art to be lightning axe". Caladrius Nydine equips
Barging Order, Power Spike, War Master's Strike, Enrage (after nydine_arts.py); Enrage (SID_レイジアップ, Str after combat)
-> SID_雷斧 (Lightning Axe, magic; learned at axe rank 3 since nydine_laxe.py), same position, equipped list only
(section 1). Only Nydine records in Caladrius whose equipped list has Enrage and no Lightning Axe; snapshot check.
usage: nydine_laxe_equip.py <in dir> <out dir>"""
import sys, os, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core, H = cd.core, cd.H
NY = H('PID_ヌディーヌ'); CAL = {H('JID_カラドリオス'), H('JID_カラドリオス下馬')}; EN = H('SID_レイジアップ'); LA = H('SID_雷斧')
def todo(u): return u.person == NY and u.klass in CAL and EN in u.skill_lists[0] and LA not in u.skill_lists[0]
ind, outd = sys.argv[1], sys.argv[2]; os.makedirs(outd, exist_ok=True); tot = 0
for fn in sorted(os.listdir(ind)):
    src = os.path.join(ind, fn); dst = os.path.join(outd, fn)
    if not os.path.isfile(src): continue
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception: shutil.copy2(src, dst); continue
    before = cd.snapshot(p); n = 0
    while True:
        f = core.SaveFile(p); us = [u for u in f.units() if todo(u)]
        if not us: break
        u = us[0]; assert LA in u.skill_lists[5] or LA in u.skill_lists[3], 'Lightning Axe not learned'
        p = bytearray(core.with_skill_list(f, u, 1, [LA if x == EN else x for x in u.skill_lists[0]])); n += 1
    if not n: shutil.copy2(src, dst); continue
    core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
    for v0, v1 in zip(before, after):
        if v0[0][0] == NY and v0[1] in CAL and list(v0[5][0]) != list(v1[5][0]):
            assert [LA if x == EN else x for x in v0[5][0]] == list(v1[5][0]) and v0[5][1:] == v1[5][1:]
            v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
        assert v0 == v1, 'record changed'
    open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    tot += n; print(fn, n, flush=True)
print('records changed', tot)
