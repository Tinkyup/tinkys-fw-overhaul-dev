"""Blender (headless): build the posed meshes saved by pose_export.py and render them with Workbench.
blender -b --python bl_render.py -- <tag> <out.png> <pose,...> [yaw deg,...]"""
import bpy, sys, math, numpy as np, os
a = sys.argv[sys.argv.index('--') + 1:]; tag, out, poses = a[0], a[1], a[2].split(','); yaws = [float(x) for x in (a[3] if len(a) > 3 else '180,135,225,90').split(',')]
D = '/home/claude/blendwork/' + tag + '/'
COL = {'body': (0.88, 0.72, 0.62, 1), 'cape': (0.8, 0.15, 0.15, 1), 'mount': (0.6, 0.45, 0.35, 1), 'lance': (0.15, 0.15, 0.8, 1), 'hit': (1.0, 0.85, 0.0, 1)}
ZOOM = os.environ.get('ZOOM') == '1'
CEN = [0, 0.5, 1.9]; SCALE = [2.2]
def build(pose):
    z0 = np.load(D + pose + '.npz'); P = np.concatenate([z0[k].reshape(-1, 3) for k in ('body', 'cape') if len(z0[k])]); P = P[:, [0, 2, 1]] * [1, -1, 1]
    lo, hi = P.min(0), P.max(0); CEN[:] = list((lo + hi) / 2); SCALE[0] = float(max(hi - lo)) * 1.25
    if ZOOM and 'hit' in z0 and len(z0['hit']):
        Hh = z0['hit'].reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]; c = np.median(Hh, 0); CEN[:] = list(c); SCALE[0] = max(0.7, float(np.percentile(np.linalg.norm(Hh - c, axis=1), 90)) * 3)
    for o in [o for o in bpy.data.objects if o.name != 'cam']: bpy.data.objects.remove(o)
    z = np.load(D + pose + '.npz')
    for k in ('body', 'cape', 'mount', 'lance', 'hit'):
        if k not in z: continue
        T = z[k].reshape(-1, 3)
        if not len(T): continue
        T = T[:, [0, 2, 1]] * [1, -1, 1]   # game y-up, z forward -> Blender z-up
        me = bpy.data.meshes.new(k); me.from_pydata(T.tolist(), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T) // 3)]); me.update()
        ob = bpy.data.objects.new(k, me); bpy.context.collection.objects.link(ob); ob.color = COL[k]; ob.show_in_front = (k == 'hit')
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'OBJECT'; sc.display.shading.light = 'STUDIO'
sc.display.shading.show_cavity = True; sc.render.resolution_x = sc.render.resolution_y = 420; sc.render.film_transparent = False
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.2
bpy.context.collection.objects.link(cam); imgs = []
for p in poses:
    build(p); sc.camera = cam; row = []
    for y in yaws:
        r = math.radians(y); c = CEN; dist = 6; cam.data.ortho_scale = SCALE[0]
        cam.location = (c[0] + dist * math.sin(r), c[1] - dist * math.cos(r), c[2] + 1.0 * (0 if ZOOM else 1))
        cam.rotation_euler = (math.radians(90 if ZOOM else 80.5), 0, r)
        f = '/tmp/_bl_%s_%d.png' % (p, y); sc.render.filepath = f; bpy.ops.render.render(write_still=True); row.append(f)
    imgs.append(row)
# stitch with bpy images
W = H = 420; big = np.ones((H * len(imgs), W * len(yaws), 4), 'f4')
for i, row in enumerate(imgs):
    for j, f in enumerate(row):
        im = bpy.data.images.load(f); px = np.array(im.pixels[:], 'f4').reshape(H, W, 4); big[(len(imgs) - 1 - i) * H:(len(imgs) - i) * H, j * W:(j + 1) * W] = px
o = bpy.data.images.new('sheet', W * len(yaws), H * len(imgs)); o.pixels = big.ravel(); o.filepath_raw = out; o.file_format = 'PNG'; o.save()
print('saved', out)
