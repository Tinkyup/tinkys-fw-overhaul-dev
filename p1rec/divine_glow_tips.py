"""Owner 2026-12-08: "the cyan endings on the glowing part of the divine classes" should glow in the primary colour.
Found (textures of the mod's CD_412-429 bodies and AC helmets): the emission masks (_EM) are grey, so EmissionColor (divine_glow.py: the first colour) is applied evenly; but the base colour (_BC) under the
glow is painted cyan (about 70 / 165 / 178) and the colour mask (_CM) is 0 there, so the unit colour never tints it. Where the emission fades (the tips and edges of each glowing line) that cyan paint shows.
Change: base-colour pixels that are cyan (min(G, B) - R > 15, G > 60; weight ramps to 1 at 60) inside the glow or within 16 px of it at 2048 px (_EM > 4, the glow mask resized to the base colour; most of the cyan is a rim just outside the mask) and not tinted with the second / third colour (_CM green + blue < 0.1)
-> grey of their brightest channel, and the colour mask's red channel (first colour) = the weight, so the game tints them with the first colour. The Cavalier mount (CD_298 / 298m: _EM is BC3, not read here):
cyan test only. Every mip, ASTC 8x8, only blocks that change are re-encoded; every other byte of the files unchanged. Idempotent: bak_glowtips/done.json keeps the SHA-1 of each written file, and a file that still matches is skipped (ASTC re-encoding leaves a few hundred faintly cyan pixels per texture,
which another pass would only move around). Run after divine_armor_colour.py,
cavalier_cloth_colour.py and cavalier_rider_colour.py, which rebuild or rewrite these textures. Previous models: git."""
import sys, os, hashlib, json; sys.path.insert(0, '/home/claude/p1rec')
import numpy as np, bfresw as B
from PIL import Image
if os.environ.get('ASTCENC'): B.ASTCENC = os.environ['ASTCENC']
CH = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/'
NUMS = ('412', '413', '414', '415', '416', '417', '418', '419', '420', '421', '422', '423', '426', '427', '428', '429')
ALL = ['CD/' + x for x in sorted(os.listdir(CH + 'CD')) if x[:3] in NUMS or x in ('298', '298m')] + ['AC/' + x for x in sorted(os.listdir(CH + 'AC')) if x[:3] in NUMS]
path = lambda c: CH + c + '/%s_%s.bfres.zst' % tuple(c.split('/'))
dec = lambda t, lv: B.astc_decode(B.level_blocks(t, lv), t.fmt == 0x3406)
def rule(bc, cm, em):
    """bc, cm: RGBA uint8 of one mip (block-padded); em: glow mask 0..255 of the same size or None -> new bc, new cm"""
    c = bc[..., :3].astype(float); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    w = np.clip((np.minimum(g, b) - r - 15) / 45, 0, 1) * (g > 60) * (cm[..., 1:3].astype(float).sum(-1) < 25.5)
    if em is not None:
        k = 2 * max(1, round(16 * bc.shape[1] / 2048)) + 1; a = np.pad((em > 4).astype(np.int32), k // 2); q = np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        w = w * ((q[k:, k:] - q[:-k, k:] - q[k:, :-k] + q[:-k, :-k]) > 0)                   # the glow and 16 px around it (at 2048 px): the cyan rim outside the glow mask
    nb = bc.copy(); nc = cm.copy(); m = w > 0
    nb[..., :3][m] = np.clip(c[m].max(-1, keepdims=True) + .5, 0, 255).astype(np.uint8)
    nc[..., 0][m] = np.maximum(cm[..., 0][m], np.clip(w[m] * 255 + .5, 0, 255).astype(np.uint8))
    return nb, nc, m
def enc_changed(t, lv, bl, new, old):
    ch = (np.abs(new.astype(int) - old.astype(int)).max(-1) > 0).reshape(bl.shape[0], 8, bl.shape[1], 8).any((1, 3))
    if not ch.any(): return bl, 0
    ys, xs = np.nonzero(ch); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    enc = B.astc_encode(np.ascontiguousarray(new[y0 * 8:y1 * 8, x0 * 8:x1 * 8]), t.fmt == 0x3406); bl = bl.copy(); sub = bl[y0:y1, x0:x1]; sub[ch[y0:y1, x0:x1]] = enc[ch[y0:y1, x0:x1]]; return bl, int(ch.sum())
def process(T, horse):
    """-> {name: new data}, stats"""
    bt, ct = T['BC'], T['CM']; assert bt.fmt == ct.fmt == 0x3406 and bt.mips == ct.mips and (bt.w, bt.h) == (ct.w, ct.h)
    em0 = None if horse else dec(T['EM'], 0)[:T['EM'].h, :T['EM'].w, 0]
    out = {'BC': bt.data, 'CM': ct.data}; px = 0; blocks = 0
    for lv in range(bt.mips):
        bc = dec(bt, lv); cm = dec(ct, lv); assert bc.shape == cm.shape; w, h = max(1, bt.w >> lv), max(1, bt.h >> lv)
        em = None
        if em0 is not None:
            em = np.zeros(bc.shape[:2], np.uint8); em[:h, :w] = np.asarray(Image.fromarray(em0).resize((w, h), Image.BOX))
        nb, nc, m = rule(bc, cm, em); px += int(m[:h, :w].sum()) if lv == 0 else 0
        for k, t, new, old in (('BC', bt, nb, bc), ('CM', ct, nc, cm)):
            bl, n = enc_changed(t, lv, B.level_blocks(t, lv), new, old); blocks += n
            if n: out[k] = B.put_level_blocks(out[k], t, lv, bl)
    return out, px, blocks
def texs(d):
    _, o, n = B.bfres_bntx(d); x = d[o:o + n]; T = {t.name[-2:].decode(): t for t in B.bntx_parse(x)['texs'] if t.name[-2:] in (b'BC', b'CM', b'EM')}; return o, x, T
if __name__ == '__main__':
    cache = {}; total = 0; DONE = '/home/claude/p1rec/bak_glowtips/done.json'; os.makedirs(os.path.dirname(DONE), exist_ok=True)
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}; sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
    for c in ALL:
        p = path(c)
        if done.get(c) == sha(p): print(c, 'already done'); continue
        d = B.zread(p); o, x, T = texs(d); horse = c.split('/')[1] in ('298', '298m')
        key = hashlib.sha1(T['BC'].data + T['CM'].data + (b'' if horse else T['EM'].data)).hexdigest()
        if key not in cache: cache[key] = process(T, horse)
        out, px, blocks = cache[key]
        if not blocks: done[c] = sha(p); print(c, 'nothing to change'); continue
        new = bytearray(d)
        for k in ('BC', 'CM'):
            t = T[k]; assert x.count(t.data) == 1 and len(out[k]) == len(t.data); q = o + x.find(t.data); new[q:q + len(t.data)] = out[k]
        new = bytes(new); assert len(new) == len(d)
        B.zwrite(p, new); e = B.zread(p); assert e == new; _, _, T2 = texs(e)
        chk = rule(dec(T2['BC'], 0), dec(T2['CM'], 0), None if horse else np.asarray(Image.fromarray(dec(T2['EM'], 0)[:T2['EM'].h, :T2['EM'].w, 0]).resize((T2['BC'].w, T2['BC'].h), Image.BOX)))[2]
        done[c] = sha(p); json.dump(done, open(DONE, 'w'), indent=0, sort_keys=True); total += 1; print(c, 'cyan glow px', px, 'blocks re-encoded', blocks, 'bytes changed', sum(a != b for a, b in zip(d, new)), 'cyan left after', int(chk.sum()))
    json.dump(done, open(DONE, 'w'), indent=0, sort_keys=True); print('files written', total)
