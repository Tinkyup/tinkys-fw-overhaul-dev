cd /home/claude/deliver195/native12/credna-snug
mkdir -p ../credna-up/ps; c=0
for B in p32 ../credna-up/hsR; do n=$(basename $B)
  for k in $(seq 1 12); do (for cl in $(sed -n "$k~12p" clips.txt); do BACK=0.11,1.15,1.46 CLIP=$cl EVERY=1 taskset -c $c blender -b --factory-startup --disable-autoexec $B.blend --python plate_sink.py 2>&1 | grep -E "^PLATE|Error|Trace"; done > ../credna-up/ps/${n}_$k.log) & c=$((c+1)); done
  (OUT=hairmin_$n.npy STEP=4 taskset -c $c blender -b --factory-startup --disable-autoexec $B.blend --python ../credna-hood/blender/hairmin.py 2>&1 | grep -E "under|Error|Trace" > ../credna-up/ps/hair_$n.log) & c=$((c+1))
done; wait
cd ../credna-up; for n in p32 hsR; do cat ps/${n}_*.log > ps/$n.log; python3 /home/claude/deliver195/native12/credna-up/pssum.py ps/$n.log; cat ps/hair_$n.log; done
python3 - <<'P'
import numpy as np
H='/home/claude/deliver195/native12/credna-hood/blender/'
a,b=np.load(H+'hairmin_p32.npy'),np.load(H+'hairmin_hsR.npy'); ch=np.abs(a-b)>1e-6
print('hair clearance over idle clips, vertices that changed',ch.sum(),'| min before %.1f after %.1f mm | under 3.1 mm before %d after %d'%(a.min()*1000,b.min()*1000,(a<0.0031).sum(),(b<0.0031).sum()))
P
