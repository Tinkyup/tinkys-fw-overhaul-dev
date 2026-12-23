cd /home/claude/deliver195/native12/credna-up
H=$(python3 -c "exec(open('common.py').read().split('\n')[[i for i,l in enumerate(open('common.py').read().split('\n')) if l.startswith('H=')][0]]); print(H)" 2>/dev/null)
echo H=$H
ls $H/clips | sed 's/.npz$//' > clips.txt; wc -l clips.txt
mkdir -p full; rm -f full/*.log
c=0
for b in /home/claude/deliver195/native12/credna-snug/p32 L05 M25; do
  n=$(basename $b)
  for k in $(seq 0 9); do
    CL=$(awk -v k=$k 'NR%10==k' clips.txt | paste -sd,); [ $k = 0 ] && CL=REST,$CL
    (CLIPS=$CL EVERY=1 taskset -c $c blender -b --factory-startup --disable-autoexec $b.blend --python meas.py 2>&1 | grep -E "^MEAS|Error|Trace|line " > full/${n}_$k.log) &
    c=$((c+1))
  done
done
wait; for n in p32 L05 M25; do cat full/${n}_*.log > full/$n.log; grep -c ^MEAS full/$n.log; done
