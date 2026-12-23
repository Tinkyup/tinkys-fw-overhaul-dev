cd /home/claude/native12; S=/home/claude/blendwork/battle12/skirt-study
F="414MA:W3:IdleLoop:0 414MA:W3:AttackC:20 414MA:W3:AttackC:40 414MA:W3:AttackC:60 414MA:W3:AttackC:80 414MA:W3:IdleDLoop:0"
taskset -c 0 python3 -B $S/skirt_pose.py /home/claude/deliver195/native12/demoground-d7khqn6o/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst x06 $S/pose_live.npz $F > $S/pose_live.log 2>&1 &
taskset -c 1 python3 -B $S/skirt_pose.py /home/claude/deliver195/native12/battle12/CD_x06.bfres.zst x06 $S/pose_fit.npz $F > $S/pose_fit.log 2>&1 &
wait; tail -2 $S/pose_live.log $S/pose_fit.log
python3 -c "
import numpy as np,sys; sys.path.insert(0,'/home/claude/native12')
from divine import B; import zstandard
d=zstandard.ZstdDecompressor().decompress(open('/home/claude/deliver195/native12/demoground-d7khqn6o/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst','rb').read(),max_output_size=1<<30)
print([(n,len(p)) for n,p,u,f,_ in B.bfres_shapes(d)])
z=np.load('$S/pose_live.npz'); print([(k,z[k].shape) for k in z.files if k.startswith('414MA:W3:IdleLoop:0')])"
