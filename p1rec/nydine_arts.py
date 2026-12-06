"""Owner 2026-12-06: "Unequip one for nydine" - Caladrius lost Combat Arts +1 (class_paths.py), and Nydine (PID_ヌディーヌ,
JID_カラドリオス) had 5 equipped arts: Barging Order, Power Spike, Spike, War Master's Strike, Enrage. Removed: Spike
(SID_スパイク / ＋: "High Hit."), which Power Spike ("High Mt/Hit.") covers. Only the equipped list (save section 1 =
skill_lists[0]) changes; the learned / known lists keep Spike, so it can be equipped again.
Every unit record of Nydine in Caladrius with more than 4 equipped arts including Spike (army, clear data, every copy).
Check: snapshot of every record before / after equal except that list of those records.
usage: nydine_arts.py <in dir> <out dir>   (never writes the input; non-saves / unchanged files copied)"""
import sys, os, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core, H = cd.core, cd.H
NY = H('PID_ヌディーヌ'); CAL = {H('JID_カラドリオス'), H('JID_カラドリオス下馬')}; SPIKE = {H('SID_スパイク'), H('SID_スパイク＋')}
def todo(u): return u.person == NY and u.klass in CAL and len(u.skill_lists[0]) > 4 and SPIKE & set(u.skill_lists[0])
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception as e: return 'not a save'
    before = cd.snapshot(p); n = 0
    while True:
        f = core.SaveFile(p); us = [u for u in f.units() if todo(u)]
        if not us: break
        u = us[0]; new = [x for x in u.skill_lists[0] if x not in SPIKE]; assert len(new) == len(u.skill_lists[0]) - 1
        p = bytearray(core.with_skill_list(f, u, 1, new)); n += 1
    if not n: return 'no change'
    core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
    for v0, v1 in zip(before, after):
        sl0, sl1 = v0[5], v1[5]
        if v0[0][0] == NY and v0[1] in CAL and sl0 != sl1:
            assert [x for x in sl0[0] if x not in SPIKE] == sl1[0] and sl0[1:] == sl1[1:]
            v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
        assert v0 == v1, 'record changed'
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(core.pack(raw, p))
    assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    return n
if __name__ == '__main__':
    ind, outd = sys.argv[1], sys.argv[2]; tot = 0
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn)
        if not os.path.isfile(src): continue
        r = run(src, os.path.join(outd, fn))
        if isinstance(r, str): os.makedirs(outd, exist_ok=True); shutil.copy2(src, os.path.join(outd, fn))
        else: tot += r
        print(fn, r)
    print('records changed', tot)
