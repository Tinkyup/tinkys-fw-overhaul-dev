cd /home/claude/deliver195/native12/credna-snug
for b in p24 p27; do OUT=/home/claude/deliver195/native12/credna-snug/${b}s.blend blender -b --factory-startup --disable-autoexec $b.blend --python ../credna-plate/stole.py 2>&1 | grep -E "STOLE|Error|line"; done
for b in p24s p27s; do CLIP=999MA_W3_Charge EVERY=5 blender -b --factory-startup --disable-autoexec $b.blend --python vsweep.py 2>&1 | grep -E '^VS|Error' > vt_$b.log & done; wait
for b in p24s p27s; do python3 vsdiff.py vt_p16j.log vt_$b.log; done
for b in p24s p27s; do TAG=$b PX_back='358,363;357,363;359,364;358,370' PX_overR='238,507;237,507;238,500' PANELS=revised CLIPF=999MA_W3_Charge:25 CULL=1 CLOSE=1 CANGS=back,overR ZC=0.0 blender -b $b.blend --python pick.py 2>&1 | grep -E "^PICK|Error" | cut -c1-90; done
