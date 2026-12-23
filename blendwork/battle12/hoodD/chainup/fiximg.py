"""Packed images get their filepath back to //textures/<name> (save_as from another folder rewrote it); pixels untouched."""
import bpy
n=0
for i in bpy.data.images:
    if i.packed_file and i.filepath!='//textures/'+i.name: i.filepath_raw='//textures/'+i.name; n+=1
print('FIXIMG',n); bpy.ops.wm.save_mainfile()
