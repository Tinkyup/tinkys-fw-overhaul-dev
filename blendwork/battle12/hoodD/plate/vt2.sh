cd /home/claude/deliver195/native12/credna-snug
for b in p16j p22; do CLIP=999MA_W3_Charge EVERY=5 blender -b --factory-startup --disable-autoexec $b.blend --python vsweep.py 2>&1 | grep -E '^VS|Error' > vt_$b.log & done; wait
python3 vsdiff.py vt_p16j.log vt_p22.log
