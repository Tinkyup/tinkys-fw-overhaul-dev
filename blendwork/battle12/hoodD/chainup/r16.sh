cd /home/claude/deliver195/native12/credna-up
mk(){ (cd /home/claude/deliver195/native12/credna-snug; env $2 OUT=/home/claude/deliver195/native12/credna-up/$1.blend taskset -c $3 blender -b --factory-startup --disable-autoexec p32.blend --python /home/claude/deliver195/native12/credna-up/up.py 2>&1 | grep -E "crossings with|seat2|tilt|Error|Trace|line " | sed "s/^/$1 /"); }
F="FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0"
mk L10 "DZ=0.015 DZL=0.010 $F" 0 & mk L05 "DZ=0.015 DZL=0.005 $F" 1 & mk M20 "DZ=0.02 DZL=0.010 $F" 2 & mk M25 "DZ=0.025 DZL=0.012 $F" 3 & wait
CL=414MA_W3_IdleLoop,999MA_W3_IdleLoop,999MA_W5_IdleLoop,999MA_W1_IdleLoop,999MA_W3_Charge,999MA_W5_AttackC,998MA_W1_Attack1,999MA_W3_Attack2,999MA_W1_Attack3,414MA_W3_AttackC
i=0; for b in L10 L05 M20 M25; do CLIPS=REST,$CL EVERY=5 taskset -c $i blender -b --factory-startup --disable-autoexec $b.blend --python meas.py 2>&1 | grep -E "^MEAS|Error|Trace|line " > n_$b.log & i=$((i+1)); done; wait
python3 mclip.py n_L10.log n_L05.log n_M20.log n_M25.log
