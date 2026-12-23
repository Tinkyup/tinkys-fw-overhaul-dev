cd /home/claude/deliver195/native12/credna-hood/blender
OFF=0.014,0 TARGET=0.0035 MIN=0.002 BENDMAX=0.006 TPOW=1 OUTB=p16 taskset -c 4,5 blender -b p9.blend --python chain5.py 2>&1 | grep -E "^\{|Error|Trace|line " | cut -c1-500
: > g13/jobs16.txt
for c in $(ls clips/*.npz | xargs -n1 basename | sed 's/.npz//'); do
  echo "CLIP=$c EVERY=1 blender -b p16.blend --python chaingap5.py 2>&1 | grep ^LINK" >> g13/jobs16.txt
  echo "CLIP=$c EVERY=2 blender -b p16.blend --python chainsink.py 2>&1 | grep ^SINK" >> g13/jobs16.txt
  echo "CLIP=$c EVERY=2 blender -b p16.blend --python chainsink2.py 2>&1 | grep ^SINK2" >> g13/jobs16.txt
  echo "CLIP=$c EVERY=2 blender -b p9.blend --python chainsink2.py 2>&1 | grep ^SINK2" >> g13/jobs16.txt
done
xargs -P 4 -I{} taskset -c 2,3,4,5 bash -c "{}" < g13/jobs16.txt > g13/all16.log
python3 gapsum5.py g13/all16.log
grep "^SINK " g13/all16.log > sink13/all16.log; grep "SINK p9" sink13/all.log >> sink13/all16.log
sed "s/'sink13\/all.log'/'sink13\/all16.log'/; s/p13.blend/p16.blend/" sinksum13.py > sinksum16.py; python3 sinksum16.py | head -12
echo V12DONE
