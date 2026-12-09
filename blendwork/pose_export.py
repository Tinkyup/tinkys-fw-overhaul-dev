"""Pose a rider + mount + weapon from the game's clips, settle the cloth with the outfit file's own cloth data (gcloth.gsettle, a static
rest, not the game's dynamics), measure clipping and save the meshes for Blender (blendwork/<tag>/<pose>.npz).
Usage: python3 pose_export.py <tag> <outfit> <mount> <armour,...> <clip set> <W> <clip name:frac,...>"""
import sys, os, re, pickle, multiprocessing as mp
sys.path[:0] = ['/mnt/c/Users/cheng/AppData/Local/Temp']
from gx import *
import fz6
def step1(m):   # fz3.step1 on the file as packed (mod folder first)
    b = Body(m); U = udm(b); o = {}
    for g, js in groups(b).items():
        js = sorted(js); r = js[0][2]; x = b.par[r]; sk = False
        while x:
            if re.search('Skir|Apro', x): sk = True
            x = b.par[x]
        if sk or any(len(U[n].get('cloth_param2', [])) > 2 and U[n]['cloth_param2'][2] > 0 for _, _, n in js) or any(U[n].get('cloth_flag', [0])[0] for _, _, n in js): continue
        q = list(U[r].get('cloth_param2', [0., 0.])) + [0., 0., 0.]; o[r] = {'cloth_param2': [q[0], q[1], 1.]}
    return o
OUTD = '/home/claude/blendwork/'
def lance_tris(Lw):
    o = Lw[:3, 3]; z = Lw[:3, 2] / np.linalg.norm(Lw[:3, 2]); u = np.cross(z, [0, 1, 0]); u /= np.linalg.norm(u); w_ = np.cross(z, u); TT = []
    for t0 in np.linspace(-1.1, 1.1, 45)[:-1]:
        c = [o + z * t0, o + z * (t0 + 2.2 / 44)]
        for a_, b_ in ((u, w_), (w_, -u), (-u, -w_), (-w_, u)):
            pp = [c[0] + .015 * a_, c[1] + .015 * a_, c[1] + .015 * b_, c[0] + .015 * b_]; TT += [[pp[0], pp[1], pp[2]], [pp[0], pp[2], pp[3]]]
    return np.array(TT)
COPY = {'CD_045q': 'CD_045y', 'CD_037q': 'CD_037y', 'CD_027q': 'CD_027y', 'CD_017q': 'CD_017y'}   # mount_variant copies
import json as _j
if os.path.exists('/home/claude/blendwork/fixes.json'): COPY.update({f['new']: f['src'] for f in _j.load(open('/home/claude/blendwork/fixes.json'))})   # Blender-pass copies (clothfix.py)
def mkbody(m):
    b = Body(m)
    if m in COPY:   # the copy keeps the source's stored inverse bind matrices; only the rest rotations changed
        IB = Body(COPY[m]).W0
        def skin(W, b=b, IB=IB):
            M = np.array([W[b.NM[mm]] @ (np.linalg.inv(IB[b.NM[mm]]) if k < b.ns else np.eye(4)) for k, mm in enumerate(b.mtb)])
            return [np.einsum('nk,nkij,nj->ni', w, M[i], np.c_[p, np.ones(len(p))])[:, :3] for n, p, t, i, w in b.sh]
        b.skin = skin
    return b
def narrow(b, hl, x0, k, ylo, yhi):
    """bind-pose mesh edit: cape vertices outside |x| > x0 pulled toward x0 by factor k (1 = unchanged), full below ylo, fading out to yhi"""
    out = []
    for (nm, p, t, i, w), n in zip(b.sh, b.main()):
        p = p.copy(); c = np.array([bool(re.search(hl, x)) for x in n]); ax = np.abs(p[:, 0]); f = np.clip((yhi - p[:, 1]) / max(yhi - ylo, 1e-6), 0, 1)
        sel = c & (ax > x0); nx = x0 + (ax - x0) * (1 - (1 - k) * f); p[sel, 0] = np.sign(p[sel, 0]) * nx[sel]; out.append((nm, p, t, i, w))
    return out
def corner(b, hl, x0, x1, y1, k):
    """bind-pose mesh edit: shorten the cape's side corners. Below y1, height above the hem compressed toward y1 by k at |x| >= x1,
    blending to unchanged at |x| <= x0 (the middle keeps its length)"""
    out = []
    for (nm, p, t, i, w), n in zip(b.sh, b.main()):
        p = p.copy(); c = np.array([bool(re.search(hl, x)) for x in n]); s_ = np.clip((np.abs(p[:, 0]) - x0) / max(x1 - x0, 1e-6), 0, 1); s_ = s_ * s_ * (3 - 2 * s_)
        sel = c & (p[:, 1] < y1); kk = 1 - (1 - k) * s_; p[sel, 1] = y1 - (y1 - p[sel, 1]) * kk[sel]; out.append((nm, p, t, i, w))
    return out
EXP = {}   # experiments: 'ovr' cloth overrides, 'bcol' / 'mcol' collider {bone: [radius, length]}, 'Q' {root: local rotation}, 'save' False
def one(a):
    if len(a) > 9: EXP.clear(); EXP.update(a[9]); a = a[:9]   # workers start fresh (Python 3.14 forkserver): experiments travel with the job
    tag, m, horse, arms, cs, W, name, frac, hl = a
    b = mkbody(m)
    if EXP.get('narrow'): b.sh = narrow(b, hl, *EXP['narrow'])
    if EXP.get('corner'): b.sh = corner(b, hl, *EXP['corner'])
    o = step1(m); [o.setdefault(k, {}).update(v) for k, v in EXP.get('ovr', {}).items()]; mt = Body(horse) if horse else None; AR = [Body(x) for x in arms]; d, A, M = clip((cs, W, name))
    F = int((A.frames - 1) * frac); Wr = b.pose(d, A, F); Wm = mt.pose(d, M, F) if mt else None; Wa = [x.pose(d, M, F) for x in AR]
    if mt:
        h = Wm['Jnt_C_Neck1'][:3, 3] - Wm['Jnt_C_Hip'][:3, 3]; hd = np.arctan2(h[0], h[2]); cs_, sn = np.cos(hd), np.sin(hd); R = np.eye(4); R[:3, :3] = [[cs_, 0, -sn], [0, 1, 0], [sn, 0, cs_]]
        L = [{k: R @ v for k, v in w.items()} for w in [Wr, Wm] + Wa]; cx = L[1]['Jnt_C_Hip'][0, 3]
        for w in L:
            for k in w: w[k][0, 3] -= cx
        Wr, Wm, Wa = L[0], L[1], L[2:]
    if EXP.get('Q'): Wr = fz6.applyQ(b, Wr, EXP['Q'])
    Wset, _ = gsettle(b, Wr, gcols(b, Wr, EXP.get('bcol', {})), (gcols(mt, Wm, EXP.get('mcol', {})) + (sum([gcols(x, w, EXP.get('acol', {})) for x, w in zip(AR, Wa)], []) if EXP.get('armour_cols') else [])) if mt else [], pat='.', ovr=o); Qm = b.skin(Wset); mn = b.main()
    isc = lambda n: np.array([bool(re.search(hl, x)) for x in n])
    body = np.concatenate([q[s[2][~isc(n)[s[2]].any(1)]] for q, s, n in zip(Qm, b.sh, mn)]); cape = np.concatenate([q[s[2][isc(n)[s[2]].any(1)]] for q, s, n in zip(Qm, b.sh, mn)])
    cv = np.concatenate([q[isc(n)] for q, n in zip(Qm, mn)])
    mount = np.concatenate([q[s[2]] for x, w in ([(mt, Wm)] if mt else []) + list(zip(AR, Wa)) for q, s in zip(x.skin(w), x.sh)]) if mt else np.zeros((0, 3, 3))
    db = depth(field(body), cv); ins_b = round(float((db > .01).mean() * 100), 1)
    ins_m = round(float((depth(field(mount), cv) > .02).mean() * 100), 1) if len(mount) else None
    Lw = Wset['Loc_R_Weapon']; lc = (lance_cross(cape, Lw), lance_cross(cape, Lw, .03))
    if EXP.get('pervert'):   # bind position of each cape vertex and how deep it sits in the mount / his body in this pose
        bp = np.concatenate([p_[isc(n)] for (nm, p_, t, i, w), n in zip(b.sh, mn)])
        return a[6] + '_%02d' % round(frac * 100), bp, depth(field(mount), cv) if len(mount) else None, db
    if not EXP.get('save', True): return a[6] + '_%02d' % round(frac * 100), ins_b, ins_m, lc
    os.makedirs(OUTD + tag, exist_ok=True); pn = '%s_%02d' % (name, round(frac * 100))
    np.savez_compressed(OUTD + tag + '/' + pn + '.npz', body=body.astype('f4'), cape=cape.astype('f4'), mount=mount.astype('f4'), lance=lance_tris(Lw).astype('f4'))
    return pn, ins_b, ins_m, lc
if __name__ == '__main__':
    tag, m, horse, arms, cs, W, poses = sys.argv[1:8]; hl = sys.argv[8] if len(sys.argv) > 8 else '__M[ltr]_'
    J = [(tag, m, horse if horse != '-' else None, [x for x in arms.split(',') if x and x != '-'], cs, W, p.split(':')[0], float(p.split(':')[1]), hl) for p in poses.split(',')]
    with mp.Pool(min(10, len(J))) as P: X = P.map(one, J, chunksize=1)
    print('pose | cape verts >1cm inside his body % | >2cm inside mount+armour % | lance crossings (thin, 3 cm)')
    for r in X: print(*r, sep=' | ')
    pickle.dump(X, open(OUTD + tag + '/stats.pkl', 'wb'))
