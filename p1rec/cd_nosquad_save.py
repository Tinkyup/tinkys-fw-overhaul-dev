"""Owner 2026-12-06: "remove ALL Squad number references on my units in all my clear data" (code half: cd_nosquad_code.py).
Every clear-data record (cd_lv99.route_lists: the 9 lists under GameUserData), traced in the serializer 0x6E29C0 (research
2026-12-06):
  record +8  = third byte of unit+0x1A0: bit 0x10 in a squad, 0x08 squad leader -> both cleared;
  record +70 = unit+0x1F5 squad number (0-based; 0xFF = none, the game's own value) -> 0xFF;
  and cd_lv99.clean(): tail unit number -> 0, the squad tag (squad_at) -> 00 00 00 00 00 FF FF (already so in every record).
Check: the unpacked payload differs from the input only at those bytes of clear records; repacked file re-read equal.
The live army is not touched. usage: cd_nosquad_save.py <in dir> <out dir>  (never writes the input)"""
import sys, os, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core = cd.core
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception: return None
    r = cd.route_lists(p)
    if not r: return 0, 0
    f, T, i, ks, L = r; q = bytearray(p); allowed = set(); n = 0; was = 0
    for lst in L:
        for u in lst:
            n += 1; was += bool(q[u.start + 8] & 0x18 or q[u.start + 70] != 0xFF)
            q[u.start + 8] &= ~0x18 & 0xFF; q[u.start + 70] = 0xFF; allowed |= {u.start + 8, u.start + 70}
            t = core.tail_at(q, u.start, u.end); s = cd.squad_at(q, u.start, u.end)
            cd.clean(q, u); allowed.add(t - 9)
            if s is not None: allowed |= set(range(s, s + 7))
    assert len(q) == len(p) and all(q[k] == p[k] for k in range(len(p)) if k not in allowed)
    for lst in cd.route_lists(q)[4]:
        for u in lst: assert not q[u.start + 8] & 0x18 and q[u.start + 70] == 0xFF
    if q == p: return n, 0
    open(dst, 'wb').write(core.pack(raw, q)); assert bytearray(core.unpack(open(dst, 'rb').read())) == q
    return n, was
if __name__ == '__main__':
    ind, outd = sys.argv[1], sys.argv[2]; assert os.path.abspath(ind) != os.path.abspath(outd); os.makedirs(outd, exist_ok=True)
    recs = fixed = files = 0
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn); dst = os.path.join(outd, fn)
        if not os.path.isfile(src): continue
        res = run(src, dst)
        if not res or not res[1]: shutil.copy2(src, dst)
        if res: recs += res[0]; fixed += res[1]; files += bool(res[1])
    print('clear records', recs, 'with squad data before', fixed, 'files changed', files, flush=True)
