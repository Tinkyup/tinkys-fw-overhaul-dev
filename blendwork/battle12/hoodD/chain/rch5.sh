cd /home/claude/deliver195/native12/credna-hood/blender
TAG=c12 PANELS=revised CLIPF=414MA_W3_IdleLoop:0 CULL=1 ANGS=back,backleft,backright blender -b p12.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
TAG=c12 PANELS=revised CLIPF=414MA_W3_IdleLoop:0 CULL=1 CLOSE=1 CANGS=back,backleft,backright ZC=0.0 blender -b p12.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
TAG=c12 PANELS=revised CLIPF=414MA_W3_IdleLoop:-1 CULL=1 CLOSE=1 CANGS=right,left ZC=-0.05 blender -b p12.blend --python rclip.py 2>&1 | grep -E 'Error:|Trace'
echo R4DONE
