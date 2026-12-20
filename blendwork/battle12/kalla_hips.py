"""Fit Apsaras's paired gold and jade hip ornaments to Kalla's battle belt.

Run the source step under WSL with native12 on PYTHONPATH, then the fitting
step inside Blender. The source is the class mesh, never the installed mod.
"""
import sys
from pathlib import Path
import numpy as np

NAME = 'Kalla • Apsaras hip jewels'


def source(output):
    from battle_fit12 import B, archive, bntx
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.ndimage import distance_transform_edt
    from PIL import Image, ImageDraw
    raw = archive('419a')
    _, points, uv, faces, _ = B.bfres_shapes(raw)[1]
    # Join duplicated points only for identifying complete shells. Preserve
    # all original UV splits and vertex shading in the actual geometry.
    vertex = np.unique(points.round(5), axis=0, return_inverse=True)[1].ravel()
    x, y, z = vertex[faces].T
    a = np.r_[x, y, z]
    graph = coo_matrix((np.ones(len(a)), (a, np.r_[y, z, x])), shape=(vertex.max()+1,)*2)
    ids = connected_components(graph, directed=False)[1][vertex]
    plate = faces[np.isin(ids[faces[:,0]], ids[[7570, 7923]])]
    keep = np.unique(plate)
    assert (len(plate), len(keep)) == (1044, 821)
    assert (points[keep,1] > .82).all()
    # Bake waist materials from the original class detail values.
    # Constrain their padding to the closest UV island to protect adjacent trim.
    def atlas(suffix):
        t, = [t for t in bntx(raw)['texs'] if t.name.endswith(suffix)]
        return B.astc_decode(B.level_blocks(t,0), t.fmt==0x3406)
    pixels = uv[faces]*2048
    y = pixels[:,:,1]
    # Several feather tips share this shell and overlap the V range of
    # the pleats. Select both original strips by vertex ID, not height.
    metal = (((faces>=11346) & (faces<=11451)) |
             ((faces>=20283) & (faces<=20399))).all(1)
    cloth = (ids[faces[:,0]] == ids[1927]) & (y.min(1)>1210)
    assert metal.sum() == 323 and cloth.sum() == 176, (metal.sum(), cloth.sum())
    # Outer face of the middle flounce. Its dark lining uses a different island.
    tier = (faces.min(1)>=20774) & (faces.max(1)<=21160)
    assert tier.sum()==658 and np.all(ids[faces[tier]]==ids[21044])
    regions = Image.new('L',(2048,2048))
    draw = ImageDraw.Draw(regions)
    for tri, tag in zip(pixels, np.select([metal, cloth, tier], [2, 3, 4], default=1), strict=True):
        draw.polygon(tri.ravel().tolist(), int(tag))
    regions = np.asarray(regions)
    dist, indices = distance_transform_edt(regions==0, return_indices=True)
    tags = regions[tuple(indices)]
    lit = atlas(b'_EM')[:,:,:3].max(2)
    bc = atlas(b'_BC')[:,:,:3]
    slots = (tags >= 2) & (dist <= 5) & (lit == 0)
    mid_row, mid_col = np.nonzero(slots & (tags==4))
    slots &= tags != 4
    row, col = np.nonzero(slots)
    # Echo Kalla's yellow-gold edging in the flutes. The leather above
    # takes a sea-green tint while preserving the donor's grain and values.
    gold = bc[slots]*[1.12, 1.045, .735]
    teal = bc[slots]*[.26, .81, .69]
    colors = np.where((tags[slots]==2)[:,None], gold, teal).round().clip(0,255).astype('u1')
    np.savez(output, p=points[keep], uv=uv[keep], src=keep, mid_row=mid_row, mid_col=mid_col,
             f=np.searchsorted(keep,plate), row=row, col=col, colors=colors)


def fit(p, groups):
    # Keep the five lit fields close to their class areas. Take up the
    # smaller battle belt at the borders and in the leather above the gems.
    theta = np.arctan2(p[:,0],p[:,2])
    t = abs(theta)-np.pi/2
    # Angular offsets at each inlay edge, in degrees from the front.
    spread = np.interp(np.degrees(abs(theta)),
        [40, 44, 58, 62, 77, 80, 104, 108, 123, 126, 139, 143],
        [0, -.85, .65, -.65, .65, 0, 0, -.5, .5, -.38, .38, 0])
    angle = np.sign(theta)*(np.pi/2 + .81*t + .264 + np.radians(spread))
    # The outer tips tuck below the ties. The center point stays clear
    # of the feather row while the hand folds in during AttackSC.
    height = 1.12 + .07*np.clip((abs(t)-.2)/.2,0,1)
    low = .821 + .088*(t/.9)**2
    y = low + (p[:,1]-low)*height + .007
    top = .925 + .042*t*t
    y = np.minimum(y,top) + np.maximum(0,y-top)*.42
    y -= np.where(t<0,.065,.069)*(t/.9)**2
    r = np.hypot(p[:,0],p[:,2]) + np.where(p[:,0]<0,.022,.027) + (p[:,1]-y)*.47
    pts = np.stack([np.sin(angle)*r,y,np.cos(angle)*r],axis=1)
    return pts, *skinning(pts,groups)


def skinning(pts,groups):
    # The upper edge follows the hip, and the points fan out with the
    # two adjacent pleats. No direct thigh influence across the panel.
    t = np.degrees(np.arctan2(pts[:,0],pts[:,2]))%360/45-.5
    h = np.clip((pts[:,1]-.89)/.12,0,1)**1.4*.55+.035
    ix = np.floor(t).astype(int)
    k = t-ix
    slots = np.array([groups.index('Jnt_C_Skirt'+s+'0') for s in 'ABCDEFGH'])
    i = np.c_[slots[ix%8],slots[(ix+1)%8],np.full(len(t),groups.index('Jnt_C_Hip'))]
    return i, np.c_[(1-k)*(1-h),k*(1-h),h]


def mounted(ref, z):
    """Seat two concealed fasteners on each side between the belt and the jewel backing."""
    from mathutils.bvhtree import BVHTree
    groups = list(ref.vertex_groups.keys())
    pts, bones, weight = fit(z['p'], groups)
    cloth = np.array([(v.co.x,v.co.z,-v.co.y) for v in ref.data.vertices])
    polygons = np.array([tuple(f.vertices) for f in ref.data.polygons])
    belt = BVHTree.FromPolygons(cloth.tolist(),polygons.tolist(),all_triangles=True)
    panel = BVHTree.FromPolygons(pts.tolist(),z['f'].tolist(),all_triangles=True)
    blocks = [pts]
    faces = [z['f']]
    source = [z['src']]
    uv = [z['uv']]
    for angle in [-89,-114,92,114]:
        a = np.radians(angle)
        direction = np.array([np.sin(a),0,np.cos(a)])
        # Raise the forward right fastening above the top fold in AttackS1.
        level = {-89:.949, 92:.942}.get(angle,.936)
        back, _, _, _ = panel.ray_cast((0,level,0),direction)
        seat, _, _, depth = belt.ray_cast(back,-direction)
        assert .020 < depth < .029
        start = sum(map(len,blocks))
        across = np.array([np.cos(a),0,-np.sin(a)])
        # Rectangular bronze tenons hidden behind the side plates.
        for center in (np.asarray(seat)-.003*direction, np.asarray(back)+.003*direction):
            blocks.append([center+.006*x*across+np.array([0,.004*y,0])
                           for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        faces.append(start+np.array([(0,2,1),(0,3,2),(4,5,6),(4,6,7)]+[
            face for j in range(4) for k in [(j+1)%4]
            for face in [(j,k,k+4),(j,k+4,j+4)]]))
        source.append(np.full(8,11346))
        uv.append(np.array([(450+x+2*h,380+y+2*h)
                            for h in (0,1) for x,y in [(-4,-4),(4,-4),(4,4),(-4,4)]])/2048)
    p = np.vstack(blocks)
    extra, w = skinning(p[len(pts):],groups)
    return p, np.vstack(faces), np.vstack(uv), np.concatenate(source), np.vstack([bones,extra]), np.vstack([weight,w])


def build(start, data, output):
    import bpy
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from prepare import load, verify
    assert start.resolve() != output.resolve()
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    ref = coll.objects['Kalla • CD_419a_Dress']
    if NAME in coll.objects:
        old = coll.objects[NAME]
        mesh = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        assert not mesh.users
        bpy.data.meshes.remove(mesh)
    z = np.load(data, allow_pickle=False)
    pts, triangles, uv, src, bones, weight = mounted(ref,z)
    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(np.c_[pts[:,0], -pts[:,2], pts[:,1]].tolist(), [], triangles.tolist())
    mesh.update()
    assert not mesh.validate()
    mesh.materials.append(ref.active_material)
    for face in mesh.polygons:
        face.use_smooth = True
    layer = mesh.uv_layers.new(name='UVMap')
    for dst, (u,v) in zip(layer.data, uv[triangles.ravel()], strict=True):
        dst.uv = (float(u), 1-float(v))
    attr = mesh.attributes.new(name='fw_vertex', type='INT', domain='POINT')
    attr.data.foreach_set('value', src.astype('i4'))
    obj = ref.copy()
    obj.data = mesh
    obj.name = NAME
    obj['fw_shape'] = 17
    coll.objects.link(obj)
    if not len(obj.vertex_groups):
        for group in ref.vertex_groups:
            obj.vertex_groups.new(name=group.name)
    assert obj.vertex_groups.keys() == ref.vertex_groups.keys()
    for j,(groups,w) in enumerate(zip(bones, weight, strict=True)):
        for g, v in zip(groups,w,strict=True):
            if v>0:
                obj.vertex_groups[int(g)].add([j],float(v),'REPLACE')
    image = bpy.data.images['Kalla_BC.png']
    assert image.packed_file and tuple(image.size)==(2048,2048)
    # Use uncorrected sRGB values for byte-exact transfer outside the fitted islands.
    space = image.colorspace_settings.name
    image.colorspace_settings.name = 'Non-Color'
    pixels = np.empty((2048,2048,4), 'f4')
    image.pixels.foreach_get(pixels.ravel())
    pixels[2047-z['row'], z['col'], :3] = z['colors']/255
    # Lift only the sea-green face behind the vines toward the lower
    # skirt's pale mint. Preserve the piping, gold hem, alpha and lining.
    # Rebuilding from the packed scene must never brighten it twice.
    if not image.get('fw_mint_flounce'):
        y, x = 2047-z['mid_row'], z['mid_col']
        cloth = pixels[y,x,:3]*255
        red, green, blue = cloth.T
        fabric = np.clip((green-red-4)/22,0,1)
        piping = np.clip((green-red-59)/11,0,1)*np.clip((85-red)/38,0,1)
        tint = (fabric*(1-piping))[:,None]
        pale = np.minimum(cloth*.50+[122,147,138],255)
        pixels[y,x,:3] = (cloth + tint*(pale-cloth)).round()/255
        image['fw_mint_flounce'] = 1
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    image.pack()
    image.colorspace_settings.name = space
    image.filepath_raw = '//textures/' + image.name
    for packed in image.packed_files:
        packed.filepath = image.filepath
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla',output.resolve())


if __name__=='__main__':
    if '--source' in sys.argv:
        source(Path(sys.argv[sys.argv.index('--source')+1]))
    else:
        build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
