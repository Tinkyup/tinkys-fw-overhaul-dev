cd /home/claude/deliver195/native12/credna-hood/blender
for B in 7 8; do
  P=$([ $B = 7 ] && echo orig,revised || echo revised)
  TAG=c$B ORIG=1 PANELS=$P CLIPF=414MA_W3_IdleLoop:0 CULL=1 ANGS=back,backleft,backright blender -b p$B.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
  TAG=c$B ORIG=1 PANELS=$P CLIPF=414MA_W3_IdleLoop:0 CULL=1 CLOSE=1 CANGS=back,backleft,backright ZC=0.0 blender -b p$B.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
done
D=/home/claude/deliver195/native12/credna-hood/blender
python3 sheet10.py $D/chain-standing.jpg ':back:straight back' ':backleft:back-left' ':backright:back-right'
python3 sheet10.py $D/chain-closeups.jpg 'close_:back:close-up, straight back' 'close_:backleft:close-up, back-left' 'close_:backright:close-up, back-right'
