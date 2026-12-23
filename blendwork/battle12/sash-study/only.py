import sys
exec(open('/home/claude/deliver195/native12/sash-study/sash_render.py').read().split("load('b'")[0])
load('a',S/'after/CD_x04.bfres.zst',0.6)
for o in list(bpy.data.objects):
    if o.type=='MESH' and 'Body' not in o.name: bpy.data.objects.remove(o)
s.world.color=(0,1,0)
bpy.ops.object.camera_add(); cam=s.camera=bpy.context.object; cam.data.type='ORTHO'
for a,nm in ((0,'front'),(-45,'tql')):
    r=np.radians(a); c=Vector((0.6+0.04,0,1.20)); cam.data.ortho_scale=.30; s.render.resolution_x=s.render.resolution_y=900
    cam.location=c+Vector((np.sin(r)*6,-np.cos(r)*6,0)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath='/home/claude/deliver195/native12/sash-study/ro/bodyonly_%s.png'%nm; bpy.ops.render.render(write_still=True)
