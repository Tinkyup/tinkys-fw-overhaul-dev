cd /home/claude/deliver195/native12/credna-chain
H=/home/claude/deliver195/native12/credna-hood/blender
for b in p7 p8 p9; do blender -b --factory-startup --disable-autoexec $H/$b.blend --python dump.py -- $b.npz 'Credna • Hood revised' 'Credna • Original • CD_006_Dress' 2>&1 | grep -E "DUMPED|Error|Trace"; done
blender -b --factory-startup --disable-autoexec /home/claude/blendwork/battle12/Credna.blend --python dump.py -- cur.npz 'Credna • Original • CD_006_Dress' 2>&1 | grep -E "DUMPED|Error|Trace"
