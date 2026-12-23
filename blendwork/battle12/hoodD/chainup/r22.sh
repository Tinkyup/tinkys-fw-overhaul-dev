cd /home/claude/deliver195/native12/credna-up



mkdir -p full; 
c=0
for b in S15 S20 S25; do
  n=$(basename $b)
  for k in $(seq 0 9); do
    CL=$(awk -v k=$k 'NR%10==k' clips.txt | paste -sd,); [ $k = 0 ] && CL=REST,$CL
    (CLIPS=$CL EVERY=1 taskset -c $c blender -b --factory-startup --disable-autoexec $b.blend --python meas.py 2>&1 | grep -E "^MEAS|Error|Trace|line " > full/${n}_$k.log) &
    c=$((c+1))
  done
done
wait; for n in S15 S20 S25; do cat full/${n}_*.log > full/$n.log; grep -c ^MEAS full/$n.log; done
