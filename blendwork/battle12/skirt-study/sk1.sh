cd /home/claude
O=blendwork/battle12/skirt-study/r1
taskset -c 0,1 blender -b --factory-startup --disable-autoexec --python blendwork/battle12/skirt-study/skirt_render.py -- $O \
 "live=deliver195/native12/demoground-d7khqn6o/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst=CD_x06_BC" \
 "fit=deliver195/native12/battle12/CD_x06.bfres.zst=CD_x06_BC" \
 "v414a=/mnt/user-data/uploads/131072/romfs/Character/CD/414a/CD_414a.bfres.zst=CD_414a_BC" 2>&1 | grep -E "textures|SKIRT|Error|Trace|KeyError"
