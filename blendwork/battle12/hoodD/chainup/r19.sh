cd /home/claude/deliver195/native12/credna-up
mk(){ (cd /home/claude/deliver195/native12/credna-snug; env $2 OUT=/home/claude/deliver195/native12/credna-up/$1.blend taskset -c $3 blender -b --factory-startup --disable-autoexec p32.blend --python /home/claude/deliver195/native12/credna-up/up.py 2>&1 | grep -E "crossings with|seat2|tilt|mirror|Error|Trace|line " | sed "s/^/$1 /"); }
F="FIT=1 FIT2=1 SEAT=2 HOODW=1.0"
i=0; for z in 05 075 10 125 15; do mk E$z "DZ=0.0$z $F" $i & i=$((i+1)); mk T$z "DZ=0.0$z $F TILT=1 HG=0.008" $i & i=$((i+1)); done; wait
grep Idle clips.txt | paste -sd, > idle.txt
CL=$(cat idle.txt),999MA_W3_Charge,999MA_W5_AttackC,998MA_W1_Attack1,999MA_W3_Attack2,999MA_W1_Attack3,414MA_W3_AttackC
i=0; for z in 05 075 10 125 15; do for p in E T; do b=$p$z; (CLIPS=REST,$CL EVERY=3 taskset -c $i,$((i+16)) blender -b --factory-startup --disable-autoexec $b.blend --python meas.py 2>&1 | grep -E "^MEAS|Error|Trace|line " > n_$b.log) & i=$((i+1)); done; done; wait
cat > esum.py <<'P'
import json,sys
for f in sys.argv[1:]:
    R=[json.loads(l[5:]) for l in open(f) if l.startswith('MEAS ')]
    def s(rs,k): return '%4d/%4.1f'%(sum(r[k]['frames'] for r in rs),max(r[k]['depth_mm'] for r in rs))
    I=[r for r in R if 'Idle' in r['clip'] or r['clip']=='REST']; A=[r for r in R if r not in I]
    print(f.ljust(12),'IDLE',sum(r['frames'] for r in I),' '.join(k[:5]+' '+s(I,k) for k in ('white','hood','banner','belt','pauldron')),'| ATK',sum(r['frames'] for r in A),' '.join(k[:5]+' '+s(A,k) for k in ('white','hood','banner','belt')))
P
python3 esum.py n_E05.log n_T05.log n_E075.log n_T075.log n_E10.log n_T10.log n_E125.log n_T125.log n_E15.log n_T15.log
