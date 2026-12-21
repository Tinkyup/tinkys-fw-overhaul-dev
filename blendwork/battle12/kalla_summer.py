"""Open Kalla's left shoulder, restore a bare right leg, and match the train pink."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kalla_silhouette import shells

SHOULDER = (877, 10068, 10385, 14917, 4709, 10257)
STOCKING = (3391, 17661, 13490, 13467)
BODY = 'Kalla • CD_419a_Body1'
DRESS = 'Kalla • CD_419a_Dress'


def cut_list(dress):
    p, u, f, v = (dress[k] for k in ('p', 'uv', 'f', 'src'))
    links = shells(p, f)

    def islands(first, subset):
        label = links[np.flatnonzero(v == first)[0]]
        faces = f[links[f[:, 0]] == label]
        uv = shells(np.c_[u, np.zeros(len(u))], faces)
        groups = {}
        for island in np.unique(uv[faces[:, 0]]):
            ids = faces[uv[faces[:, 0]] == island]
            groups[int(v[ids].min())] = ids
        return np.vstack([groups[k] for k in subset])

    # Leave the full shorts in place above the stocking seam. The shoulder
    # insert and its lining end right at the teal bodice's top edge.
    shoulder, stocking = islands(15, SHOULDER), islands(3391, STOCKING)
    assert (len(shoulder), len(stocking)) == (486, 410)
    waist = islands(15, (4717, 20214))
    assert len(waist) == 264
    gone = np.unique(np.vstack((shoulder, stocking, waist)))
    which = np.isin(f, gone)
    assert np.all(which.any(1) == which.all(1)) and which.all(1).sum() == 1160
    return v[gone]


def leg_data(body, names):
    from scipy.spatial import cKDTree
    p, f, v = (body[k] for k in ('p', 'f', 'src'))
    links = shells(p, f)
    left, right = (links == links[np.flatnonzero(v == n)[0]] for n in (0, 6))
    assert left.sum() == 902 and right.sum() == 586
    # Use the existing UV split above the sandal. The original foot keeps
    # its individual toes, toenail coordinates and weights.
    upper = f[left[f[:, 0]] & (p[f, 1].max(1) > .241)]
    src, remap = np.unique(upper, return_inverse=True)
    assert (len(src), len(upper)) == (316, 566)
    q = p[src].copy()
    q[:, 0] *= -1
    groups = np.array([b.replace('_L_', '_R_') for b in names])
    joints = groups[body['i'][src]]
    weights = body['w'][src].copy()
    ref = v[src].copy()
    lower = q[:, 1] < .241
    dist, j = cKDTree(p[right]).query(q[lower])
    assert len(j) == 11 and dist.max() < 1e-6
    foot = np.flatnonzero(right)[j]
    q[lower] = p[foot]
    joints[lower] = np.array(names)[body['i'][foot]]
    weights[lower] = body['w'][foot]
    ref[lower] = v[foot]
    return dict(p=q, uv=body['uv'][src], f=remap.reshape(-1, 3)[:, ::-1],
                src=ref, joints=joints, w=weights)


def shoulder_data(body, names, waist=False):
    """Mirror only the missing patch of the exposed side into the old sleeve."""
    from scipy.spatial import cKDTree
    p, f, v = (body[k] for k in ('p', 'f', 'src'))
    reflected = p.copy()
    reflected[:, 0] *= -1
    gap, match = cKDTree(p).query(reflected)
    # Both sides share this boundary. Keep all of the existing boundary
    # vertices and their weights so the shoulder can flex without a split.
    x, y, z = p.T
    missing = ((x < -.02) & (y > 1.21) & (y < 1.30) & (z > .045) & (gap > 1e-6))
    if waist:
        missing = (x > .025) & (x < .148) & (y > .95) & (y < 1.18) & (gap > 1e-6)
    patch = f[missing[f].any(1)]
    idx, remap = np.unique(patch, return_inverse=True)
    rim = ~missing[idx]
    if waist:
        rim = gap[idx] < 1e-6
        assert (len(patch), len(idx), rim.sum()) == (108, 72, 17)
    else:
        assert (len(patch), len(idx), rim.sum()) == (48, 36, 13)
    q = reflected[idx].copy()
    if waist:
        # Tuck the upper edge under the asymmetric bodice.
        inset = np.clip((q[:, 1] - 1.122) / .03, 0, 1) * ~rim
        q[:, [0, 2]] *= 1 - .075 * inset[:, None]
    ref = np.where(rim, v[match[idx]], v[idx])
    q[rim] = p[match[idx[rim]]]
    uv = body['uv'][idx].copy()
    uv[:, 0] = 1564.5 / 1024 - uv[:, 0]
    uv[rim] = body['uv'][match[idx[rim]]]
    joints = np.array([b.replace('_R_', '_L_') for b in names])[body['i'][idx]]
    if waist:
        joints = np.array([b.replace('_L_', '_R_') for b in names])[body['i'][idx]]
        return dict(side_p=q, side_src=ref, side_rim=rim, side_uv=uv,
                    side_f=remap.reshape(-1, 3)[:, ::-1], side_joints=joints, side_w=body['w'][idx])
    return dict(shoulder_p=q, shoulder_src=ref, shoulder_rim=rim,
                shoulder_uv=uv, shoulder_f=remap.reshape(-1, 3)[:, ::-1],
                shoulder_joints=joints, shoulder_w=body['w'][idx])


def neckline(body):
    # The old collar hid a U-shaped gap in the skin between the clavicles
    # and neck. Join the two existing borders without moving the necklace.
    # Work from the centre out, matching each side's topology.
    inner = (2463, 2460, 2459, 2456, 1945, 1944, 1940, 1941,
             1942, 1947, 1948, 1951, 1954, 2012)
    outer = (4123, 4153, 4156, 4159, 4162, 4163, 4200, 4202,
             4203, 4205, 4207, 4208, 2076, 2013)
    mirror = dict(zip(inner + outer, (
        2463, 2464, 2468, 2469, 2471, 2487, 2488, 2492,
        2491, 2490, 2385, 2381, 2362, 2361,
        4123, 4119, 4114, 4110, 4109, 4108, 4112, 4116,
        4117, 4121, 4125, 2359, 2357, 2352,
    )))
    joins = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2), (3, 3),
             (4, 3), (5, 3), (6, 3), (6, 4), (7, 4), (7, 5), (7, 6),
             (7, 7), (8, 7), (8, 8), (8, 9), (9, 9), (9, 10), (10, 10),
             (10, 11), (11, 11), (11, 12), (12, 12), (13, 12), (13, 13)]
    triangles = []
    for (a, b), (c, d) in zip(joins, joins[1:]):
        face = [inner[a], outer[b], inner[c] if c > a else outer[d]]
        triangles.extend((face, [mirror[n] for n in reversed(face)]))
    idx = {n: i for i, n in enumerate(body['src'])}
    uv = body['uv'][[[idx[n] for n in tri] for tri in triangles]]
    return dict(neck=np.array(triangles), neck_uv=uv)


def palette(root):
    from PIL import Image
    from scipy.ndimage import label, find_objects

    def tex(tag):
        with Image.open(root / f'Kalla_{tag}.png') as im:
            return np.asarray(im)[:, :, :3].copy()

    cloth, personal = tex('BC'), tex('Base')
    glow = tex('EM').max(2) > 0
    y, x = np.ogrid[:2048, :2048]
    train = (y >= 1590) & (x < 1290)
    r, g, b = cloth.transpose(2, 0, 1).astype('i2')
    sample = (y > 1970) & train & (r == 255) & (b > g + 30)
    pink = np.median(cloth[sample], axis=0)
    print('Train tip RGB', pink)
    assert np.allclose(pink, [255, 211, 254], atol=2)
    # The waist inlay is in the second texture sheet. Use the same dye
    # there, retaining the outline and the brighter inner heart.
    for tag, image in [('BC', cloth), ('Base', personal)]:
        r, g, b = image.transpose(2, 0, 1).astype('i2')
        dye = (r > g + 8) & (b > g + 2)
        if tag == 'BC':
            dye &= ~train & ~glow
        else:
            dye &= (x >= 96) & (x < 416) & (y >= 1184) & (y < 1472)
        ids, _ = label(dye)
        for i, box in enumerate(find_objects(ids), 1):
            mask = ids[box] == i
            rgb = image[box][mask].astype('f4')
            value = rgb @ [.3, .59, .11]
            if tag == 'Base':
                shade = np.clip((value / np.median(value)) ** .55, .55, 1.16)
            else:
                # The tiny pleats, bodice and straps have different baked
                # brightness. Normalize each island while keeping its weave.
                shade = np.clip((value / np.median(value)) ** .53, .52, 1.08)
            image[box][mask] = (pink * shade[:, None]).round().clip(0, 255).astype('u1')
        print(tag, int(dye.sum()), 'pink pixels')
    return dict(BC=cloth, Base=personal)


def source(root, dest):
    files = {
        'BC': '5043e19009ed49087db0637ccda45155eb6edec5608354e5dbcb15b14e09a658',
        'Base': 'a47bd08bae266b9a1f47d1e4680a454b5b1b92717e679f60bb41ebf074aff80f',
        'EM': 'af6b7ce97edfc0d3aad945f1aefe0eeaaedb7b9d1634b40927e2679739d07bf8',
    }
    for tag, digest in files.items():
        assert sha256((root / f'Kalla_{tag}.png').read_bytes()).hexdigest() == digest
    meshes = json.loads((root / 'parts.json').read_text())
    body = dict(np.load(root / '0.0.npz'))
    dress = dict(np.load(root / '1.0.npz'))
    data = leg_data(body, meshes[0]['groups'])
    data.update(shoulder_data(body, meshes[0]['groups']))
    data.update(shoulder_data(body, meshes[0]["groups"], waist=True))
    data.update(neckline(body))
    data['cut'] = cut_list(dress)
    # The top course of the stocking extends to the matching shorts hem.
    # Keep the shorts and duplicate their existing left-side lining, using
    # the right opening's 12 edges instead of the left opening's 13.
    top = (13388, 13390, 13392, 13395, 13398, 13420, 13423, 13436,
           13440, 13445, 13450, 13451, 13455)
    data['cut'] = np.r_[data['cut'], top]
    row = [13389, 13391, 13394, 13397, 13419, 13422, 13426, 13435,
           13439, 13444, 13449, 13454, 13456]
    idx = {k: i for i, k in enumerate(dress['src'])}
    other = [23133, 23135, 23137, 23139, 23140, 23138, 23136, 23134,
             23132, 23130, 23128, 23131, 23133]
    center = idx[23129]
    data['hem'] = row
    data['hem_uv'] = dress['uv'][[idx[k] for k in other + [23129]]]
    data['hem_p'] = dress['p'][center] * [-1, 1, 1]
    data['hem_w'] = dress['w'][center]
    data['hem_joints'] = np.array([n.replace('_L_', '_R_') for n in
                                   meshes[1]['groups']])[dress['i'][center]]
    assert np.isin(dress['src'][dress['f']], data['cut']).any(1).sum() == 1184
    data.update(palette(root))
    np.savez_compressed(dest, **data)

def apply(start, source_data, dest):
    import bmesh
    import bpy
    import shutil
    from kalla_silhouette import bake

    assert start.resolve() != dest.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()), load_ui=False, use_scripts=False)
    coll = bpy.data.collections['Battle']
    body, dress = coll.objects[BODY], coll.objects[DRESS]
    if dress.get('fw_open_shoulder'):
        shutil.copyfile(start, dest)
        return
    assert sha256(start.read_bytes()).hexdigest() == (
        'ae9b244efe3f9bfd4de84764c5e2c9ec2f1297a5766d7ebcae4cef90107d671c'
    ), 'Use Kalla.blend from e69343e1'
    data = dict(np.load(source_data))
    bm = bmesh.new()
    bm.from_mesh(dress.data)
    src = bm.verts.layers.int['fw_vertex']
    verts = {v[src]: v for v in bm.verts}
    bmesh.ops.delete(bm, geom=[verts[n] for n in data['cut']], context='VERTS')
    x, y, z = data['hem_p']
    center = bm.verts.new((float(x), -float(z), float(y)))
    center[src] = 23129
    deform = bm.verts.layers.deform.verify()
    uv = bm.loops.layers.uv.active
    for name, weight in zip(data['hem_joints'], data['hem_w']):
        if weight > 0:
            center[deform][dress.vertex_groups[str(name)].index] = float(weight)
    for j, (a, b) in enumerate(zip(data['hem'], data['hem'][1:])):
        tri = bm.faces.new((verts[b], verts[a], center))
        tri.smooth = True
        for loop, (u, v) in zip(tri.loops, data['hem_uv'][[j+1, j, -1]]):
            loop[uv].uv = (float(u), 1 - float(v))
    assert all(v.link_faces for v in bm.verts)
    bm.normal_update()
    bm.to_mesh(dress.data)
    bm.free()
    dress.data.update()
    dress['fw_open_shoulder'] = True

    bm = bmesh.new()
    bm.from_mesh(body.data)
    src = bm.verts.layers.int['fw_vertex']
    deform = bm.verts.layers.deform.verify()
    uv = bm.loops.layers.uv.active
    current = {v[src]: v for v in bm.verts}
    for face, coords in zip(data['neck'], data['neck_uv']):
        tri = bm.faces.new([current[n] for n in face])
        tri.smooth = True
        for loop, (u, v) in zip(tri.loops, coords):
            loop[uv].uv = (float(u), 1 - float(v))
    for prefix in ('', 'shoulder_', 'side_'):
        added = []
        for j, (x, y, z) in enumerate(data[prefix + 'p']):
            ref = int(data[prefix + 'src'][j])
            if prefix and data[prefix + 'rim'][j]:
                added.append(current[ref])
                continue
            vert = bm.verts.new((float(x), -float(z), float(y)))
            vert[src] = ref
            for name, weight in zip(data[prefix + 'joints'][j], data[prefix + 'w'][j]):
                if weight > 0:
                    group = body.vertex_groups.get(str(name)) or body.vertex_groups.new(name=str(name))
                    vert[deform][group.index] = float(weight)
            added.append(vert)
        for ids in data[prefix + 'f']:
            tri = bm.faces.new([added[i] for i in ids])
            tri.smooth = True
            for loop, (u, v) in zip(tri.loops, data[prefix + 'uv'][ids]):
                loop[uv].uv = (float(u), 1 - float(v))
    # Keep the UV cuts as face corners. A shared vertex ring prevents the
    # distance modifier from simplifying the shin and foot independently.
    joints, merge = {}, {}
    for vert in bm.verts:
        if vert.co.x < 0 and .070 < vert.co.z < .88:
            keep = joints.setdefault(tuple(vert.co), vert)
            if keep != vert:
                assert all(abs(keep[deform].get(k, 0.0) - w) < 1e-6
                           for k, w in vert[deform].items())
                merge[vert] = keep
    assert len(merge) == 38
    bmesh.ops.weld_verts(bm, targetmap=merge)
    bm.normal_update()
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()

    y, x = np.ogrid[0:2048, 0:2048]
    for tag in ('BC', 'Base'):
        bake(bpy.data.images[f'Kalla_{tag}.png'], y, x, data[tag])
    meshes = [o.data for o in coll.objects if o.type == 'MESH']
    print('Total', sum(len(m.vertices) for m in meshes), sum(len(m.polygons) for m in meshes))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()), compress=True, relative_remap=False)


if __name__ == '__main__':
    if '--source' in sys.argv:
        source(*(Path(s) for s in sys.argv[sys.argv.index('--source') + 1:]))
    else:
        apply(*(Path(s) for s in sys.argv[sys.argv.index('--') + 1:]))
