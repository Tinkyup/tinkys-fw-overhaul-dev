"""Bind-pose mesh edits on a bfres in memory (Blender pass). Vertices are picked by their strongest skin bone; positions are written in
place with vtxw (no layout change). Shapes the game's reader can't weigh (rigid) are left alone."""
import sys, re, struct, numpy as np
sys.path[:0] = ['/home/claude/blendwork', '/home/claude/p1rec', '/home/claude/capework']
import vtxw, bfresw as B, skl
def _wts(a):   # same as the cloth model's reader (mc.wts)
    f = a['_w0'][0]; r = a['_w0'][1]; n = {0x309: 2, 0x30b: 4}.get(a['_i0'][0], 1); I = a['_i0'][1][:, :n].astype(int); k = {0x519: 4, 0x518: 3, 0x517: 2}.get(f)
    if f in (0x112, 0x115): k = 2 if f == 0x112 else 4; w = np.frombuffer(np.ascontiguousarray(r[:, :2 * k]).tobytes(), '<u2').reshape(-1, k) / 65535.; k = min(k, n); return I[:, :k], w[:, :k]
    if f in (0x109, 0x10b): k = 2 if f == 0x109 else 4; w = r[:, :k].astype('u1') / 255.; k = min(k, n); return I[:, :k], w[:, :k]
    w = np.frombuffer(np.ascontiguousarray(r[:, :4 * k]).tobytes(), '<f4').reshape(-1, k); k = min(k, n); return I[:, :k], w[:, :k]
def main_bone(d):
    """{shape: array of the strongest skin bone's name per vertex} for skinned shapes"""
    bs, _, _ = skl.bones(bytearray(d)); NM = [b['name'] for b in bs]; o = d.find(b'FSKL'); ns = struct.unpack_from('<H', d, o + 0x3a)[0] + struct.unpack_from('<H', d, o + 0x3c)[0]
    mtb = struct.unpack_from('<%dH' % ns, d, struct.unpack_from('<Q', d, o + 0x18)[0]); out = {}
    for n, p, u, t, a in B.bfres_shapes(bytes(d)):
        if '_w0' in a: I, w = _wts(a); out[n] = np.array([NM[mtb[x]] for x in I[np.arange(len(I)), w.argmax(1)]])
        elif '_i0' in a: out[n] = np.array([NM[mtb[x]] for x in a['_i0'][1][:, 0].astype(int)])
    return out
def corner(d, hl, x0, x1, y1, k):
    """shorten a cape's side corners: below y1, height above the hem compressed toward y1 by k at |x| >= x1, smoothly back to unchanged at
    |x| <= x0 (the middle keeps its length). Returns vertices moved per shape."""
    S = vtxw.pos_slots(d); MB = main_bone(d); moved = {}
    for n, slot in S.items():
        if n not in MB: continue
        p = vtxw.get_pos(d, slot); c = np.array([bool(re.search(hl, x)) for x in MB[n]]); s = np.clip((np.abs(p[:, 0]) - x0) / (x1 - x0), 0, 1); s = s * s * (3 - 2 * s)
        sel = np.nonzero(c & (p[:, 1] < y1) & (s > 0))[0]; q = p.copy(); q[sel, 1] = y1 - (y1 - p[sel, 1]) * (1 - (1 - k) * s[sel])
        vtxw.set_pos(d, slot, q, sel); moved[n] = len(sel)
    return moved
def shorten(d, hl, y1, k):
    """shorten a hanging panel: vertices whose strongest bone matches hl and that sit below y1 have their height below y1 compressed by k
    (Cai's front panel, owner 2026-12-09). Returns vertices moved per shape."""
    S = vtxw.pos_slots(d); MB = main_bone(d); moved = {}
    for n, slot in S.items():
        if n not in MB: continue
        p = vtxw.get_pos(d, slot); c = np.array([bool(re.search(hl, x)) for x in MB[n]])
        sel = np.nonzero(c & (p[:, 1] < y1))[0]; q = p.copy(); q[sel, 1] = y1 - (y1 - p[sel, 1]) * k
        vtxw.set_pos(d, slot, q, sel); moved[n] = len(sel)
    return moved
def shorten_flat(d, hl, y1, k):
    """as shorten(), but the depth (z) of each moved vertex is compressed by k too, toward the panel's depth along the line y1 at the
    same x. With height alone compressed, the panel's folds keep their full depth over a tenth of the height and show as crumpled
    wrinkles (Cai's front panel x0.10, owner 2026-12-10: "some weird wrinkling"). Returns vertices moved per shape."""
    S = vtxw.pos_slots(d); MB = main_bone(d); moved = {}
    for n, slot in S.items():
        if n not in MB: continue
        p = vtxw.get_pos(d, slot); c = np.array([bool(re.search(hl, x)) for x in MB[n]])
        sel = np.nonzero(c & (p[:, 1] < y1))[0]
        ref = np.nonzero(c & (p[:, 1] >= y1) & (p[:, 1] < y1 + 0.04))[0]
        if not len(sel) or not len(ref): moved[n] = 0; continue
        q = p.copy(); q[sel, 1] = y1 - (y1 - p[sel, 1]) * k
        for i in sel:
            j = ref[np.argsort(np.abs(p[ref, 0] - p[i, 0]))[:3]]; zr = p[j, 2].mean(); q[i, 2] = zr + (p[i, 2] - zr) * k
        vtxw.set_pos(d, slot, q, sel); moved[n] = len(sel)
    return moved
