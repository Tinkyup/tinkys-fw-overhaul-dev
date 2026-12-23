cd /home/claude/deliver195/native12/credna-hood/blender
PERVERT=1 OFF=0.014,0 TARGET=0.0035 MIN=0.002 BENDMAX=0.006 TPOW=1 OUTB=p17 taskset -c 4,5 blender -b p9.blend --python chain5.py 2>&1 | grep -E "^\{|Error|Trace|line " | cut -c1-300
: > g13/jobs17.txt
for c in $(ls clips/*.npz | xargs -n1 basename | sed 's/.npz//'); do
  echo "CLIP=$c EVERY=1 blender -b p17.blend --python chaingap5.py 2>&1 | grep ^LINK" >> g13/jobs17.txt
  echo "CLIP=$c EVERY=2 blender -b p17.blend --python chainsink2.py 2>&1 | grep ^SINK2" >> g13/jobs17.txt
done
xargs -P 4 -I{} taskset -c 2,3,4,5 bash -c "{}" < g13/jobs17.txt > g13/all17.log
python3 gapsum5.py g13/all17.log
sed "s/all16/all17/" s2sum.py > s2sum17.py; python3 s2sum17.py
