"""Squad list window made tall enough for 12 rows (Gmap.arc, floats changed in place, nothing moved or resized in
the archive). Gmap_Troop_UnitList: window 640 -> 832 high, list viewport 522 -> 714, squad summary box 192 lower.
Gmap_Troop_Exchange (the only screen that hosts the list): Decide button 192 lower, and the Left / Right list groups
scaled to 0.767 so the taller windows end where the old ones did (above the unit detail panel)."""
import sys, struct, zstandard, os
sys.path.insert(0, '/home/claude/exefs'); import sarc, bflyt
SRC = '/home/claude/layin/Gmap.arc'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Gmap.arc.zst'
d = bytearray(open(SRC, 'rb').read()); ents, _, _ = sarc.parse(bytes(d))
def pane(fn, name):
    n, h, s, e = next(x for x in ents if x[0] == fn); b = bytes(d[s:e])
    for m, p, sz in bflyt.sections(b):
        if m in ('pan1', 'pic1', 'txt1', 'prt1', 'wnd1', 'scr1', 'ali1') and b[p + 0xc:p + 0x24].split(b'\0')[0].decode() == name: return s + p + 0x2c
    raise KeyError(name)
def setf(fn, name, idx, old, new):          # idx: 0 x 1 y 6 sx 7 sy 8 w 9 h
    a = pane(fn, name) + 4 * idx; cur = struct.unpack_from('<f', d, a)[0]
    assert abs(cur - old) < 0.01, (name, idx, cur); struct.pack_into('<f', d, a, new); print(fn.split('/')[-1], name, idx, cur, '->', new)
U = 'blyt/Gmap_Troop_UnitList.bflyt'; X = 'blyt/Gmap_Troop_Exchange.bflyt'; ADD = 4 * 48
setf(U, 'Wdw', 9, 640, 640 + ADD); setf(U, 'Viewport', 9, 522, 522 + ADD); setf(U, 'N_Corps', 1, -496, -496 - ADD)
setf(X, 'L_Decide', 1, -578, -578 - ADD)
S = 632 / 824
for nm in ('Left', 'Right'): setf(X, nm, 6, 1, S); setf(X, nm, 7, 1, S)
orig = open(SRC, 'rb').read(); assert len(orig) == len(d); print('bytes changed', sum(a != b for a, b in zip(orig, d)))
os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
print(os.path.getsize(OUT))
