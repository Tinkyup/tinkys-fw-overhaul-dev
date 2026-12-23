cd /home/claude/deliver195/native12/credna-snug
for b in p27 p16j; do TAG=$b PX_back='358,363;357,363;359,364;358,370' PX_overR='238,507;237,507;238,500' PANELS=revised CLIPF=999MA_W3_Charge:25 CULL=1 CLOSE=1 CANGS=back,overR ZC=0.0 blender -b $b.blend --python pick.py 2>&1 | grep -E "^PICK|Error"; done
