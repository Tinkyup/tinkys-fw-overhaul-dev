"""Installs the redesigned ability icons (owner 2026-12-06: "redesign all abilities' icons that used borrowed icons";
pilot approved, "finish the rest"). Designs: rd/pilot.py + rd/b1..b6.py, families from rd/inventory.json.
- Abilities: texture IconSkill_RD_<family key> (BC7 sRGB 40x40 like the other skill icons, path_icons.encode) appended to
  Icon_Skill.arc by add_path_icons.py, which calls rd_textures() below.
- Combat arts (kind 2; vanilla arts only name Icon_System textures): texture IconRD_<key>^q (RGBA8 sRGB 40x40, the BRTI of
  IconSkill_Enemy^q) appended to Icon_System.arc (from the mod's own file as it was before this script:
  p1rec/bak_rdicons/Icon_System.arc.zst); original 501 kept byte-identical; dictionary as add_mars_icon.py.
- Skill.bin 表示アイコン (field 154) of every row of every family -> that texture name (without ^q), edited in place on the
  current file (backup p1rec/bak_rdicons/Skill.bin on first run); check: vs the backup only field 154 of those rows differs.
FIX 2026-12-06 (owner: "none of the new icons are showing"): textures appended with Japanese names and self-pointing
dictionary nodes are not found by the game. Checked: the 20 textures earlier mod scripts appended to Icon_System have
ASCII names in a fully rebuilt _DIC, and every name there resolves under the standard ResDic rule (bit (n&7) of byte
len-1-(n>>3)); the 7 Japanese-named art textures did not resolve. So now EVERY new icon (164 families + the 3 class path
icons) goes into Icon_System only, named IconRD_<nnn>^q (nnn = family index in inventory.json) / IconRD_Path<Name>^q,
RGBA8 like IconSkill_Enemy^q, with the whole _DIC rebuilt (resdic.build, which reproduces the vanilla and pre-RD mod
dictionaries) and every name checked to resolve. Skill.bin 表示アイコン = name without ^q (as vanilla / OnMap rows); the
path SIDs get it too. Icon_Skill.arc is no longer shipped (add_path_icons.py removes it).
usage: python3 install.py"""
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
ORDER = [f['key'] for f in json.load(open(RD + 'inventory.json'))]
PATHS = {'SID_FW_神鸵兵の道': 'IconRD_PathCaladrius', 'SID_FW_舞者の道': 'IconRD_PathDancer', 'SID_FW_鍛冶師の道': 'IconRD_PathSmith'}
def tex_name(k): return 'IconRD_%03d' % ORDER.index(k)
def path_images():
    import path_icons
    b = path_icons.build(); src = {'IconSkill_SID_FW_神鸵兵の道': 'SID_FW_神鸵兵の道', 'IconSkill_SID_FW_舞者の道': 'SID_FW_舞者の道', 'IconSkill_SID_FW_鍛冶師の道': 'SID_FW_鍛冶師の道'}
    assert set(b) == set(src); return {PATHS[src[n]]: np.asarray(v[1], np.uint8) for n, v in b.items()}
_cache = {}
def images(require_all=True):
    if 'img' not in _cache:
        _cache['img'] = {k: np.clip(np.round(np.asarray(fn(), float)), 0, 255).astype(np.uint8) for k, fn in designs(require_all).items()}
    return _cache['img']
def lookup_ok(x):
    """every texture name resolves to its own index through the _DIC (standard ResDic rule)."""
    da = struct.unpack_from('<Q', x, 0x38)[0]; n = struct.unpack_from('<I', x, da + 4)[0]; nd = []
    for i in range(n + 1):
        ref, l, r, k = struct.unpack_from('<iHHQ', x, da + 8 + 16 * i); ln = struct.unpack_from('<H', x, k)[0]; nd.append((ref, l, r, x[k + 2:k + 2 + ln]))
    def bit(key, b):
        i = b >> 3; return 0 if i >= len(key) else (key[len(key) - 1 - i] >> (b & 7)) & 1
    for i in range(1, n + 1):
        key = nd[i][3]; p = 0; c = nd[0][1]
        while nd[p][0] < nd[c][0]: p = c; c = nd[c][2] if bit(key, nd[c][0]) else nd[c][1]
        if c != i: return False
    return True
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
    assert lookup_ok(x) and bntx3.build(T, x, order) == x, 'pre-RD file must rebuild exactly with a fresh _DIC'
    src = {t.name: t for t in T}; base = src[b'IconSkill_Enemy^q']
    bh = 1 << struct.unpack_from('<I', base.brti, 0x34)[0]
    new = []; want = {tex_name(k): img for k, img in images(require_all).items()}; want.update(path_images())
    for nm_, img in want.items():
        name = (nm_ + '^q').encode(); assert name not in src and all(c < 128 for c in name)
        data = encode_rgba(img, bh); assert len(data) <= base.size; data = data + bytes(base.size - len(data))   # padded like the originals
        assert np.array_equal(np.array(bc7view.decode_rgba(data, 40, 40, bh), np.uint8), img)
        t = copy.copy(base); t.brti = bytearray(base.brti); t.name = name; t.data = data; new.append(t)
    out = bntx3.build(T + new, x, order + [t.name for t in new]); assert lookup_ok(out), 'dictionary lookup fails'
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
    want.update(PATHS)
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
    assert os.system('python3 /home/claude/iconjob/add_path_icons.py') == 0
