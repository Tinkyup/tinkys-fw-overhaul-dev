cd /home/claude/deliver195/native12/credna-plate
blender -b --factory-startup --disable-autoexec /home/claude/blendwork/battle12/Credna.blend --python dump.py -- final.npz 2>&1 | grep DUMP
blender -b --factory-startup --disable-autoexec ../credna-snug/p21.blend --python mk22.py 2>&1 | grep -E "MK22|Error"
cd ../credna-snug; grep -n "p21\|p16j" ps.sh psw.sh bs.sh chk.sh | head -20
