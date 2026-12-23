cd /home/claude/deliver195/native12/credna-hood/blender
TAG=c7 ORIG=1 PANELS=orig CLIPF=414MA_W3_IdleLoop:-1 CULL=1 CLOSE=1 CANGS=right,left ZC=-0.05 blender -b p7.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
for B in 8 9; do TAG=c$B PANELS=revised CLIPF=414MA_W3_IdleLoop:-1 CULL=1 CLOSE=1 CANGS=right,left ZC=-0.05 blender -b p$B.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'; done
D=/home/claude/blendwork/battle12/review-2026-12-22
python3 sheet11.py $D/credna-chain2-closeups.jpg 'close_:back:close-up, straight back' 'close_:backleft:close-up, back-left' 'close_:backright:close-up, back-right'
python3 sheet11.py $D/credna-chain2-side.jpg 'close_:right:true side, rest pose: gap to the back' 'close_:left:true side (left), rest pose'
