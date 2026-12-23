cd /home/claude/deliver195/native12/credna-snug
OUT=/home/claude/deliver195/native12/credna-snug/p25.blend blender -b --factory-startup --disable-autoexec p24.blend --python ../credna-plate/layer.py 2>&1 | grep -E "LAYER|Error|line"
CLIP=999MA_W3_Charge blender -b --factory-startup --disable-autoexec p25.blend --python q.py 2>&1 | grep -E '^Q|Error'
