"""Blender pass survey: every unit / class / weapon look from units.pkl, posed in its own clips (idle + three attack moments), cloth
settled (gcloth.gsettle with the outfit file's own data + the mount switch the pack forces on, mount_cloth_lite), measured per cloth group:
  body  = % of the group's vertices more than 1.5 cm inside the rider's own body, counting only vertices whose strongest bone is two or
          more joints down the chain (the attached top sits under collars and belts in the game files too)
  mount = % more than 2 cm inside mount + armour meshes (the game lets cloth meet only the bare mount's colliders)
  weap  = weapon axis crossings (thin) and within 3 cm, weapon = principal axis of the weapon mesh in the hand (Loc_R/L_Weapon)
usage: survey.py [unit filter regex] -> blendwork/survey.pkl"""
import sys, os, re, pickle, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
from gx import *
import bfres as AB2
from pose_export import step1, mkbody
D = pickle.load(open('/home/claude/blendwork/units.pkl', 'rb'))
def clipf(sets, W, name):
    for s in sets:
        for r in (MOD, RR):
            p = r + 'Animation/AB/%s/%s/AB_%s_%s_%s.bfres.zst' % (s, W, s, W, name)
            if os.path.exists(p): d = AB2.load(p); F = AB2.fskas(d); return d, F[0], (F[1] if len(F) > 1 else None)
    return None
def sets_of(anim):
    return [x.strip('&').replace('AB_', '').rsplit('_', 1)[0] for x in anim.split('|')] if anim else []
_B = {}
def B_(m):
    if m not in _B:
        if re.match('W\d_|S_', m):
            for r in (MOD, RR):
                pth = r + 'Character/W/%s/%s.bfres.zst' % (m, m) if m[0] == 'W' else r + 'Character/S/%s/%s.bfres.zst' % (m, m)
                if os.path.exists(pth): _B[m] = Body(m, pth); break
            else: raise FileNotFoundError(m)
        else: _B[m] = mkbody(m)
    return _B[m]
def weapon_axis(m, Wl):
    try: w = B_(m)
    except Exception: return None
    import bfresw
    sh = [p for n, p, uv, t, a in bfresw.bfres_shapes(w.d) if 'hadow' not in n]
    P = np.concatenate(sh) if sh else None
    if P is None or not len(P): return None
    c = P.mean(0); u, s, vt = np.linalg.svd(P - c, full_matrices=False); ax = vt[0]; t = (P - c) @ ax
    a, b = c + ax * t.min(), c + ax * t.max(); M = Wl
    return (M[:3, :3] @ a + M[:3, 3], M[:3, :3] @ b + M[:3, 3])
def seg_cross(T, a, b, r=0.):
    if r == 0: return int(tri_hits(T, a, b - a).sum()) if len(T) else 0
    d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, 0]); u = u / max(np.linalg.norm(u), 1e-6); v = np.cross(d, u)
    return int(sum(tri_hits(T, a + r * o, b - a).sum() for o in (u, -u, v, -v)))
from scipy.spatial import cKDTree
_U = np.array([(a, b_) for a in np.linspace(0, 1, 5) for b_ in np.linspace(0, 1, 5) if a + b_ <= 1])
def sdepth(T, P, reach=.06):
    """how far each point sits behind the nearest surface of triangles T (outward winding), 0 if in front or further than reach"""
    if not len(T) or not len(P): return np.zeros(len(P))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 1e-10; T = T[ok]; n = n[ok] / a[ok, None]
    S = (T[:, None, 0] + (T[:, None, 1] - T[:, None, 0]) * _U[None, :, :1] + (T[:, None, 2] - T[:, None, 0]) * _U[None, :, 1:]).reshape(-1, 3)
    N = np.repeat(n, len(_U), 0); dist, ix = cKDTree(S).query(P, k=6, distance_upper_bound=reach)
    out = np.zeros(len(P)); good = np.isfinite(dist)
    ixc = np.where(good, ix, 0); d = ((S[ixc] - P[:, None]) * N[ixc]).sum(2); d[~good] = -1
    inside = (d > 0).sum(1) >= 4   # most nearby surface faces away from the point
    out[inside] = np.where(good[inside], d[inside], 0).max(1); return out
import collections as _co
def applyQ(b, W, Q):
    W = dict(W); kids = _co.defaultdict(list)
    for k, p in b.par.items(): kids[p].append(k)
    for r, q in Q.items():
        N = W[r].copy(); N[:3, :3] = W[r][:3, :3] @ q; T_ = N @ np.linalg.inv(W[r]); st = [r]
        while st:
            k = st.pop(); W[k] = T_ @ W[k] if k != r else N; st += kids[k]
    return W
DUMP = {}
POSES = [('IdleLoop', 0.), ('IdleLoop', .5), ('Attack1', .1), ('Attack1', .2), ('Attack1', .3), ('Attack2', .15), ('AttackC', .15), ('AttackC', .3)]
def one(key):
    try: return one_(key)
    except Exception as e:
        import traceback; k = key['key'] if isinstance(key, dict) else key[0] if isinstance(key, tuple) and len(key) == 2 and isinstance(key[1], dict) else key
        return {'key': k, 'err': '%s: %s' % (type(e).__name__, e), 'poses': {}}
def one_(key):
    job = {}
    if isinstance(key, dict): job = key; key = job['key']
    elif isinstance(key, tuple) and len(key) == 2 and isinstance(key[1], dict): key, dd = key; job = {'dump': dd}
    DUMP.clear(); DUMP.update(job.get('dump', {})); poses = job.get('poses', POSES)
    u, j, W = key; L = dict(D['looks'][key]); out = {'key': key, 'look': L, 'poses': {}}
    for k_ in ('体モデル', '馬モデル', '馬衣装1', '馬衣装2'):
        if isinstance(L.get(k_), str): L[k_] = None if L[k_] == 'null' else L[k_].split('(')[0]   # '(-A)': parts hidden, same file
    m = L.get('体モデル')
    if not m: out['err'] = 'no body'; return out
    if m.endswith('#'): out['err'] = 'class outfit (shared, not the unit own)'; return out
    try: b = B_(m)
    except Exception as e: out['err'] = 'body %s' % e; return out
    if job.get('body'): m = job['body']; b = B_(m)
    o = step1(m); U = udm(b); G = groups(b)
    if not G: out['err'] = 'no cloth'; return out
    mt = B_(L['馬モデル']) if L.get('馬モデル') else None; AR = [B_(L[k]) for k in ('馬衣装1', '馬衣装2') if L.get(k)]
    for g, js in G.items():   # the pack forces the mount switch on for rider cloth outside skirts / aprons (mount_cloth_lite)
        r = sorted(js)[0][2]; x = b.par[r]; sk = False
        while x:
            if re.search('Skir|Apro', x): sk = True
            x = b.par[x]
        if not sk: q = list(U[r].get('cloth_param2', [0., 0.])) + [0., 0., 0.]; o.setdefault(r, {})['cloth_param2'] = [q[0], q[1], 1.]
    sets = sets_of(L.get('anim')); mn = b.main(); depthd = {}; BIND = {}
    for g, js in G.items():
        for a_, b__, n in js: depthd[n] = a_   # (joint depth in its chain, chain, name)
    for k_, v_ in job.get('ovr', {}).items(): o.setdefault(k_, {}).update(v_)
    for name, frac in poses:
        c = clipf(sets, W, name)
        if c is None: continue
        d, A, M = c; F = int((A.frames - 1) * frac); Wr = b.pose(d, A, F)
        if job.get('Q'): Wr = applyQ(b, Wr, job['Q'])
        Wm = mt.pose(d, M, F) if (mt and M is not None) else None; Wa = [x.pose(d, M, F) for x in AR] if Wm is not None else []
        try: Ws, _ = gsettle(b, Wr, gcols(b, Wr, job.get('bcol', {})), gcols(mt, Wm) if Wm is not None else [], pat='.', ovr=o)
        except Exception as e: out['poses'][(name, frac)] = 'settle %s' % e; continue
        Qm = b.skin(Ws); res = {}
        if DUMP and (name, frac) in DUMP.get(key, ()):
            hl = DUMP[key][(name, frac)]; isc = [np.array([bool(re.search(hl, x)) for x in n_]) for n_ in mn]
            T1 = np.concatenate([q[s[2][~ic[s[2]].any(1)]] for q, s, ic in zip(Qm, b.sh, isc)]); T2 = np.concatenate([q[s[2][ic[s[2]].any(1)]] for q, s, ic in zip(Qm, b.sh, isc)])
            Tm = np.concatenate([q[s[2]] for x, w in [(mt, Wm)] + list(zip(AR, Wa)) for q, s in zip(x.skin(w), x.sh)]) if Wm is not None else np.zeros((0, 3, 3))
            os.makedirs('/home/claude/blendwork/dump', exist_ok=True)
            P0 = [p_ for n_, p_, t_, i_, w_ in b.sh]; B0 = np.concatenate([p_[s[2][~ic[s[2]].any(1)]] for p_, s, ic in zip(P0, b.sh, isc)]); H = []
            for q, p_, s, ic in zip(Qm, P0, b.sh, isc):
                hv = np.zeros(len(q), bool); ix = np.where(ic)[0]
                if len(ix):
                    hv[ix] = ((sdepth(T1, q[ix]) > .015) & ~(sdepth(B0, p_[ix]) > .005)) | ((sdepth(Tm, q[ix], .15) > .02) if len(Tm) else False)
                H.append(q[s[2][hv[s[2]].any(1)]])
            H = np.concatenate(H)
            np.savez_compressed('/home/claude/blendwork/dump/%s_%s_%s_%s_%02d.npz' % (u, j[4:], W, name, frac * 100), body=T1.astype('f4'), cape=T2.astype('f4'), mount=Tm.astype('f4'), lance=np.zeros((0, 3, 3), 'f4'), hit=H.astype('f4'))
        for g, js in G.items():
            jn = {n for _, _, n in js}; hasv = {x for n_ in mn for x in set(n_.tolist()) if x in jn}
            t_ = next((t for t in (2, 1, 0) if any(depthd.get(n, 0) >= t for n in hasv)), 2); deep = {n for n in jn if depthd.get(n, 0) >= t_}   # owner 2026-12-09, Halvin: chains whose skin sits on the first 1-2 bones count from there
            isg = [np.isin(n_, list(jn)) for n_ in mn]; isd = [np.isin(n_, list(deep)) for n_ in mn]
            body = np.concatenate([q[s[2][~ig[s[2]].any(1)]] for q, s, ig in zip(Qm, b.sh, isg)]); cv = np.concatenate([q[idd] for q, idd in zip(Qm, isd)])
            ctri = np.concatenate([q[s[2][ig[s[2]].any(1)]] for q, s, ig in zip(Qm, b.sh, isg)])
            if not len(cv): continue
            if g not in BIND:   # layered by design: vertices already inside the rest of the body in the file's own rest pose don't count
                P0 = [p_ for n_, p_, t_, i_, w_ in b.sh]; isd0 = isd
                body0 = np.concatenate([p_[s[2][~ig[s[2]].any(1)]] for p_, s, ig in zip(P0, b.sh, isg)]); cv0 = np.concatenate([p_[idd] for p_, idd in zip(P0, isd0)])
                BIND[g] = sdepth(body0, cv0) > .005
            dd = sdepth(body, cv) > .015; dd &= ~BIND[g]
            rb = round(float(dd.mean() * 100), 1); rm = None
            if Wm is not None:
                Tm = np.concatenate([q[s[2]] for x, w in [(mt, Wm)] + list(zip(AR, Wa)) for q, s in zip(x.skin(w), x.sh)]); rm = round(float((sdepth(Tm, cv, .15) > .02).mean() * 100), 1)
            wx = []
            for hk, loc in (('右手', 'Loc_R_Weapon'), ('左手', 'Loc_L_Weapon')):
                if L.get(hk) and loc in Ws:
                    ax = weapon_axis(L[hk], Ws[loc])
                    if ax: wx.append((L[hk], seg_cross(ctri, *ax), seg_cross(ctri, *ax, .03)))
            res[g] = (rb, rm, wx, int(len(cv)))
        out['poses'][(name, frac)] = res
    return out
if __name__ == '__main__':
    flt = sys.argv[1] if len(sys.argv) > 1 else '.'; keys = [k for k in D['looks'] if re.search(flt, k[0])]
    with mp.Pool(12) as P: X = P.map(one, keys, chunksize=1)
    pickle.dump(X, open('/home/claude/blendwork/survey%s.pkl' % ('' if flt == '.' else '_t'), 'wb'))
    for x in X[:40]:
        print(x['key'], x.get('err', ''), {p: v for p, v in x['poses'].items()})
