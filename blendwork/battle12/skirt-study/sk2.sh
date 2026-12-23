cd /home/claude; S=blendwork/battle12/skirt-study; L=deliver195/native12/demoground-d7khqn6o/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst; F=deliver195/native12/battle12/CD_x06.bfres.zst
A=()
for sp in 414MA:W3:IdleLoop:0 414MA:W3:AttackC:20 414MA:W3:AttackC:40 414MA:W3:AttackC:60 414MA:W3:AttackC:80 414MA:W3:IdleDLoop:0; do t=$(echo $sp | tr ':' '_'); A+=("live_$t=$L=CD_x06_BC=$S/pose_live.npz=$sp" "fit_$t=$F=CD_x06_BC=$S/pose_fit.npz=$sp"); done
taskset -c 0,1 blender -b --factory-startup --disable-autoexec --python $S/skirt_render2.py -- $S/r2 "${A[@]}" 2>&1 | grep -E "SKIRT|Error|Trace|KeyError"
