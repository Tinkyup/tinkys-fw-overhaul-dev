cd /home/claude/native12; S=/home/claude/blendwork/battle12/skirt-study
MODE=free taskset -c 0,1 python3 -B $S/mk_core.py $S/free08.bfres.zst 0.08 2>&1 | tail -3
F="414MA:W3:IdleLoop:0 414MA:W3:AttackC:20 414MA:W3:AttackC:40 414MA:W3:AttackC:60 414MA:W3:AttackC:80 414MA:W3:IdleDLoop:0"
taskset -c 0 python3 -B $S/skirt_pose.py $S/free08.bfres.zst x06 $S/pose_free08.npz $F > $S/pose_free08.log 2>&1
cd /home/claude; A=()
for sp in $F; do t=$(echo $sp | tr ':' '_'); A+=("free08_$t=$S/free08.bfres.zst=CD_x06_BC=$S/pose_free08.npz=$sp"); done
taskset -c 0,1 blender -b --factory-startup --disable-autoexec --python $S/skirt_render2.py -- $S/r2 "${A[@]}" 2>&1 | grep -E "SKIRT|Error|Trace|KeyError"
python3 -c "
from PIL import Image,ImageDraw
D='$S/r2/'
sp=['414MA_W3_IdleLoop_0','414MA_W3_AttackC_20','414MA_W3_AttackC_40','414MA_W3_AttackC_60','414MA_W3_AttackC_80','414MA_W3_IdleDLoop_0']
W,H=380,450; s=Image.new('RGB',(W*6,H*4+80),(30,30,30)); d=ImageDraw.Draw(s)
for i,t in enumerate(sp):
  for j,l in enumerate(['live','core08','free08','fit']):
    im=Image.open(D+f'{l}_{t}_skirt_back.png').convert('RGB').resize((W,H)); s.paste(im,(i*W,20+j*(H+20)))
    d.text((i*W+4,2+j*(H+20)),l+' '+t,fill=(255,255,255))
s.save(D+'sheet4.jpg',quality=85)"
