"""Grow Kalla's two arm vines on from their upper tips until they meet the shoulder leaves.

data   EXPORT/CD_x07 kmotion2.npz petalseat/tie.npz tops.npz    (python, export of the kalla_fans.py scene)
apply  before.blend tops.npz after.blend                         (Blender)
check  before.blend after.blend tops.npz                         (Blender)
motion EXPORT/CD_x07 kmotion2.npz tops.npz                       (Blender, export with the new pieces)

The CD_007 vines and leaves keep every vertex. Each new piece starts inside the vine where it begins to
thin out, covers that tip at the vine's full thickness, keeps winding around the arm at the same slope and
ends in the underside of the lowest leaf.
"""
from pathlib import Path
import json
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kalla_fans import DRESS, TAGS

MARK = 'fw_vine_tops'
PLAN = Path(__file__).resolve().parent/'kalla_vinetops.json'    # source ids, read by the checks
SIDES = 8
# The upper arm of the shared rig, her left side: shoulder joint and elbow direction.
SHOULDER, ARM = np.array([.126, 1.346, -.017]), np.array([.7071, -.7071, -.0076])
TOP = np.array([0, 1., 0])-ARM*ARM[1]; TOP /= np.linalg.norm(TOP)
SIDE = np.cross(ARM, TOP)
# Path beyond the old tip: distance down the arm in mm, angle around it (0 = top, -90 = back), distance from its axis.
PATH = [(125, -68, 41), (120, -45, 37.5), (115.5, -23, 34), (111.5, -3, 31.5), (107.5, 14, 27.5), (103.5, 29, 22.5)]
# Middle of the old tip's cross sections, by texel column.
COLUMNS = [1299, 1284, 1269, 1254, 1242]
RADIUS = 4.5
# The old tip lies half in her skin. The thicker piece over it is lifted off the arm by this much, in mm.
LIFT = [0, 0, 2, 2.5, 1.5]


def world(s, a, r):
    a = np.radians(a); return SHOULDER+ARM*s/1000+(np.cos(a)*TOP+np.sin(a)*SIDE)*r/1000


def pack4(w):
    w = w.copy(); np.put_along_axis(w, np.argsort(-w, 1)[:, 4:], 0, 1); return w/w.sum(1)[:, None]


def weights(root, j, bones):
    a = np.load(root/f'{j}.0.npz'); names = json.loads((root/'parts.json').read_text())[j]['groups']
    ix = np.array([bones.index(n) if n in bones else -1 for n in names])[a['i']]
    assert not ((ix < 0) & (a['w'] > 0)).any()
    w = np.zeros((len(ix), len(bones))); np.add.at(w, (np.arange(len(ix))[:, None], ix), a['w']); return a, w


def data(root, motion, tie, output):
    from scipy.interpolate import CubicSpline
    bones = [str(b) for b in np.load(motion)['bones']]; tie = np.load(tie)
    a, W = weights(root, 4, bones); at = {s: i for i, s in enumerate(a['src'])}
    pool = np.concatenate([tie[f'ids{k}'] for k in TAGS]); assert not np.isin(pool, a['src']).any()
    coil = np.array([at[s] for s in tie['coil']]); fan = np.array([at[s] for s in tie['src']])
    P, Q, V, F, U, S = a['p'].astype(float), [], [], [], [], []
    for side in (-1, 1):
        mine = coil[P[coil, 0]*side > 0]; col = a['uv'][mine, 0]*2048
        knots, wk = [], []
        for c in COLUMNS:
            r = mine[abs(col-c) < 7.5]; knots.append(np.unique(P[r].round(6), axis=0).mean(0)*[side, 1, 1]); wk.append(W[r].mean(0))
        knots = np.array(knots); away = knots-SHOULDER; away -= (away@ARM)[:, None]*ARM
        knots += away/np.linalg.norm(away, axis=1)[:, None]*np.array(LIFT)[:, None]/1000
        knots = np.array(list(knots)+[world(*q) for q in PATH]); n0 = len(COLUMNS)
        leaf = fan[P[fan, 0]*side > .1]
        # The end takes the skinning of the leaf it grows into, so the two cannot part.
        d = np.linalg.norm(P[leaf]*[side, 1, 1]-knots[-2], axis=1); near = np.argsort(d)[:6]
        end = (W[leaf[near]]/np.maximum(d[near], 1e-3)[:, None]).sum(0); end /= end.sum()
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(knots, axis=0), axis=1))]
        curve = CubicSpline(u, knots); t = np.linspace(0, u[-1], 26); C = curve(t); T = curve(t, 1); T /= np.linalg.norm(T, axis=1)[:, None]
        reach = np.clip((t-u[n0-1])/(u[-3]-u[n0-1]), 0, 1); b = reach*reach*(3-2*reach)
        own = np.array([np.interp(t, u[:n0], np.array(wk)[:, k]) for k in range(len(bones))]).T
        w = pack4(own*(1-b[:, None])+end*b[:, None])
        # Starts hidden inside the old vine, keeps its thickness and thins out inside the leaf.
        rad = RADIUS*np.interp(t, [0, u[1], u[2], u[-3], u[-1]], [.5, .8, 1, .95, .35])
        out = C-SHOULDER; out -= (out@ARM)[:, None]*ARM
        base = sum(len(q) for q in Q); p = []
        for k in range(len(t)):
            n = out[k]-T[k]*(out[k]@T[k]); n /= np.linalg.norm(n); m = np.cross(T[k], n)
            for j in range(SIDES):
                h = 2*np.pi*j/SIDES; p.append(C[k]+rad[k]/1000*(np.cos(h)*n+np.sin(h)*m))
                U.append([(1270+(k % 2)*14)/2048, (25+7*np.cos(h))/2048])
        f = []
        for k in range(len(t)-1):
            for j in range(SIDES):
                i, h = k*SIDES+j, k*SIDES+(j+1) % SIDES; f += [(i, h, h+SIDES), (i, h+SIDES, i+SIDES)]
        z = (len(t)-1)*SIDES
        for j in range(1, SIDES-1): f += [(0, j+1, j), (z, z+j, z+j+1)]
        f = np.array(f); p = np.array(p)
        if side < 0: p[:, 0] *= -1; f = f[:, ::-1]
        # Faces point outwards.
        c = np.repeat(C*[side, 1, 1], SIDES, 0); q = p[f]; nrm = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
        good = (nrm*(q.mean(1)-c[f].mean(1))).sum(1)[:(len(t)-1)*2*SIDES] > 0
        assert good.all() or not good.any(); f = f if good.all() else f[:, ::-1]
        Q.append(p); V.append(np.repeat(w, SIDES, 0)); F.append(f+base); S.append(np.full(len(p), side))
        print('Side', side, 'new length past the old tip %.0f mm' % ((u[-1]-u[n0-1])*1000), {bones[k]: round(float(end[k]), 2) for k in np.flatnonzero(end > .01)})
    Q, V, F = np.concatenate(Q), np.concatenate(V), np.vstack(F)
    PLAN.write_text(json.dumps({'faces': len(F), 'src': pool[:len(Q)].tolist()}))
    np.savez(output, p=Q, w=V, f=F, uv=np.array(U), side=np.concatenate(S), src=pool[:len(Q)], bones=bones)
    print('Vertices', len(Q), 'triangles', len(F))


def preview(root, plan, out):
    import shutil
    out.mkdir(parents=True, exist_ok=True)
    for q in list(root.glob('*.0.npz'))+list(root.glob('*.png'))+[root/'parts.json']: shutil.copyfile(q, out/q.name)
    z = np.load(plan); a = dict(np.load(root/'4.0.npz')); parts = json.loads((root/'parts.json').read_text()); g = parts[4]['groups']; n = len(a['p'])
    names = [str(b) for b in z['bones']]
    for k in np.flatnonzero(z['w'].max(0)):
        if names[k] not in g: g.append(names[k])
    top = np.argsort(-z['w'], 1)[:, :4]; w = np.take_along_axis(z['w'], top, 1)
    i = np.array([[g.index(names[k]) if v else 0 for k, v in zip(r, q)] for r, q in zip(top, w)])
    new = dict(p=z['p'], uv=z['uv'], src=z['src'], i=i, w=w, n=z['p']*0, t=z['p']*0, sign=np.ones(len(i)))
    for k, v in new.items(): a[k] = np.concatenate([a[k], v.astype(a[k].dtype)])
    a['f'] = np.vstack([a['f'], z['f']+n]); np.savez(out/'4.0.npz', **a); (out/'parts.json').write_text(json.dumps(parts))


def motion(root, poses, plan):
    from bpy import context        # noqa: F401  (loads mathutils)
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    z = np.load(plan); m = np.load(poses); M, keys, bones = m['M'], [str(k) for k in m['keys']], [str(b) for b in m['bones']]
    parts = json.loads((root/'parts.json').read_text()); own = set(z['src'].tolist())
    fan = set(np.load(Path(plan).parent/'fans.npz')['fan'].tolist()); pos, sets = [], {}
    for j in range(len(parts)):
        a, w = weights(root, j, bones); s = w.max(0) > 0
        pos.append(np.einsum('ekij,nk,nj->eni', M[:, s], w[:, s], np.c_[a['p'], np.ones(len(w))], optimize=True)[..., :3])
        if j == 4:
            tag = np.array([0 if q in own else 1 if q in fan else 2 for q in a['src']])[a['f'][:, 0]]
            new, leaf, rest = (a['f'][tag == k] for k in range(3)); at = {q: i for i, q in enumerate(a['src'])}
            mine = np.array([at[q] for q in z['src']])
        sets[j] = a['f']
    body = np.vstack([sets[0], sets[3]+len(pos[0][0])])
    loose, deep, hit = [], [], {}
    for n, key in enumerate(keys):
        tree = lambda p, f: BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)
        L = tree(pos[4][n], leaf); skin = tree(np.vstack([pos[0][n], pos[3][n]]), body); q = pos[4][n][mine]
        for s in (-1, 1):
            e = q[z['side'] == s]
            if not L.overlap(tree(pos[4][n], new[np.isin(new[:, 0], mine[z['side'] == s])])): loose.append((key, s))
            d = 0
            for c in e:
                h = skin.find_nearest(Vector(c)); v = (Vector(c)-h[0]).dot(h[1])
                if v < 0 and h[3] < .04: d = max(d, -v*1000)
            deep.append((round(d, 1), key, s))
        N = tree(pos[4][n], new)
        for j in (1, 2, 5, 6):
            if N.overlap(tree(pos[j][n], sets[j])): hit.setdefault(parts[j]['object'], []).append(key)
    deep.sort(reverse=True)
    print('Vine ends in the leaves in %d of %d side poses' % (2*len(keys)-len(loose), 2*len(keys)), loose[:8])
    print('Depth in skin, mm: rest', [d[0] for d in deep if d[1] == 'bind'], 'idle loop', max(d[0] for d in deep if 'IdleLoop' in d[1]), 'worst', deep[:6], 'over 2 mm', sum(d[0] > 2 for d in deep))
    print('Other parts touched', {k: (len(v), v[:6]) for k, v in hit.items()})
    assert not loose


def apply(start, plan, output):
    import bmesh
    import bpy
    from prepare import load
    assert start.resolve() != output.resolve()
    load(start.resolve())
    obj = bpy.data.collections['Battle'].objects[DRESS]
    assert obj.get('fw_original_fans') and not obj.get(MARK)
    z = np.load(plan); bones = [str(b) for b in z['bones']]
    bm = bmesh.new(); bm.from_mesh(obj.data)
    tag = bm.verts.layers.int['fw_vertex']; deform = bm.verts.layers.deform.verify(); uv = bm.loops.layers.uv.active
    assert not {v[tag] for v in bm.verts} & set(z['src'].tolist())
    vs = []
    for s, p, w in zip(z['src'], z['p'], z['w']):
        v = bm.verts.new((float(p[0]), -float(p[2]), float(p[1]))); v[tag] = int(s); vs.append(v)
        for k in np.flatnonzero(w):
            group = obj.vertex_groups.get(bones[k]) or obj.vertex_groups.new(name=bones[k])
            v[deform][group.index] = float(w[k])
    for abc in z['f']:
        f = bm.faces.new([vs[i] for i in abc]); f.smooth = True
        for loop, i in zip(f.loops, abc): loop[uv].uv = (z['uv'][i, 0], 1-z['uv'][i, 1])
    bm.normal_update(); bm.to_mesh(obj.data); bm.free(); obj.data.update()
    assert not obj.data.validate()
    obj[MARK] = 1
    meshes = [o for o in bpy.data.collections['Battle'].objects if o.type == 'MESH']
    print('Scene vertices', sum(len(o.data.vertices) for o in meshes), 'triangles', sum(len(o.data.polygons) for o in meshes), flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)


def check(before, after, plan):
    """Only the two new pieces were added. Every old vertex, face, weight and texel is the same."""
    import bpy
    from prepare import load, verify
    z = np.load(plan); own = set(z['src'].tolist())
    def grab(path):
        load(path.resolve()); out = {}
        for o in bpy.data.collections['Battle'].objects:
            if o.type != 'MESH': continue
            me = o.data; tag = [a.value for a in me.attributes['fw_vertex'].data]; uv = me.uv_layers.active.data; names = [g.name for g in o.vertex_groups]
            out[o.name] = ([(t, tuple(v.co), tuple(sorted((names[g.group], g.weight) for g in v.groups))) for t, v in zip(tag, me.vertices)],
                           [(tuple(tag[i] for i in f.vertices), tuple(tuple(uv[l].uv) for l in f.loop_indices)) for f in me.polygons])
        return out, {i.name: np.array(i.pixels[:]) for i in bpy.data.images if i.packed_file}
    (m0, i0), (m1, i1) = grab(before), grab(after)
    assert m0.keys() == m1.keys() and i0.keys() == i1.keys() and all(np.array_equal(i0[k], i1[k]) for k in i0)
    for name in m0:
        v, f = m1[name]
        if name == DRESS:
            assert sum(q[0] in own for q in v) == len(own) and sum(q[0][0] in own for q in f) == len(z['f'])
            v = [q for q in v if q[0] not in own]; f = [q for q in f if q[0][0] not in own]
        assert (v, f) == m0[name], name
    print('Added', len(own), 'vertices and', len(z['f']), 'triangles, all else unchanged', flush=True)
    verify('Kalla', after.resolve())


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    {'data': data, 'preview': preview, 'motion': motion, 'apply': apply, 'check': check}[argv[0]](*(Path(s) for s in argv[1:]))
