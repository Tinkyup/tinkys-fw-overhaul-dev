cd /home/claude/deliver195/native12/credna-snug
for b in p16j p22 p24; do TAG=$b PANELS=revised CLIPF=999MA_W3_Charge:25 CLOSE=1 CANGS=back,overR,overL ZC=0.0 taskset -c 0,1 blender -b $b.blend --python vis.py 2>&1 | grep -E "^VIS|Error"; done
