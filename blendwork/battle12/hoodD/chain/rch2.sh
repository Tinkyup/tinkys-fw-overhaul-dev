cd /home/claude/deliver195/native12/credna-hood/blender
TAG=c7 ORIG=1 PANELS=orig CLIPF=414MA_W3_IdleLoop:0 CULL=1 ANGS=right blender -b p7.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
TAG=c7 ORIG=1 PANELS=orig CLIPF=414MA_W3_IdleLoop:0 CULL=1 CLOSE=1 CANGS=right ZC=0.0 blender -b p7.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
for B in 8 9; do
  TAG=c$B PANELS=revised CLIPF=414MA_W3_IdleLoop:0 CULL=1 ANGS=back,backleft,backright,right blender -b p$B.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
  TAG=c$B PANELS=revised CLIPF=414MA_W3_IdleLoop:0 CULL=1 CLOSE=1 CANGS=back,backleft,backright,right ZC=0.0 blender -b p$B.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
done
D=/home/claude/blendwork/battle12/review-2026-12-22
python3 sheet11.py $D/credna-chain2-standing.jpg ':back:straight back' ':backleft:back-left' ':backright:back-right' ':right:true side (right)'
python3 sheet11.py $D/credna-chain2-closeups.jpg 'close_:back:close-up, straight back' 'close_:backleft:close-up, back-left' 'close_:backright:close-up, back-right' 'close_:right:close-up, true side: gap to the back'
