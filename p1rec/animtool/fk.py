import struct,math,sys; sys.path.insert(0,'/home/claude/animtool')
import numpy as np
from bfres import *
from splice import read_frames
KS={0:('f',4),1:('h',2),2:('b',1)}
def local(d,b,frame):
    vals={}; o=b.base_off; i=0
    if b.flags&8:
        for k in range(3): vals[0x04+4*k]=struct.unpack_from('<f',d,o+i)[0]; i+=4
    if b.flags&0x10:
        for k in range(4): vals[0x20+4*k]=struct.unpack_from('<f',d,o+i)[0]; i+=4   # base rotate -> targets 0x20..
    if b.flags&0x20:
        for k in range(3): vals[0x10+4*k]=struct.unpack_from('<f',d,o+i)[0]; i+=4   # base translate -> targets 0x10..
    for c in b.curves:
        fr=read_frames(d,c); ch,sz=KS[c.ktype]
        k=struct.unpack_from('<%d%s'%(c.nkeys*4,ch),d,c.keys_off)
        if len(fr)==1: i=0;t=0
        else:
            f=min(max(frame,fr[0]),fr[-1]); i=max(j for j in range(len(fr)-1) if fr[j]<=f); t=(f-fr[i])/(fr[i+1]-fr[i])
        a=[k[4*i+j]*c.scale+(c.offset if j==0 else 0) for j in range(4)]
        vals[c.target]=a[0]+a[1]*t+a[2]*t*t+a[3]*t**3
    rx,ry,rz=vals.get(0x20,0),vals.get(0x24,0),vals.get(0x28,0)
    tr=np.array([vals.get(0x10,0),vals.get(0x14,0),vals.get(0x18,0)])
    return euler(rx,ry,rz),tr
def euler(x,y,z):
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Rz@Ry@Rx
CHAIN=['Loc_C_Trans','Jnt_C_Hip','Jnt_C_Spine1','Jnt_C_Spine2','Jnt_R_Clavicle','Jnt_R_Arm1','Jnt_R_Arm2','Jnt_R_Hand']
def world(d,F,frame,upto):
    bm={b.name:b for b in F.bones}; R=np.eye(3); T=np.zeros(3); out={}
    for nm in CHAIN:
        r,t=local(d,bm[nm],frame); T=T+R@t; R=R@r; out[nm]=(R.copy(),T.copy())
        if nm==upto: break
    return out
