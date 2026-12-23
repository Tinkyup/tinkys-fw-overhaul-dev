cd /home/claude/deliver195/native12/credna-up
for s in R L; do (env SIDE=$s OUT=$PWD/hs$s.blend blender -b --factory-startup --disable-autoexec ../credna-snug/p32.blend --python hoodsym.py 2>&1 | grep -E "HSYM|Error|Trace|line " | sed "s/^/$s /") & done; wait
