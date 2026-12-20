"""Fit enamel leaves to the two Apsaras swags in Kalla's battle scene.

The angle and slant coordinates below follow the fitted flounce, in mm.
Run in Blender with -- input.blend output.blend to refit a copy.
"""
from pathlib import Path
import sys
import numpy as np

NAME = 'Kalla • Leaf garlands'
TIER = 'Kalla • Apsaras middle skirt'
# Existing 419a chain, jade and pale mint islands in the fitted battle atlas.
GOLD, JADE, MINT = (1967, 1609), (276, 760), (1645, 1997)


def design(p, f, weights):
    """Ray fit the paths to the outside of the cloth and inherit its skinning."""
    pts, wt, faces, uvs, parts = [], [], [], [], []
    # Positive lift travels outwards and up, across the slope of the flounce.
    xyz = np.array(p, float) * 1000
    theta = np.degrees(np.arctan2(xyz[:, 0], xyz[:, 2]))
    radius = np.hypot(xyz[:, 0], xyz[:, 2])
    flat = np.stack([theta, radius-xyz[:, 1]], axis=1)
    tri = flat[f]
    valid = np.ptp(tri[:, :, 0], axis=1) < 30
    a, b, c = tri.transpose(1, 0, 2)
    mat = np.stack([a-c, b-c], axis=2)
    valid &= abs(np.linalg.det(mat)) > .001
    inv = np.zeros_like(mat)
    inv[valid] = np.linalg.inv(mat[valid])

    def anchor(angle, d):
        co = np.einsum('nij,nj->ni', inv, [angle,d]-c)
        bary = np.c_[co, 1-co.sum(axis=1)]
        inside = np.where(valid & (bary.min(axis=1)>-1e-7))[0]
        assert len(inside), (angle, d)
        s = inside[np.argmax(np.einsum('ij,ij->i', xyz[f[inside],1], bary[inside]))]
        pos = bary[s] @ xyz[f[s]]
        weight = bary[s] @ weights[f[s]]
        u = np.radians(angle)
        edge = np.array([np.cos(u), 0., -np.sin(u)])
        along = np.array([np.sin(u), -1., np.cos(u)]) * .70710678
        out = np.cross(along, edge)
        return pos, weight, edge, along, out

    def point(pos, weight):
        pts.append(pos/1000)
        wt.append(weight)
        return len(pts)-1

    def surface(face, color, coords):
        faces.append(face)
        uvs.append((np.array(coords)*[6, 11] + color)/2048)

    def sweep(rings, colors, label):
        # Winding follows the section around the direction of travel.
        start = len(faces)
        n = len(colors)
        for j, (r, s) in enumerate(zip(rings, rings[1:])):
            x, y = (1,-1) if j%2 else (-1,1)
            for h, color in enumerate(colors):
                k = (h+1)%n
                surface((r[h],r[k],s[k]), color, [(-1,x),(1,x),(1,y)])
                surface((r[h],s[k],s[h]), color, [(-1,x),(1,y),(-1,y)])
        for ids in [rings[0][::-1],rings[-1]]:
            for h in range(1,n-1):
                surface((ids[0],ids[h],ids[h+1]), GOLD, [(-1,0),(1,1),(1,-1)])
        parts.append((label,start,len(faces)))

    ends = []
    for side, lo, hi in [(-1, -126., -32.), (1, 53., 119.)]:
        def arc(t):
            return lo+(hi-lo)*t

        def path(t, second):
            # The high rail turns into the low rail at both ends.
            sag = np.sin(np.pi*t)
            d = (-453 if side<0 else -432) + (126 if side<0 else 83)*sag
            d += (3 if side<0 else 9)*(2*t-1)
            if side<0:
                # Lower the scallop locally where the drawing hand sweeps.
                d += (94 if second else 73)*np.exp(-((t-.39)/.214)**2)
                d += 28*np.exp(-((t-.755)/.197)**2)
            return d - (58*sag**.88 if second else 0)

        def local(t, second):
            return anchor(arc(t),path(t,second))

        # A fitted chain bridges the hollow of each pleat. Smooth the support
        # heights along the arc, retaining clearance at the high points.
        ts = np.linspace(0,1,41)
        sections = {}
        for high in [False, True]:
            raw = [local(t,high) for t in ts]
            samples = np.array([np.dot(pos,out) for pos,_,_,_,out in raw])
            sep = abs(np.arange(len(ts))[:,None]-np.arange(len(ts)))
            envelope = (samples-2.25*sep).max(axis=1)
            kernel = np.exp(-.33*sep**2)
            kernel /= kernel.sum(axis=1,keepdims=True)
            lift = kernel @ envelope + 9.0 + 6*np.exp(-((ts-.37)/.105)**2) * (side<0)
            if side<0:
                # Tuck the forward clasp down into the return fold.
                lift -= 17*np.clip((ts-.81)/.19,0,1)**2
            sections[high] = []
            for j,(pos,w,edge,down,out) in enumerate(raw):
                if high and j in (0,len(ts)-1):
                    lift[j] = np.dot(sections[False][j][0],out)
                center = pos+(lift[j]-samples[j])*out
                sections[high].append((center,w,edge,down,out))
            if not high:
                ends.extend((side,*sections[high][j]) for j in (0,-1))
            r = 4.2 if not high else 3.25
            verts = []
            centers = sections[high]
            for j,(pos,w,edge,down,out) in enumerate(centers):
                tangent = centers[min(j+1,len(ts)-1)][0]-centers[max(j-1,0)][0]
                axis = np.cross(out,tangent)
                axis /= np.linalg.norm(axis)
                verts.append([point(pos+v*r*out+u*r*axis,w)
                              for u,v in [(1,0),(.55,.83),(-.55,.83),(-1,0),(0,-.8)]])
            sweep(verts,[GOLD]*5,('vine',side,high))

        def leaf(t, high, lean, length, width):
            pos,w,edge,down,out = sections[high][round(40*t)]
            # A ridged, pointed leaf in a rolled gold setting. The stem
            # follows the vine at its root. The blade clears the scallop.
            rings = []
            for l,span in [(.0,.13),(.145,.18),(.33,.73),(.51,1),(.72,.81),(.91,.35),(.999,.05)]:
                drift = lean*length*l*(1.35-.65*l)
                rise = (10 if high else 13)*l*(2-l)
                center = pos + length*l*down + drift*edge + rise*out
                lateral = edge-lean*(1.35-1.30*l)*down
                lateral /= np.linalg.norm(lateral)
                section = [(1,0),(.74,.23),(.07,.44),(-.07,.44),(-.74,.23),(-1,0),(-.62,-.14),(.62,-.14)]
                rings.append([point(center+width*span*(x*lateral+y*out),w) for x,y in section])
            sweep(rings,[GOLD,JADE,GOLD,MINT,GOLD,GOLD,GOLD,GOLD],('leaf',side,high,round(t,3)))

        # Allow the hand through the larger opening at the start of the
        # shorter chain during IdleDStart. Keep the long drops staggered.
        roots = np.linspace(.072,.928,9) if side<0 else [.10,.30,.425,.55,.68,.81,.94]
        for j,t in enumerate(roots):
            wave = np.sin(np.pi*t)
            lean = side*(.135 if j%2 else -.085)
            leaf(t,False,lean,86+12*wave+(j%2)*8,15+2*wave)
        for j,t in enumerate(np.linspace(.19,.81,5)):
            stem = 11 if side<0 and j==1 else 14
            leaf(t,True,side*.69,stem+12*np.sin(np.pi*t)**1.8,10.)

    # Two riveted leaf clasps per hip. Fit each post along the actual
    # surface normal ray through its seat, including across doubled folds.
    for side, pos, w, edge, down, out in ends:
        v = xyz[f]
        mat = np.stack([v[:,0]-v[:,2], v[:,1]-v[:,2], np.tile(out,(len(v),1))], axis=2)
        use = abs(np.linalg.det(mat))>1e-6
        test = np.einsum('nij,nj->ni', np.linalg.inv(mat[use]), pos-v[use,2])
        ok = (test[:,0]>=0)&(test[:,1]>=0)&(test[:,0]+test[:,1]<=1)
        depth = test[ok,2].min()
        assert 3 < depth < 35
        rings = []
        shape = [(0.,1.3),(-.68,.46),(-.82,0),(-.64,-.68),
                 (0,-1.45),(.64,-.68),(.82,0),(.68,.46)]
        for h,scale in [(-depth-1.5,3),(.5,4.),(1.,13.),(5.,15.),(7.,10.)]:
            rings.append([point(pos+h*out+scale*(x*edge-y*down),w) for x,y in shape])
        sweep(rings,[GOLD]*8,('clasp',side))
        rings = [[point(pos+h*out+scale*(x*edge-y*down),w) for x,y in shape]
                 for h,scale in [(6.5,8.4),(7.9,8.6),(11.5,1.25)]]
        sweep(rings,[JADE]*4+[MINT]*4,('bud',side))

    wt = np.array(wt)
    idx = np.argsort(-wt,axis=1)[:,:4]
    w = np.maximum(np.take_along_axis(wt,idx,axis=1),0)
    w /= w.sum(1)[:,None]
    return np.array(pts), np.array(faces), np.array(uvs), idx, w, parts


def close_return(tier):
    """Continue the outer fold and lining up to the top edge below the ruffle."""
    import bmesh
    mesh = tier.data
    if len(mesh.polygons) == 926:
        return
    assert len(mesh.polygons) == 920
    bm = bmesh.new()
    bm.from_mesh(mesh)
    source = bm.verts.layers.int['fw_vertex']
    ids = {v[source]: v for v in bm.verts}
    layer = bm.loops.layers.uv.active
    coords = {v: v.link_loops[0][layer].uv.copy() for v in bm.verts}
    for tri in [(21037,21040,21044), (21037,21044,21057), (21057,21044,21053),
                (20532,20534,20525), (20525,20534,20526), (20522,20525,20526)]:
        face = bm.faces.new([ids[i] for i in tri])
        face.smooth = True
        for loop in face.loops:
            loop[layer].uv = coords[loop.vert]
        assert all(e.is_boundary or e.is_contiguous for e in face.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert len(mesh.polygons) == 926


def build(source, target):
    import bpy
    import bmesh
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from prepare import load, verify
    assert source.resolve() != target.resolve()
    load(source)
    coll = bpy.data.collections['Battle']
    tier = coll.objects[TIER]
    close_return(tier)
    points = np.array([(v.co.x, v.co.z, -v.co.y) for v in tier.data.vertices])
    tris = np.array([tuple(poly.vertices) for poly in tier.data.polygons])
    skin = np.zeros((len(points),len(tier.vertex_groups)))
    for v in tier.data.vertices:
        for g in v.groups:
            skin[v.index,g.group] = g.weight
    p, f, uv, idx, w, labels = design(points, tris, skin)
    if NAME in coll.objects:
        old = coll.objects[NAME]
        mesh = old.data
        bpy.data.objects.remove(old,do_unlink=True)
        assert not mesh.users
        bpy.data.meshes.remove(mesh)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(np.c_[p[:,0], -p[:,2], p[:,1]].tolist(), [], f.tolist())
    mesh.update()
    assert not mesh.validate()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(face.calc_area()>1e-11 for face in bm.faces)
    bm.free()
    for _,start,end in labels:
        # Each clasp, leaf and rail is a separate closed shell.
        a,b,c = p[f[start:end]].transpose(1,0,2)
        assert (a*np.cross(b,c)).sum() > 0
    for poly in mesh.polygons:
        poly.use_smooth = True
    layer = mesh.uv_layers.new(name='UVMap')
    for loop,(u,v) in zip(layer.data,uv.reshape(-1,2),strict=True):
        loop.uv = (float(u),1-float(v))
    # Sample the original chain's vertex-color flags. Positions, normals,
    # tangents and weights for the new geometry are authored here.
    attr = mesh.attributes.new(name='fw_vertex',type='INT',domain='POINT')
    for a in attr.data:
        a.value = 11858
    obj = tier.copy()
    obj.data = mesh
    obj.name = NAME
    mesh.materials.append(tier.active_material)
    coll.objects.link(obj)
    if not len(obj.vertex_groups):
        for group in tier.vertex_groups:
            obj.vertex_groups.new(name=group.name)
    assert list(obj.vertex_groups.keys()) == list(tier.vertex_groups.keys())
    for j,(groups,values) in enumerate(zip(idx,w,strict=True)):
        for g,value in zip(groups,values):
            if value>0:
                obj.vertex_groups[int(g)].add([j],float(value),'REPLACE')
    obj['fw_shape'] = 16
    obj['fitted_to'] = TIER
    obj['leaf_count'] = sum(tag[0]=='leaf' for tag,_,_ in labels)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    verify('Kalla',target)


if __name__ == '__main__':
    build(*(Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]))
