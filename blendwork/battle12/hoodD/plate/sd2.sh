cd /home/claude/deliver195/native12/credna-snug
OBJ='Credna • Hood revised' SRC='Credna • Original • CD_006_Dress' OUT=/home/claude/deliver195/native12/credna-snug/p27.blend blender -b --factory-startup --disable-autoexec p26.blend --python ../credna-plate/side2.py 2>&1 | grep -E "SIDE|Error|line"
CLIP=999MA_W3_Charge EVERY=5 blender -b --factory-startup --disable-autoexec p27.blend --python vsweep.py 2>&1 | grep -E '^VS|Error' > vt_p27.log
python3 vsdiff.py vt_p16j.log vt_p27.log
