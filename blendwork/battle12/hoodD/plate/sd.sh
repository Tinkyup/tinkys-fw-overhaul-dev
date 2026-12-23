cd /home/claude/deliver195/native12/credna-snug
OUT=/home/claude/deliver195/native12/credna-snug/p26.blend blender -b --factory-startup --disable-autoexec p24.blend --python ../credna-plate/side.py 2>&1 | grep -E "SIDE|Error|line"
for b in p24 p26; do CLIP=999MA_W3_Charge EVERY=5 blender -b --factory-startup --disable-autoexec $b.blend --python vsweep.py 2>&1 | grep -E '^VS|Error' > vt_$b.log & done; wait
for b in p22 p24 p26; do python3 vsdiff.py vt_p16j.log vt_$b.log; done
