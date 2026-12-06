"""Installs the redesigned ability icons (owner 2026-12-06: "redesign all abilities' icons that used borrowed icons";
pilot approved, "finish the rest"). Designs: rd/pilot.py + rd/b1..b6.py, families from rd/inventory.json.
- Abilities: texture IconSkill_RD_<family key> (BC7 sRGB 40x40 like the other skill icons, path_icons.encode) appended to
  Icon_Skill.arc by add_path_icons.py, which calls rd_textures() below.
- Combat arts (kind 2; vanilla arts only name Icon_System textures): texture IconRD_<key>^q (RGBA8 sRGB 40x40, the BRTI of
  IconSkill_Enemy^q) appended to Icon_System.arc (from the mod's own file as it was before this script:
  p1rec/bak_rdicons/Icon_System.arc.zst); original 501 kept byte-identical; dictionary as add_mars_icon.py.
- Skill.bin 表示アイコン (field 154) of every row of every family -> that texture name (without ^q), edited in place on the
  current file (backup p1rec/bak_rdicons/Skill.bin on first run); check: vs the backup only field 154 of those rows differs.
usage: python3 install.py   (run add_path_icons.py first or after: it rebuilds Icon_Skill and pulls rd_textures())"""
import sys, os, json, struct, copy, shutil, importlib.util, numpy as np, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/iconjob', '/home/claude/work72']
RD = '/home/claude/iconjob/rd/'; BK = '/home/claude/p1rec/bak_rdicons/'
MOD = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BATCHES = ['pilot'] + ['b%d' % i for i in range(1, 7)]
INV = {f['key']: f for f in json.load(open(RD + 'inventory.json'))}
def designs(require_all=True):
    out = {}
    for b in BATCHES:
        p = RD + b + '.py'
        if not os.path.exists(p):
            assert not require_all, 'missing ' + p; continue
        spec = importlib.util.spec_from_file_location('rd_' + b, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for k, fn in m.DESIGNS:
            assert k in INV and k not in out, (b, k); out[k] = fn
    if require_all: assert set(out) == set(INV), sorted(set(INV) - set(out))[:10]
    return out
def tex_name(k):
    f = INV[k]; return ('IconRD_' + k) if f['kind'] == 2 else ('IconSkill_RD_' + k)
_cache = {}
def images(require_all=True):
    if 'img' not in _cache:
        _cache['img'] = {k: np.clip(np.round(np.asarray(fn(), float)), 0, 255).astype(np.uint8) for k, fn in designs(require_all).items()}
    return _cache['img']
def rd_textures(require_all=True):
    """[(name, BC7 data)] for the ability icons (Icon_Skill)."""
    import path_icons
    out = []
    for k, img in images(require_all).items():
        if INV[k]['kind'] == 2: continue
        out.append((tex_name(k), path_icons.encode(img, 3072)))
    return out
def encode_rgba(img, bh):
    import bc7view
    H, W = img.shape[:2]; out = bytearray(len(img.reshape(-1)) if bh == 0 else 0)
    size = 0
    for y in range(H):
        for x in range(W): size = max(size, bc7view.gob_addr(x * 4, y, W * 4, bh) + 4)
    out = bytearray(size)
    for y in range(H):
        for x in range(W):
            a = bc7view.gob_addr(x * 4, y, W * 4, bh); out[a:a + 4] = bytes(img[y, x])
    return bytes(out)
def install_system(require_all=True):
    from bntxmerge import unsarc, textures, resarc
    import bntx3, bc7view
    os.makedirs(BK, exist_ok=True); OUT = MOD + 'Layout/Textures/Icon_System.arc.zst'
    if not os.path.exists(BK + 'Icon_System.arc.zst'): shutil.copy(OUT, BK + 'Icon_System.arc.zst')
    d, doff, s, e = unsarc(BK + 'Icon_System.arc.zst'); x = bytes(d[doff + s:doff + e])
    T = textures(x); order = bntx3.str_order(x)
    da = struct.unpack_from('<Q', x, 0x38)[0]; n = struct.unpack_from('<I', x, da + 4)[0]; assert n == len(T)
    def nm(off):
        ln = struct.unpack_from('<H', x, off)[0]; return x[off + 2:off + 2 + ln]
    nodes = []
    for i in range(n + 1):
        ref, l, r, k = struct.unpack_from('<iHHQ', x, da + 8 + 16 * i); nodes.append([ref, l, r, nm(k)])
    assert bntx3.build(T, x, order, nodes=[list(v) for v in nodes]) == x, 'rebuild differs'
    src = {t.name: t for t in T}; base = src[b'IconSkill_Enemy^q']
    bh = 1 << struct.unpack_from('<I', base.brti, 0x34)[0]
    new = []
    for k, img in images(require_all).items():
        if INV[k]['kind'] != 2: continue
        name = (tex_name(k) + '^q').encode(); assert name not in src
        data = encode_rgba(img, bh); assert len(data) <= base.size; data = data + bytes(base.size - len(data))   # padded like the originals
        assert np.array_equal(np.array(bc7view.decode_rgba(data, 40, 40, bh), np.uint8), img)
        t = copy.copy(base); t.brti = bytearray(base.brti); t.name = name; t.data = data; new.append(t)
    nodes2 = [list(v) for v in nodes]
    for t in new:
        idx = len(nodes2); nodes2.append([len(t.name) * 8, idx, idx, t.name])
    out = bntx3.build(T + new, x, order + [t.name for t in new], nodes=nodes2)
    open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19, write_checksum=True).compress(resarc(d, doff, s, e, out)))
    d2, doff2, s2, e2 = unsarc(OUT); T3 = textures(bytes(d2[doff2 + s2:doff2 + e2]))
    assert len(T3) == len(T) + len(new)
    for a, b in zip(T, T3): assert a.name == b.name and bytes(a.data) == bytes(b.data)
    for a, b in zip(new, T3[len(T):]): assert a.name == b.name and bytes(a.data) == bytes(b.data)
    return [t.name.decode() for t in new]
def install_skill(require_all=True):
    from sk import SK
    os.makedirs(BK, exist_ok=True); G = MOD + 'GameData/Skill.bin'
    if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G, BK + 'Skill.bin')
    S = SK(G); want = {}
    for k in images(require_all):
        for r in INV[k]['rows']: want[r] = tex_name(k)
    for r, v in want.items():
        if S.get(r, 154) != v: S.sptr(r, 154, v)
    S.save(G)
    B, N = SK(BK + 'Skill.bin'), SK(G); assert list(B.rows) == list(N.rows)
    for k in B.rows:
        for j in range(len(B.F)):
            if k in want and j == 154: assert N.get(k, j) == want[k], k; continue
            assert B.get(k, j) == N.get(k, j), (k, B.F[j][0])
    return len(want)
if __name__ == '__main__':
    ra = '--partial' not in sys.argv
    print('Icon_System new', len(install_system(ra)))
    print('Skill.bin rows set', install_skill(ra))
    r = os.system('python3 /home/claude/iconjob/add_path_icons.py' + (' --partial' if not ra else ''))
    assert r == 0
