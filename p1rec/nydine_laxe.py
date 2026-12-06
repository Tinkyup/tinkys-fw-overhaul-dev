"""Owner 2026-12-06: "give nydine lightning axe in axe proficiency"; choice in the session: "Replace Spike (rank 3)".
Growth.bin LID_ヌディーヌ: the row (Lv 0, type 2 axe, rank 3, SID_スパイク) now teaches SID_雷斧 (Lightning Axe, the row the
base game uses for Fortuna's list at axe rank 7). Always from the backup p1rec/bak_nydlaxe/Growth.bin; checks: only that
pointer differs (decoded rows of every list compared).
Saves (--saves <in dir> <out dir>): every Nydine record: SID_スパイク -> SID_雷斧 and SID_スパイク＋ -> SID_雷斧＋ in every
skill list (learned / known / equipped), replaced in place (same size, the id after its entry tag); snapshot check: nothing else changes."""
import sys, os, struct, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin'; BK = '/home/claude/p1rec/bak_nydlaxe/'
RS = 72
def lists(K):
    lab = {(K.pstr(n) if not isinstance(n, str) else n): lo for lo, n in K.labels}; out = {}
    for nm, a in lab.items():
        if not nm.startswith('LID_'): continue
        c = struct.unpack_from('<H', K.data, a + 0x12)[0]; b = K.target(a + 0x20)[1]
        out[nm] = [(bytes(K.data[b + RS * i:b + RS * i + RS]), K.target(b + RS * i + 40), b + RS * i) for i in range(c)]
    return out
def growth():
    os.makedirs(BK, exist_ok=True)
    if not os.path.exists(BK + 'Growth.bin'): shutil.copy(G, BK + 'Growth.bin')
    K = IsFile(open(BK + 'Growth.bin', 'rb').read()); L = lists(K)
    hit = [o for raw, tg, o in L['LID_ヌディーヌ'] if tg[1] == 'SID_スパイク' and raw[0x20:0x23] == bytes([0, 2, 3])]
    assert len(hit) == 1
    K.set_ptr(hit[0] + 40, ('s', 'SID_雷斧')); open(G, 'wb').write(K.encode())
    N = lists(IsFile(open(G, 'rb').read())); B = lists(IsFile(open(BK + 'Growth.bin', 'rb').read()))
    assert N.keys() == B.keys()
    for nm in B:
        a = [(r[0x10:0x24], t) for r, t, _ in B[nm]]; b = [(r[0x10:0x24], t) for r, t, _ in N[nm]]
        if nm == 'LID_ヌディーヌ': a = [(x, ('s', 'SID_雷斧') if t[1] == 'SID_スパイク' else t) for x, t in a]
        assert a == b, nm
    print('LID_ヌディーヌ axe rows', [(r[0x22], t[1]) for r, t, _ in N['LID_ヌディーヌ'] if r[0x21] == 2])
def saves(ind, outd):
    import importlib.util
    spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
    a = sys.argv; sys.argv = ['x', '--none']; spec.loader.exec_module(cd); sys.argv = a
    core, H = cd.core, cd.H; NY = H('PID_ヌディーヌ'); MAP = {H('SID_スパイク'): H('SID_雷斧'), H('SID_スパイク＋'): H('SID_雷斧＋')}
    tot = 0
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn); dst = os.path.join(outd, fn); os.makedirs(outd, exist_ok=True)
        if not os.path.isfile(src): continue
        raw = open(src, 'rb').read()
        try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
        except Exception: shutil.copy2(src, dst); continue
        before = cd.snapshot(p); n = 0
        for u in core.SaveFile(p).units():   # same-size, in place: the 4-byte id after an entry tag (65 / 67 / 97)
            if u.person != NY: continue
            for old, new in MAP.items():
                pat = struct.pack('<I', old); j = p.find(pat, u.start, u.end)
                while j != -1:
                    if p[j - 1] in (65, 67, 97): p[j:j + 4] = struct.pack('<I', new); n += 1
                    j = p.find(pat, j + 1, u.end)
        if not n: shutil.copy2(src, dst); print(fn, 'no change'); continue
        core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
        for v0, v1 in zip(before, after):
            if v0[0][0] == NY:
                assert [[MAP.get(x, x) for x in l] for l in v0[5]] == [list(l) for l in v1[5]], ([list(l) for l in v0[5]], [list(l) for l in v1[5]]); v0 = v0[:5] + v0[6:]; v1 = v1[:5] + v1[6:]
            assert v0 == v1, 'record changed'
        open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
        tot += n; print(fn, 'lists changed', n, flush=True)
    print('total lists changed', tot)
if __name__ == '__main__':
    if sys.argv[1:2] == ['--saves']: saves(sys.argv[2], sys.argv[3])
    else: growth()
