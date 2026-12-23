set -e
cd /home/claude/deliver195/native12/credna-plate; mkdir -p before
B=/home/claude/deliver195/native12/battle12
[ -f before/Credna.blend ] || { cp -p /home/claude/blendwork/battle12/Credna.blend before/; cp -p $B/CD_x06.bfres.zst $B/CD_x06.matb.zst before/; cp -p /home/claude/native12/clearance.py before/clearance.py; }
sha256sum before/* | cut -c1-16
taskset -c 2,3 blender -b --factory-startup --disable-autoexec /home/claude/blendwork/battle12/Credna.blend --python port.py 2>&1 | grep -E "PORT|Error|Assert"
taskset -c 2,3 blender -b --factory-startup --disable-autoexec /home/claude/blendwork/battle12/Credna.blend --python port.py 2>&1 | grep -E "PORT|Error|Assert"
