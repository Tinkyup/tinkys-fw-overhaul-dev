"""Saves for bulwark_stance.py (owner 2026-12-07 "approve last"): every record of Buccar (PID_バッカニア) that already learned his
armor rank-11 ability Defense Fend (SID_守備の大防御; mastery exp -> rank is not decoded) gets SID_FW_城壁の構え appended to the learned
list (save section 6 = skill_lists[5]). Method and snapshot check as shalan_eishet_saves.py. Not equipped.
usage: bulwark_saves.py <in dir> <out dir>   (copies; never writes to <in dir>)"""
import sys, os, struct, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core, H = cd.core, cd.H; BU, FEND, NEW = H('PID_バッカニア'), H('SID_守備の大防御'), H('SID_FW_城壁の構え')
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception: return None
    before = cd.snapshot(p); n = 0; tot = sum(u.person == BU for u in core.SaveFile(p).units())
    while True:
        f = core.SaveFile(p); us = [u for u in f.units() if u.person == BU and FEND in u.skill_lists[5] and NEW not in u.skill_lists[5]]
        if not us: break
        u = us[0]; sec = core.sections(f, u)[6]; body = bytes(p[sec + 4:f.ptr(sec)])
        assert body[0] == 0; cnt = struct.unpack_from('<H', body, 1)[0]; ents = body[3:3 + 5 * cnt]
        assert all(ents[5 * i] == 67 for i in range(cnt)) and not any(body[3 + 5 * cnt:])
        assert [struct.unpack_from('<I', ents, 5 * i + 1)[0] for i in range(cnt)] == list(u.skill_lists[5])[-cnt:]
        p = bytearray(core.replace_content(f, sec, b'\0' + struct.pack('<H', cnt + 1) + ents + b'\x43' + struct.pack('<I', NEW))); n += 1
    if not n: return (tot, 0)
    core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
    for v0, v1 in zip(before, after):
        if v0[0][0] == BU:
            l0, l1 = [list(l) for l in v0[5]], [list(l) for l in v1[5]]
            if l0 != l1: assert l0[:5] + l0[6:] == l1[:5] + l1[6:] and l1[5] == l0[5] + [NEW]
            v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
        assert v0 == v1, 'record changed'
    open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    return (tot, n)
if __name__ == '__main__':
    ind, outd = sys.argv[1], sys.argv[2]; os.makedirs(outd, exist_ok=True); t = [0, 0, 0]
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn); dst = os.path.join(outd, fn)
        if not os.path.isfile(src): continue
        r = run(src, dst)
        if not r or not r[1]: shutil.copy2(src, dst)
        if r: t = [t[0] + r[0], t[1] + r[1], t[2] + (r[1] > 0)]
    print(os.path.basename(ind.rstrip('/')), 'Buccar records', t[0], 'changed', t[1], 'files changed', t[2], flush=True)
