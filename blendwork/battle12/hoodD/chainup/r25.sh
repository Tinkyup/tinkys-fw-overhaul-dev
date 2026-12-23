cd /home/claude/deliver195/native12/credna-up
(OUT=hairmin_ha.npy STEP=4 taskset -c 31 blender -b --factory-startup --disable-autoexec h_a.blend --python ../credna-hood/blender/hairmin.py 2>&1 | grep -E "under|Error|Trace" > ps/hair_ha.log) &
mk(){ (env $2 OUT=/home/claude/deliver195/native12/credna-up/$1.blend taskset -c $3 blender -b --factory-startup --disable-autoexec h_a.blend --python up.py 2>&1 | grep -E "crossings with|mirror check|seat2|tilt|Error|Trace|line " | sed "s/^/$1 /") > log_$1.txt; }
F="FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0 MIRROR=1"
mk S15 "DZ=0.015 $F" 28 & mk S20 "DZ=0.020 $F" 29 & mk S25 "DZ=0.025 $F" 30 & wait
cat log_S*.txt | grep -v "mirror check pieces [14-9]"
sed -i 's/taskset -c $c /taskset -c $c /' r22.sh; bash r22.sh
python3 fsum.py p32 S15 S20 S25
python3 - <<'P'
import numpy as np
H='/home/claude/deliver195/native12/credna-hood/blender/'
a,b=np.load(H+'hairmin_p32.npy'),np.load(H+'hairmin_ha.npy')
print('hair clearance (idle clips): min before %.1f after %.1f mm | under 3.1 mm before %d after %d | under 6 mm before %d after %d'%(a.min()*1000,b.min()*1000,(a<0.0031).sum(),(b<0.0031).sum(),(a<0.006).sum(),(b<0.006).sum()))
P
