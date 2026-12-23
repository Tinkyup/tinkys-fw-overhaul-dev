import bpy,os,numpy as np
os.environ.setdefault('CLIP','414MA_W3_IdleLoop'); os.environ['BACK']='9,1.15,9'
src=open('/home/claude/deliver195/native12/credna-snug/plate_sink.py',encoding='utf-8').read().split("clip=os.environ['CLIP']")[0]
exec(src)
from mathutils.bvhtree import BVHTree
Bo=O['Credna • CD_414a_Body']; BP=ev(Bo); Bo.data.calc_loop_triangles(); bb=BVHTree.FromPolygons([Vector(p) for p in BP],[tuple(t.vertices) for t in Bo.data.loop_triangles])
DP=ev(O['Credna • CD_414a_Dress'])
for a in sorted([a for a in ANC if a[0].endswith('Dress') and a[5]<0.006],key=lambda a:a[5]):
    p=DP[a[1]]; q=bb.find_nearest(Vector(p),0.1)
    print('N',a[1],'xyz %.3f %.3f %.3f'%tuple(p),'hood gap %.1f'%(a[5]*1000),'body %.1f'%(q[3]*1000 if q[0] else -1))
