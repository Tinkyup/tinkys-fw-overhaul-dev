"""Generic weapons, all 5 tiers (Wooden/Bronze/Iron/Da Mina/Silver), all types: the handle part takes the unit's first
colour, like the tinted class-mount armour (w_armor/armor_colour.py). Owner request 2026-12-06.

What each model gets (route checked on the game's files, see CHECKS below):
- <id>.bfres: the embedded BNTX is rebuilt with one more texture <id>_CM (colour mask: red = 1 on the handle, green/blue
  = 0, alpha = 1; same format/size/mips/BRTI fields as <id>_BC, exactly like W6_000_CM / CD_298_Dress_CM), placed in the
  texture list by name (BC, CM, MU, NM) and in the string pool just before the BC name (the order W6_000 and CD_298
  use). The BNTX builder reproduces every vanilla BNTX byte-for-byte when nothing is added (checked on every input), so
  all other textures, BRTIs, the dictionary and the relocation table follow the game's own layout. In the bfres only the
  external-file size, the last relocation section's size, the relocation table's offset (header +0x18 and _RLT +4) and
  the file size change; every byte before the BNTX is unchanged and the relocation entries are unchanged.
  <id>_BC: the handle texels are made near-neutral (20 % chroma kept) and lifted to mean luminance max(0.62, vanilla)
  with detail kept, because the colour change multiplies the base colour (the mount work lifted ~0.22 -> ~0.60). All mips are rebuilt; ASTC blocks with no handle texel keep their original bytes.
- <id>.matb: weapon material Mat_Wep shader 'Dress' -> 'Dress_ColorMask' (shields: Mat_Acc already uses it); parameters
  ChangeColorR0/G0/B0 added (after Rim*, before Dissolve*/Emission*, the order W1_507 / CD_298 use); a texture entry for
  <id>_CM added after NM with slot hash 0xC06202D8 (the CM slot in W6_000/CD_298) and the file's own 8-byte hash (every
  vanilla entry of a file carries the same one). R0/G0/B0 defaults = the colour that turns the lifted handle back into
  its vanilla colour (seen only if the game does not set the parameter).

Handle detection (geometry first, then material):
- every LOD-0 triangle of the visible shape is rasterised into texture space; each texel gets its model-space position
  and the model-space area it covers.
- the hand is at the model origin (the attach point; on swords, lances, axes, bows and gauntlets it lies on the grip).
  Grip axis = principal axis of the surface within 5 cm of the origin; grip radius r0 = median radius there.
- thin segment: 5 mm slices along the axis from the origin, both ways, until a slice has > 15 % of its surface wider
  than 1.6*r0+6 mm (within REACH of the axis: guard, pommel, head, limb fittings) or no surface (shaft end); capped at
  +-CAP.
- grip material: material feature per slice = area-weighted median of BC colour (Lab) + MU red/green; the material
  covering the most area within +-VOTE of the hand (tight clusters, COLTOL/2) wins; materials whose MU red is above the
  zone's lowest by > 0.1 (fittings: rings, collars) count at 35 %. (MU red alone is not a reliable metal flag on every
  model, e.g. W5_003's red leather reads 1.0, so it is only used as a tie-break and as part of the feature.)
- selected = thin texels of the slices of that material (Lab+MU distance <= COLTOL) in the hand zone and those reached
  from it across gaps (other materials: rings, bands) of at most MAXSKIP.
- shields have no modelled grip or strap: see detect_shield (inside face, own texels only, largest material).
- the mask is dilated 3 texels into the texture's empty gutter only (never onto other UV islands), so mips don't seam.
- texels shared through mirrored/reused UVs with unselected surface get the colour there too (counted in the log).
Usage: python3 weapon_handle_models.py OUT_ROOT [--preview DIR] [ID ...]
  OUT_ROOT gets Character/W/<id>/<id>.{bfres,matb}.zst and Character/S/<n>/S_<n>.{bfres,matb}.zst.
  Source per model: the mod's copy under /home/claude/out143/04007EF01F8AE000/Mods/romfs if it has one, else the
  update romfs (/mnt/user-data/uploads/131072/romfs). Nothing is written outside OUT_ROOT / the preview dir.
"""
import sys, os, struct, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bfresw as B, wh_render as RD
from PIL import Image, ImageDraw

ROMFS = '/mnt/user-data/uploads/131072/romfs'
MODFS = '/home/claude/out143/04007EF01F8AE000/Mods/romfs'
TIERS = ['Wooden', 'Bronze', 'Iron', 'Da Mina', 'Silver']
MODELS = []
for kind, ids in (('sword', 'W1_003 W1_000 W1_001 W1_004 W1_005'), ('lance', 'W2_002 W2_000 W2_001 W2_003 W2_004'),
                  ('axe', 'W3_002 W3_000 W3_001 W3_003 W3_004'), ('bow', 'W4_002_Bw W4_000_Bw W4_001_Bw W4_003_Bw W4_004_Bw'),
                  ('gauntlet', 'W5_002 W5_000 W5_001 W5_003 W5_004'), ('shield', 'S_002 S_000 S_001 S_003 S_004')):
    for tier, i in zip(TIERS, ids.split()):
        rel = f'Character/S/{i[2:]}/{i}' if kind == 'shield' else f'Character/W/{i}/{i}'
        MODELS.append((i, rel, kind, tier))
# owner 2026-12-06 ("extend the weapon handle color fix to all weapons that have a handle"): every other sword / lance /
# axe / bow / gauntlet model an AssetTable row puts in hand, except the monster weapons (W1_507 giant, W1_509L/R Titanis,
# W3_510/W3_510x golem: pre-tinted, weapon_colour_guard.py), the dungeon prop W8_001, models no row uses (W1_300-302,
# W2_301, W4_300_Bw, W5_300), arrows / quivers, and the models whose material already uses a colour-mask shader (W1_100*,
# W2_020*, W2_300, W3_300, W6_000, W7_000; correction 2026-12-06: of these only W6_000 has a _CM texture, the rest have none). Glowing ones (shader DressEM) become Dress_ColorMaskEM (the game's own variant, W3_300).
EXTRA = {'sword': 'W1_006 W1_007 W1_009 W1_010 W1_011 W1_012 W1_013 W1_014 W1_015 W1_016 W1_017 W1_018 W1_019 W1_020 W1_021 W1_022 W1_023 W1_024 W1_025',
         'lance': 'W2_005 W2_006 W2_007 W2_008 W2_009 W2_010 W2_011 W2_012 W2_013 W2_014 W2_015 W2_016 W2_017 W2_018 W2_019 W2_021 W2_022 W2_023 W2_024',
         'axe': 'W3_005 W3_006 W3_007 W3_008 W3_009 W3_010 W3_011 W3_012 W3_013 W3_014 W3_015 W3_016 W3_017 W3_018 W3_020 W3_021 W3_022 W3_023 W3_024 W3_025 W3_026 W3_027',
         'bow': 'W4_005_Bw W4_006_Bw W4_007_Bw W4_008_Bw W4_009_Bw W4_010_Bw W4_011_Bw W4_013_Bw W4_014_Bw W4_015_Bw W4_016_Bw W4_017_Bw W4_018_Bw',
         'gauntlet': 'W5_005 W5_006 W5_007 W5_008 W5_009 W5_010 W5_011 W5_012 W5_013 W5_014 W5_015 W5_016 W5_017 W5_019 W5_020'}
for kind, ids in EXTRA.items():
    for i in ids.split(): MODELS.append((i, f'Character/W/{i}/{i}', kind, 'Other'))
SHADER = {b'Dress': b'Dress_ColorMask', b'DressEM': b'Dress_ColorMaskEM'}
# owner 2026-12-07 ("silver shield does not follow unit color"): coloured accents of a shield (front included) take the unit colour too.
# id -> list of (hue from, hue to in Lab degrees, least chroma, least L, most L). Previous version .before_shieldfront.py.
ACCENT = {'S_001': [(35, 80, 22, 30, 90)], 'S_004': [(200, 290, 13, 0, 75)], 'S_003': [(-20, 50, 20, 0, 60)]}
COLTOL = 12.0; SLICE = 0.005; MAXSKIP = 0.08; CAP = 0.6; VOTE = 0.15; MUW = 60.0
# REACH: radius around the grip axis inside which wider surface ends the grip (guard, pommel, head). Gauntlets: the grip
# bar sits inside the shell, so only parts within 4.5 cm of the bar count (the shell around the fist does not).
REACH = {'gauntlet': 0.045}
# VOTEK: hand zone for the material vote per type (default VOTE). Bows: the grip is short (~15 cm) and the limbs beside
# it are thin too, so only +-6 cm count.
VOTEK = {'bow': 0.06}
CM_SLOT = 0xC06202D8
TINT = np.array([0xC0, 0x30, 0x30]) / 255.0

# ------------------------------------------------------------------ helpers
def lab(rgb):
    """sRGB (0..1, ...x3) -> CIE Lab"""
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def rasterise(pos, uv, tri, W, H):
    """-> (texel y, texel x, triangle index, model-space position, model-space area per texel) for every texel centre
    inside every triangle
    (UV wraps); triangles too small to hold a texel centre contribute the texel under their centroid."""
    ys, xs, ts, ps, ws = [], [], [], [], []
    U = uv[:, 0] * W; V = uv[:, 1] * H
    area = 0.5 * np.linalg.norm(np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]), axis=1)
    for k, (a, b, c) in enumerate(tri):
        x0, y0, x1, y1, x2, y2 = U[a], V[a], U[b], V[b], U[c], V[c]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        xmin, xmax = int(np.floor(min(x0, x1, x2))), int(np.ceil(max(x0, x1, x2)))
        ymin, ymax = int(np.floor(min(y0, y1, y2))), int(np.ceil(max(y0, y1, y2)))
        got = False
        if abs(den) > 1e-9:
            X, Y = np.meshgrid(np.arange(xmin, xmax + 1) + .5, np.arange(ymin, ymax + 1) + .5)
            w0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den; w1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
            w2 = 1 - w0 - w1; m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if m.any():
                got = True
                p = w0[m, None] * pos[a] + w1[m, None] * pos[b] + w2[m, None] * pos[c]
                ys.append((np.floor(Y[m]).astype(int)) % H); xs.append((np.floor(X[m]).astype(int)) % W)
                ts.append(np.full(m.sum(), k)); ps.append(p); ws.append(np.full(m.sum(), area[k] / m.sum()))
        if not got:
            cx, cy = (x0 + x1 + x2) / 3, (y0 + y1 + y2) / 3
            ys.append(np.array([int(np.floor(cy)) % H])); xs.append(np.array([int(np.floor(cx)) % W]))
            ts.append(np.array([k])); ps.append(((pos[a] + pos[b] + pos[c]) / 3)[None]); ws.append(np.array([area[k]]))
    return np.concatenate(ys), np.concatenate(xs), np.concatenate(ts), np.concatenate(ps), np.concatenate(ws)

def tex_level0(t, srgb=True):
    w, h, W, Hh, bh = B.level_geom(t, 0)
    return B.astc_decode(B.level_blocks(t, 0), srgb)[:h, :w]

# ------------------------------------------------------------------ detection
def wmedian(v, w):
    """per-column median of v [n,k] weighted by w [n] (surface area)"""
    out = []
    for c in range(v.shape[1]):
        o = np.argsort(v[:, c]); cw = np.cumsum(w[o]); out.append(v[o[np.searchsorted(cw, cw[-1] / 2)], c])
    return np.array(out)

def detect_grip(ry, rx, rp, rw, bc, mu, log, reach=0.15, vote=None):
    near = np.linalg.norm(rp, axis=1) < 0.05
    if near.sum() < 20: near = np.linalg.norm(rp, axis=1) < 0.08
    assert near.sum() >= 20, 'no surface near the origin'
    c0 = rp[near].mean(0); C = (rp[near] - c0) * np.sqrt(rw[near])[:, None]; w, vec = np.linalg.eigh(C.T @ C); ax = vec[:, -1]
    if ax[np.argmax(np.abs(ax))] < 0: ax = -ax
    t = (rp - c0) @ ax; rr = np.linalg.norm((rp - c0) - t[:, None] * ax, axis=1)
    core = near & (np.abs(t) < 0.02)
    r0 = float(np.median(rr[core])) if core.sum() > 5 else float(np.median(rr[near]))
    thin = rr < r0 * 1.5 + 0.004; wide = (rr > r0 * 1.6 + 0.006) & (rr < reach)
    # material feature: BC colour (Lab) + MU red/green (x MUW); MU alone is not a reliable metal flag on all models
    F = np.concatenate([lab(bc[ry, rx, :3] / 255.0), mu[ry, rx, :2] / 255.0 * MUW], 1)
    nb = int(np.ceil(CAP / SLICE)); idx = np.floor(t / SLICE + 0.5).astype(int)
    stat = {}
    for k in range(-nb, nb + 1):
        m = idx == k; n = rw[m].sum()
        if not m.any(): stat[k] = ('empty', None, 0.0); continue
        if rw[wide & m].sum() > 0.15 * n: stat[k] = ('wide', None, 0.0); continue
        s_ = m & thin
        stat[k] = ('ok', wmedian(F[s_], rw[s_]), float(rw[s_].sum())) if s_.sum() >= 3 else ('empty', None, 0.0)
    # 1. thin segment around the hand: up to the first wide/empty slice each way (guard, pommel, head, shaft end)
    if stat[0][0] != 'ok':
        log.append('hand slice is not thin'); return np.zeros(len(rp), bool), dict(axis=ax, r0=r0, t=(0, 0), c0=c0)
    a_ = 0
    while a_ - 1 >= -nb and stat[a_ - 1][0] == 'ok': a_ -= 1
    b_ = 0
    while b_ + 1 <= nb and stat[b_ + 1][0] == 'ok': b_ += 1
    # 2. grip material = the material covering most of the hand zone (|t| <= VOTE) of that segment
    #    (tight clusters: slices within COLTOL/2, so slices straddling two materials don't win); a material whose MU red
    #    is above the lowest one in the zone by > 0.1 (a fitting: ring, collar, ferrule) counts at 35 % of its area
    win = [k for k in range(a_, b_ + 1) if abs(k) * SLICE <= (vote or VOTE)]
    rmin = min(stat[k][1][3] for k in win) / MUW
    best = None
    for k in win:
        nbr = [j for j in win if np.linalg.norm(stat[j][1] - stat[k][1]) <= COLTOL / 2]
        area = sum(stat[j][2] for j in nbr) * (1.0 if stat[k][1][3] / MUW <= rmin + 0.1 else 0.35)
        if best is None or area > best[0]: best = (area, k, nbr)
    seed = wmedian(np.array([stat[j][1] for j in best[2]]), np.array([stat[j][2] for j in best[2]]))
    match = {k for k in range(a_, b_ + 1) if np.linalg.norm(stat[k][1] - seed) <= COLTOL}
    # 3. keep the matching slices of the hand zone plus those reached from them across gaps <= MAXSKIP
    keep = {k for k in win if k in match}
    for step in (1, -1):
        k = max(keep) if step > 0 else min(keep); gap = 0
        while a_ <= k + step <= b_:
            k += step
            if k in match: keep.add(k); gap = 0
            else:
                gap += 1
                if gap * SLICE > MAXSKIP: break
    ks = np.array(sorted(keep)); tlo, thi = (ks.min() - 0.5) * SLICE, (ks.max() + 0.5) * SLICE
    sel = thin & np.isin(idx, ks)
    log.append(f'axis {np.round(ax, 2).tolist()} r0 {r0 * 1000:.1f} mm, thin segment t [{(a_ - .5) * SLICE:+.3f}, {(b_ + .5) * SLICE:+.3f}] m, '
               f'grip t [{tlo:+.3f}, {thi:+.3f}] m ({len(ks)} of {ks.max() - ks.min() + 1} slices), material Lab {np.round(seed[:3], 1).tolist()} MU {np.round(seed[3:] / MUW, 2).tolist()}')
    return sel, dict(axis=ax, r0=r0, t=(tlo, thi), c0=c0)

def uv_islands(uv, tri):
    """triangle -> UV island id (triangles sharing a UV-space vertex)"""
    key = np.round(uv * 8192).astype(np.int64); _, vk = np.unique(key[:, 0] * 100000 + key[:, 1], return_inverse=True)
    par = np.arange(vk.max() + 1)
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for t in tri:
        r = [f(vk[i]) for i in t]
        for q in r[1:]: par[q] = r[0]
    lab_ = np.array([f(vk[t[0]]) for t in tri]); return np.unique(lab_, return_inverse=True)[1]

def detect_shield(ry, rx, rt, rp, rw, pos, uv, tri, bc, mu, log):
    """Shields have no modelled grip or strap (checked on all 5). Handle side = the inside face, i.e. UV islands whose
    surface faces the arm (the origin side of the thickness axis; area-weighted mean normal component > 0.5).
    Texels also used by outward surface (mirrored UVs) are left out, so the outside never changes. Among the remaining
    inside islands the material covering the largest area is chosen (Lab + MU as for grips); islands of that material
    are selected; as for grips, a material with MU red > lowest + 0.1 counts at 35 % of its area."""
    n = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]); ar = 0.5 * np.linalg.norm(n, axis=1)
    nn = n / (2 * ar[:, None] + 1e-12)
    ext = pos.max(0) - pos.min(0); th = int(np.argmin(ext)); sgn = 1.0 if pos[:, th].mean() > 0 else -1.0
    toarm = -sgn * nn[:, th]
    il = uv_islands(uv, tri); ni = il.max() + 1
    face = np.bincount(il, ar * toarm, ni) / np.maximum(np.bincount(il, ar, ni), 1e-12)
    inside_t = face[il] > 0.5
    H, W = bc.shape[:2]
    outer = np.zeros((H, W), bool); outer[ry[~inside_t[rt]], rx[~inside_t[rt]]] = True
    cand = inside_t[rt] & ~outer[ry, rx]
    F = np.concatenate([lab(bc[ry, rx, :3] / 255.0), mu[ry, rx, :2] / 255.0 * MUW], 1)
    isl_t = il[rt]; feats = {}
    for i in np.unique(isl_t[cand]):
        m = cand & (isl_t == i)
        if rw[m].sum() > 0: feats[i] = (wmedian(F[m], rw[m]), float(rw[m].sum()))
    if not feats:
        log.append(f'thickness axis {"xyz"[th]}: no inside surface with its own texels'); return np.zeros(len(rp), bool)
    best = None; rmin = min(fi[3] for fi, ai in feats.values()) / MUW
    for i, (fi, ai) in feats.items():
        area = sum(aj for fj, aj in feats.values() if np.linalg.norm(fj - fi) <= COLTOL / 2) * (1.0 if fi[3] / MUW <= rmin + 0.1 else 0.35)
        if best is None or area > best[0]: best = (area, i)
    seed = feats[best[1]][0]
    pick = [i for i, (fi, ai) in feats.items() if np.linalg.norm(fi - seed) <= COLTOL]
    sel = cand & np.isin(isl_t, pick)
    tot = sum(a for f, a in feats.values())
    log.append(f'thickness axis {"xyz"[th]}, inside islands {int((face > 0.5).sum())}/{ni}, with own texels {len(feats)} '
               f'({tot * 1e4:.0f} cm2); chosen material Lab {np.round(seed[:3], 1).tolist()} MU {np.round(seed[3:] / MUW, 2).tolist()}: '
               f'{len(pick)} islands, {sum(feats[i][1] for i in pick) * 1e4:.0f} cm2')
    return sel

def accent_mask(bc, spec):
    L = lab(bc[..., :3] / 255.0); C = np.hypot(L[..., 1], L[..., 2]); h = np.degrees(np.arctan2(L[..., 2], L[..., 1])); m = np.zeros(bc.shape[:2], bool)
    for a, b, c, lo, hi in spec: m |= ((h - a) % 360 <= b - a) & (C >= c) & (L[..., 0] >= lo) & (L[..., 0] <= hi)
    return m

# ------------------------------------------------------------------ texture work
def box_down(a, w, h):
    return np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((w, h), Image.BOX))
def encode_level(t, lv, img_f, orig_blocks=None, keep=None):
    """img_f [h,w,4] float 0..255 at this level -> blocks for the level (pad by edge repeat)."""
    w, h, W, Hh, bh = B.level_geom(t, lv)
    pad = np.zeros((Hh * 8, W * 8, 4), np.float32); pad[:h, :w] = img_f
    pad[:, w:] = pad[:, w - 1:w]; pad[h:, :] = pad[h - 1:h, :]
    bl = B.astc_encode(np.clip(pad + 0.5, 0, 255).astype(np.uint8)).copy()
    if orig_blocks is not None: bl[keep] = orig_blocks[keep]
    return bl
def rebuild_tex(t, level_imgs, changed=None):
    """level_imgs[lv] float [h,w,4]; changed[lv] bool [h,w] (None = all). Returns new data bytes."""
    data = bytes(t.data)
    for lv in range(t.mips):
        w, h, W, Hh, bh = B.level_geom(t, lv)
        if changed is None: bl = encode_level(t, lv, level_imgs[lv])
        else:
            ch = np.zeros((Hh * 8, W * 8), bool); ch[:h, :w] = changed[lv]
            keep = ~ch.reshape(Hh, 8, W, 8).any((1, 3))
            if keep.all(): continue
            bl = encode_level(t, lv, level_imgs[lv], B.level_blocks(t, lv), keep)
        data = B.put_level_blocks(data, t, lv, bl)
    return data

# ------------------------------------------------------------------ per model
def process(mid, rel, kind, tier, out_root, prev_dir):
    log = []
    srcroot = MODFS if os.path.exists(f'{MODFS}/{rel}.bfres.zst') else ROMFS
    if srcroot == MODFS and (mid.split('/')[-1] + '_CM').encode() in B.zread(f'{MODFS}/{rel}.matb.zst'):
        srcroot = ROMFS     # the mod copy is this script's own output: rebuild from the game's file (idempotent re-runs)
    log.append(f'source: {"MOD copy" if srcroot == MODFS else "update romfs"} {srcroot}/{rel}')
    d = B.zread(f'{srcroot}/{rel}.bfres.zst'); mb_raw = B.zread(f'{srcroot}/{rel}.matb.zst')
    arr, off, size = B.bfres_bntx(d); x = d[off:off + size]; bx = B.bntx_parse(x)
    assert B.bntx_build(bx) == x, 'BNTX rebuild not identical'
    T = {tt.name.decode(): tt for tt in bx['texs']}
    bcn, mun, nmn, cmn = mid + '_BC', mid + '_MU', mid + '_NM', mid + '_CM'
    assert cmn not in T and bcn in T and mun in T, list(T)
    tb = T[bcn]; assert tb.fmt == 0x3406 and T[mun].fmt == 0x3401
    bc = tex_level0(tb); mu = tex_level0(T[mun], srgb=False)
    if mu.shape[:2] != bc.shape[:2]: mu = np.asarray(Image.fromarray(mu).resize(bc.shape[1::-1], Image.NEAREST))
    H, W = bc.shape[:2]
    shapes = [s for s in B.bfres_shapes(d) if not s[0].startswith('ShadowModel')]
    assert len(shapes) == 1, [s[0] for s in shapes]
    name, pos, uv, tri, attrs = shapes[0]
    ry, rx, rt, rp, rw = rasterise(pos, uv, tri, W, H)
    if kind == 'shield': sel = detect_shield(ry, rx, rt, rp, rw, pos, uv, tri, bc, mu, log); info = None
    else: sel, info = detect_grip(ry, rx, rp, rw, bc, mu, log, reach=REACH.get(kind, 0.15), vote=VOTEK.get(kind))
    acc = np.zeros((H, W), bool)
    if mid in ACCENT:
        a_ = accent_mask(bc, ACCENT[mid]); acc[ry[~sel], rx[~sel]] = True; acc &= a_
        acc[ry[sel], rx[sel]] = False; sel = sel | acc[ry, rx]; log.append(f'accent texels {int(acc.sum())}')
    covered = np.zeros((H, W), bool); covered[ry, rx] = True
    mask = np.zeros((H, W), bool); mask[ry[sel], rx[sel]] = True
    # texels shared (mirrored or reused UVs) with unselected surface elsewhere: they get the colour there too
    other = np.zeros((H, W), bool); other[ry[~sel], rx[~sel]] = True
    shared = mask & other
    m = mask.copy()
    for _ in range(3):                       # dilate into the empty gutter only
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = m | (g & ~covered)
    maskd = m
    nsel = int(mask.sum()); log.append(f'handle texels {nsel} ({100 * nsel / max(1, covered.sum()):.1f} % of covered), shared with unselected surface {int(shared.sum())}')
    if nsel == 0:
        log.append('NO HANDLE FOUND - model skipped, nothing written'); return log, [], None
    # ---- BC: neutral + lifted on the handle
    bcf = bc.astype(np.float32) / 255
    g = bcf[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    gm = float(g[mask & ~acc].mean()) if (mask & ~acc).any() else float(g[mask].mean())
    if acc.any():      # accents: lifted by their own mean brightness (the gutter around them too)
        near = acc.copy()
        for _ in range(3): q = near.copy(); q[1:] |= near[:-1]; q[:-1] |= near[1:]; q[:, 1:] |= near[:, :-1]; q[:, :-1] |= near[:, 1:]; near = q
        gm = np.where(acc | (near & maskd & ~mask), float(g[acc].mean()), gm)
    ng = np.clip(np.maximum(0.62, gm) * (np.maximum(g, 1e-3) / gm) ** 0.85, 0.04, 1.0)
    keep_chroma = 0.2
    neu = ng[..., None] * (1 - keep_chroma) + bcf[..., :3] * (ng / np.maximum(g, 1e-3))[..., None] * keep_chroma
    nbc = bcf.copy(); nbc[maskd, :3] = np.clip(neu[maskd], 0, 1)
    dflt = np.clip(bcf[mask, :3].mean(0) / np.maximum(nbc[mask, :3].mean(0), 1e-3), 0, 1)
    log.append(f'handle mean luminance {float(g[mask].mean()):.3f} -> {float((nbc[mask, :3] @ np.array([0.299, 0.587, 0.114])).mean()):.3f}; default ChangeColorR0 {[round(float(v), 3) for v in dflt]}')
    # ---- mip images
    orig_lv = []; new_lv = []; chg = []; cm_lv = []
    cm0 = np.zeros((H, W, 4), np.float32); cm0[..., 3] = 255; cm0[maskd, 0] = 255
    md = maskd.astype(np.float32)
    for lv in range(tb.mips):
        w, h, Wb, Hb, bh = B.level_geom(tb, lv)
        o = B.astc_decode(B.level_blocks(tb, lv))[:h, :w].astype(np.float32)
        if lv == 0: n_ = nbc * 255; c_ = maskd
        else:
            ml = box_down(md, w, h)
            down = np.stack([box_down(nbc[..., k] * 255, w, h) for k in range(4)], -1)
            n_ = o * (1 - ml[..., None]) + down * ml[..., None]; c_ = ml > 0
        new_lv.append(n_); chg.append(c_)
        cm_lv.append(cm0 if lv == 0 else np.stack([box_down(cm0[..., k], w, h) for k in range(4)], -1))
    tb_new = B.Tex(); tb_new.__dict__.update(tb.__dict__); tb_new.data = rebuild_tex(tb, new_lv, chg)
    tc = B.Tex(); tc.__dict__.update(tb.__dict__); tc.name = cmn.encode(); tc.brti = bytearray(tb.brti)
    tc.data = rebuild_tex(tb, cm_lv)
    texs = [tb_new if tt.name == bcn.encode() else tt for tt in bx['texs']] + [tc]
    texs.sort(key=lambda tt: tt.name)
    order = list(bx['order']); order.insert(order.index(bcn.encode()), cmn.encode())
    nbx = dict(bx, texs=texs, order=order); nx = B.bntx_build(nbx)
    nd = B.bfres_replace_bntx(d, nx)
    # ---- matb
    mb = B.matb_parse(mb_raw); assert len(mb['mats']) == 1
    mt = mb['mats'][0]; mname = B._cs(mt['name'])
    assert (mname == b'Mat_Acc') if kind == 'shield' else mname.startswith(b'Mat_Wep'), mname   # the game matches 7 chars (Mat_Wep3)
    assert (mt['shader'] == b'Dress_ColorMask') if kind == 'shield' else mt['shader'] in SHADER, mt['shader']
    assert not any(p[0].startswith(b'ChangeColor') for p in mt['params'])
    hashes = {e[0x2c:0x34] for e in mt['texs']}; assert len(hashes) == 1, 'texture entries carry different file hashes'
    tn = [B._cs(e[4:0x2c]) for e in mt['texs']]
    assert tn[:3] == [bcn.encode(), mun.encode(), nmn.encode()] and all(t.endswith(b'_EM') for t in tn[3:]) and len(tn) <= 4, tn
    if kind != 'shield': mt['shader'] = SHADER[mt['shader']]
    newp = [(b'ChangeColor%s0' % ch, [round(float(v), 3) for v in dflt], None) for ch in (b'R', b'G', b'B')]
    at = next((i for i, p in enumerate(mt['params']) if p[0].startswith((b'Dissolve', b'Emission'))), len(mt['params']))
    mt['params'] = mt['params'][:at] + newp + mt['params'][at:]
    mt['texs'] = mt['texs'][:3] + [B.matb_tex_entry(CM_SLOT, cmn.encode(), hashes.pop())] + mt['texs'][3:]   # BC MU NM CM (EM), as CD_298
    nm_raw = B.matb_build(mb)
    # ---- checks
    checks = verify(d, nd, x, bx, mb_raw, nm_raw, mid, mask, maskd, log)
    # ---- write
    for ext, data in (('bfres', nd), ('matb', nm_raw)):
        B.zwrite(f'{out_root}/{rel}.{ext}.zst', data)
    log.append(f'written {out_root}/{rel}.bfres.zst ({len(nd)} bytes, was {len(d)}), .matb.zst ({len(nm_raw)}, was {len(mb_raw)})')
    pv = preview(mid, kind, tier, pos, uv, tri, bc, mask, nbc, info, prev_dir) if prev_dir else None
    return log, checks, pv

def verify(d, nd, x, bx, mb_raw, nm_raw, mid, mask, maskd, log):
    """parse the written files again and compare with the source."""
    out = []
    arr2, off2, size2 = B.bfres_bntx(nd); arr, off, size = B.bfres_bntx(d)
    assert off2 == off
    a = bytearray(d[:off]); struct.pack_into('<I', a, 0x18, B.I(nd, 0x18)); struct.pack_into('<I', a, 0x1c, len(nd)); struct.pack_into('<I', a, arr + 8, size2)
    assert bytes(a) == nd[:off], 'bfres bytes before the BNTX differ beyond the 3 size/offset fields'
    out.append('bfres head identical except rlt offset, file size, ext-file size')
    r1, r2 = B.I(d, 0x18), B.I(nd, 0x18); t1 = bytearray(d[r1:]); t2 = bytearray(nd[r2:])
    struct.pack_into('<I', t1, 4, r2); ns = B.I(d, r1 + 8); struct.pack_into('<I', t1, 0x10 + 0x18 * (ns - 1) + 0x0c, B.I(nd, r2 + 0x10 + 0x18 * (ns - 1) + 0x0c))
    assert bytes(t1) == bytes(t2), 'relocation table differs beyond offset/last section size'
    out.append('bfres relocation table identical except its own offset and the BNTX section size')
    nbx = B.bntx_parse(nd[off2:off2 + size2]); assert B.bntx_build(nbx) == nd[off2:off2 + size2]
    T0 = {t.name: t for t in bx['texs']}; T1 = {t.name: t for t in nbx['texs']}
    assert set(T1) == set(T0) | {(mid + '_CM').encode()}
    for nm, t in T0.items():
        u = T1[nm]
        assert u.brti[0x10:0x60] == t.brti[0x10:0x60] and u.rel == t.rel and u.size == t.size
        if nm != (mid + '_BC').encode(): assert u.data == t.data, nm
    out.append('BNTX re-parsed; MU/NM byte-identical, BRTI fields of all old textures identical')
    tb0, tb1, tc = T0[(mid + '_BC').encode()], T1[(mid + '_BC').encode()], T1[(mid + '_CM').encode()]
    assert tc.brti[0x10:0x60] == tb0.brti[0x10:0x60]
    # BC outside the dilated handle: decoded level 0 identical
    o = tex_level0(tb0).astype(int); n = tex_level0(tb1).astype(int)
    blk = maskd.reshape(maskd.shape[0] // 8, 8, maskd.shape[1] // 8, 8).any((1, 3))
    outside = ~np.repeat(np.repeat(blk, 8, 0), 8, 1)
    assert (o[outside] == n[outside]).all(), 'BC changed outside the handle blocks'
    cm = tex_level0(tc).astype(int)
    err_in = float(np.abs(cm[mask, 0] - 255).mean()); err_out = float(cm[~maskd, 0].mean()); gb = int(cm[..., 1:3].max())
    out.append(f'BC level 0 unchanged outside handle blocks; CM decoded: red on handle mean err {err_in:.2f}, red off handle mean {err_out:.2f}, max green/blue {gb}')
    m0, m1 = B.matb_parse(mb_raw), B.matb_parse(nm_raw)
    assert B.matb_build(m0) == mb_raw and B.matb_build(m1) == nm_raw
    a, b = m0['mats'][0], m1['mats'][0]
    assert b['texs'][:3] + b['texs'][4:] == a['texs'] and [p for p in b['params'] if not p[0].startswith(b'ChangeColor')] == a['params']
    out.append('matb re-parsed; old params and texture entries unchanged')
    log.extend(out); return out

def preview(mid, kind, tier, pos, uv, tri, bc, mask, nbc, info, prev_dir):
    S = 256; bcf = bc[..., :3].astype(float) / 255
    ov = bcf.copy(); ov[mask] = ov[mask] * 0.4 + np.array([1, 0.85, 0]) * 0.6
    tinted = nbc[..., :3].copy(); tinted[mask] = tinted[mask] * TINT     # mock: base x colour where mask = 1
    ov_i = np.asarray(Image.fromarray((ov * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR))
    if kind == 'shield': Rm = [RD.rot(0, -np.pi / 2), RD.rot(0.5, -1.0)]; focus = None
    else:
        ax = info['axis']; up = ax / np.linalg.norm(ax)
        # view: model axis -> screen up, look along the thinnest direction
        ext = pos.max(0) - pos.min(0)
        side = np.cross(up, np.eye(3)[int(np.argmin(ext))])
        if np.linalg.norm(side) < 1e-3: side = np.cross(up, np.eye(3)[(int(np.argmin(ext)) + 1) % 3])
        side /= np.linalg.norm(side); fwd = np.cross(side, up)
        R0 = np.stack([side, up, fwd]); Rm = [R0, RD.rot(0.7, 0.25) @ R0]
        tl, th = info['t']; c0 = info.get('c0', np.zeros(3))
        span = max(th - tl, 0.08); focus = np.array([c0 + up * (tl - span * 0.6), c0 + up * (th + span * 0.6),
                                                      c0 + side * span * 0.8, c0 - side * span * 0.8])
    full = RD.render(pos, uv, tri, tinted, Rm[0], S=S)
    ztri = tri
    if kind == 'gauntlet':                   # cut-away: only surface within 6 cm of the grip axis (the bar sits inside the shell)
        cen = pos[tri].mean(1) - info['c0']; tt = cen @ info['axis']
        ztri = tri[np.linalg.norm(cen - tt[:, None] * info['axis'], axis=1) < 0.06]
    zoom = RD.render(pos, uv, ztri, tinted, Rm[1], S=S, focus=focus)
    orig = RD.render(pos, uv, ztri, bcf, Rm[1], S=S, focus=focus)
    tile = np.concatenate([ov_i, orig, zoom, full], 1)
    im = Image.fromarray(tile); dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 4 * S, 14), fill=(0, 0, 0)); dr.text((3, 1), f'{mid}  {tier} {kind}   [BC+mask | vanilla zoom | tinted mock (red) zoom | tinted full]' + (' (zoom = cut-away)' if kind == 'gauntlet' else ''), fill=(255, 255, 255))
    os.makedirs(prev_dir, exist_ok=True); p = f'{prev_dir}/{mid}.png'; im.save(p); return p

def main():
    args = sys.argv[1:]
    if not args or args[0].startswith('-'): print(__doc__); sys.exit(1)
    out_root = os.path.abspath(args[0]); args = args[1:]; prev = None
    if '--preview' in args:
        i = args.index('--preview'); prev = os.path.abspath(args[i + 1]); del args[i:i + 2]
    for bad in ('/mnt/user-data/uploads', ROMFS):
        assert not out_root.startswith(os.path.realpath(bad)) and not out_root.startswith(bad), 'refusing to write into the game dump'
    only = set(args); report = {}; tiles = []
    for mid, rel, kind, tier in MODELS:
        if only and mid not in only: continue
        print('==', mid, tier, kind, flush=True)
        try: log, checks, pv = process(mid, rel, kind, tier, out_root, prev)
        except Exception as e:
            import traceback; print('   FAILED', mid, type(e).__name__, e); traceback.print_exc(limit=2); report[mid] = dict(kind=kind, failed=repr(e)); continue
        for l in log: print('  ', l)
        report[mid] = dict(kind=kind, tier=tier, log=log); tiles.append(pv)
    if prev:
        json.dump(report, open(f'{prev}/report.json', 'w'), indent=1)
        ims = [Image.open(p) for p in tiles if p]
        if ims:
            cols = 2; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
            sheet = Image.new('RGB', (cols * w, rows * h), (20, 20, 20))
            for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
            sheet.save(f'{prev}/sheet.png'); print('sheet', f'{prev}/sheet.png')

if __name__ == '__main__':
    main()
