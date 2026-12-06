"""Tiny software renderer (orthographic, z-buffer, textured, Lambert) for weapon_handle_models.py previews."""
import numpy as np
def rot(yaw, pitch):
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return Rx @ Ry
def render(pos, uv, tri, tex, R, S=384, bg=(40, 40, 40), hl=None, focus=None):
    """pos [n,3] model space; R 3x3 maps model -> view (x right, y up, z toward viewer); tex HxWx3 float 0..1.
    hl: optional HxW float mask; texels with mask>0.5 get a yellow outline-ish tint."""
    P = pos @ R.T
    if focus is None: lo = P[:, :2].min(0); hi = P[:, :2].max(0)
    else:
        F = np.asarray(focus) @ R.T; lo = F[:, :2].min(0); hi = F[:, :2].max(0)
    sc = (S - 16) / max(max(hi - lo), 1e-6)
    off = (S - (hi - lo) * sc) / 2
    sx = (P[:, 0] - lo[0]) * sc + off[0]; sy = S - ((P[:, 1] - lo[1]) * sc + off[1]); sz = P[:, 2]
    img = np.zeros((S, S, 3)) + np.array(bg) / 255; zb = np.full((S, S), -1e9)
    th, tw = tex.shape[:2]
    for t in tri:
        a, b, c = t; x0, y0, x1, y1, x2, y2 = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
        n = np.cross(P[b] - P[a], P[c] - P[a]); nn = np.linalg.norm(n)
        if nn == 0: continue
        shade = 0.35 + 0.65 * abs(n[2] / nn)
        xmin, xmax = int(max(0, np.floor(min(x0, x1, x2)))), int(min(S - 1, np.ceil(max(x0, x1, x2))))
        ymin, ymax = int(max(0, np.floor(min(y0, y1, y2)))), int(min(S - 1, np.ceil(max(y0, y1, y2))))
        if xmax < xmin or ymax < ymin: continue
        X, Y = np.meshgrid(np.arange(xmin, xmax + 1) + .5, np.arange(ymin, ymax + 1) + .5)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12: continue
        w0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den; w1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den; w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any(): continue
        z = w0 * sz[a] + w1 * sz[b] + w2 * sz[c]
        yy, xx = np.nonzero(m); yy2, xx2 = yy + ymin, xx + xmin; zz = z[m]
        ok = zz > zb[yy2, xx2]
        if not ok.any(): continue
        yy2, xx2, zz = yy2[ok], xx2[ok], zz[ok]; W0, W1, W2 = w0[m][ok], w1[m][ok], w2[m][ok]
        u = W0 * uv[a, 0] + W1 * uv[b, 0] + W2 * uv[c, 0]; v = W0 * uv[a, 1] + W1 * uv[b, 1] + W2 * uv[c, 1]
        tx = np.clip((u % 1.0) * tw, 0, tw - 1).astype(int); ty = np.clip((v % 1.0) * th, 0, th - 1).astype(int)
        col = tex[ty, tx, :3] * shade
        if hl is not None:
            h = hl[ty, tx] > 0.5; col[h] = col[h] * 0.5 + np.array([1.0, 0.85, 0.0]) * 0.5
        zb[yy2, xx2] = zz; img[yy2, xx2] = col
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)
