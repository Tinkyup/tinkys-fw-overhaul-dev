"""Run mount_capes.py from the built Mods IPS on made-up units: every outfit on every armour, on the elephant (no armour), on foot, on other mounts and with other
outfits. Real code: the site and its stub. Every byte of the unit, cloth and colliders is compared. argv (optional): the IPS file."""
import os,struct,sys
if len(sys.argv)>1:
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    blob=Path(sys.argv[1]).read_bytes()
else:
    from common import *
    blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
import mount_capes as M
from mount_capes_table import *
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
seg=(root/'deliver195/patch12/seg10').read_bytes()
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x100000)
u.mem_write(0,seg[:len(seg)//4*4])
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;u.mem_write(p-256,blob[k+6:k+10])
BASE=0x3000000;SIZE=0x40000;SP=0x30f0000
X=lambda i:UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X30 if i==30 else UC_ARM64_REG_X0+i
f32=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]
LOADER,BODY,ARMOUR,MGR,HORSE,PARTS,SKEL,NAMES,TEXT,BONES,MATS,COMP,OTHER,GROUPS,JOINTS=[BASE+k*0x2000 for k in range(15)];MOUNT=BODY+0x1000
# (bone the first joint hangs from, name of the group, taken by the patch)
KINDS=[('Jnt_C_Mant0','Jnt_C_ClothCD1__Ca_',True),('Jnt_C_Spine2','Jnt_C_ClothCD1__Ha_',True),('Jnt_L_Clavicle','Jnt_L_ClothCD1__Ha_',True),('Jnt_R_Cape0','Jnt_R_ClothCD1__Ha_',True),
       ('Jnt_C_Hip','Jnt_C_ClothCD1__Sk_',False),('Jnt_C_Hip','Jnt_C_ClothCD1__Mt_',True),('Jnt_R_Arm1','Jnt_R_ClothCD1__Mr_',True),('Jnt_R_Arm1','Jnt_R_ClothCD1__Sl_',False)]
def unit(body,armour,colliders=21,mount='BD_201a'):
    m=bytearray(SIZE)
    def put(a,fmt,*v):struct.pack_into('<'+fmt,m,a-BASE,*v)
    def name(a,s):
        s=s.encode();put(a+0x10,'%ds'%len(s),s);put(a+0x110,'Q',len(s))
    put(LOADER+0x198,'Q',BODY);put(LOADER+0x1c8,'Q',ARMOUR if armour else 0);put(LOADER+0x248,'Q',0x1234567890)
    name(BODY,'体:'+body);put(LOADER+0x1c0,'Q',MOUNT if mount else 0)
    if mount:name(MOUNT,'馬:'+mount)
    if armour:name(ARMOUR,'馬鎧:'+armour)
    put(BODY+0x210,'QQ',PARTS,PARTS+32);put(PARTS,'QQQQ',0,OTHER,OTHER+0x100,COMP)
    put(OTHER+8,'Q',ARMOUR);put(OTHER+0x108,'Q',BODY);put(OTHER+0x148,'Q',7)
    put(COMP+8,'Q',BODY);put(COMP+0x48,'Q',MGR+0x18)
    put(MGR+0x18+0x30,'QQ',HORSE,HORSE+0x70*colliders)
    for k in range(colliders):
        for j in range(28):put(HORSE+k*0x70+4*j,'f',.1+k+j/64)
    put(SKEL,'Q',OTHER+0x800);put(OTHER+0x808,'Q',NAMES);put(SKEL+0x10,'QQQ',BONES,0,MATS)
    bones=['Root']
    def bone(s,parent):
        i=len(bones);bones.append(s);t=TEXT+i*0x20;put(t,'H',len(s));put(t+2,'%ds'%len(s),s.encode());put(NAMES+i*16+0x20,'Q',t);put(BONES+i*0x60+0x2a,'H',parent);return i
    put(COMP+0x18,'QQ',GROUPS,GROUPS+0xb0*(len(KINDS)+1));at=JOINTS;joints=[]
    for g,(parent,s,cape) in enumerate(KINDS):
        put(GROUPS+g*0xb0,'QQQ',SKEL,at,at+6*0xa0);put(GROUPS+g*0xb0+0x82,'BB',g%2,int(body in RIDING));p=bone(parent,0);first=at
        for r in range(3):
            for c in range(2):
                i=bone(s+'%d%d'%(c,r),p if not r else i-1);put(at+0x60,'Q',MATS+64*i);put(at,'Q',at-0x140 if r else 0)
                put(at+0x68,'f',(.04,.09,.3)[r]);put(at+0x98,'B',0)
                if c and r:put(at+0x8c,'B',1);put(at+0x90,'ff',-20,35)
                joints.append((at,g,r,c));at+=0xa0
    put(SKEL+0x50,'H',len(bones))
    return m,joints
def expect(m,joints,body,armour):
    """armour: that of the mount, or the elephant's model"""
    m=bytearray(m);a=armour[:6];horse=a in RAISE;fly=body in FLYERS if a in ORNIUS+(ELEPHANT,) else body in PEGASI
    if body in RIDING:
        for g,(_,_,cape) in enumerate(KINDS):
            if cape:m[GROUPS+g*0xb0+0x83-BASE]=0
        return bytes(m)
    if not (body in BODIES if horse else fly):return bytes(m)
    limit,radius=CLASSES[BODIES[body]] if horse else WINGS if a in PEGASUS else BROAD if a==ELEPHANT else AIR
    def get(a):return struct.unpack_from('<f',m,a-BASE)[0]
    def put(a,fmt,*v):struct.pack_into('<'+fmt,m,a-BASE,*v)
    if horse:
        for k in (0,14,17,20):p=HORSE+k*0x70+8;put(p,'f',f32(get(p)+RAISE[a]))
    for g,(_,_,cape) in enumerate(KINDS):
        if cape:put(GROUPS+g*0xb0+0x82,'BB',0,1)
    for a,g,r,c in joints:
        if not KINDS[g][2] or not r:continue
        put(a+0x68,'f',max(get(a+0x68),radius));put(a+0x98,'B',1)
        if limit and not c:put(a+0x8c,'B',1);put(a+0x90,'ff',-limit,limit)
    return bytes(m)
def run(m,mgr=MGR):
    u.mem_write(BASE,bytes(m));u.mem_write(SP+0x78,struct.pack('<Q',mgr))
    want={i:0x1111*(i+1) for i in range(31)};want[19]=LOADER
    for i,v in want.items():u.reg_write(X(i),v)
    u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(M.LOAD,M.LOAD+4,count=20000)
    assert u.reg_read(UC_ARM64_REG_PC)==M.LOAD+4 and u.reg_read(UC_ARM64_REG_SP)==SP
    assert u.reg_read(X(0))==0x1234567890
    assert all(u.reg_read(X(i))==want[i] for i in range(18,31))
    return bytes(u.mem_read(BASE,SIZE))
n=same=0
for body in sorted({*BODIES,*FLYERS,*PEGASI,*RIDING}):
    for armour in (*RAISE,*ORNIUS,*PEGASUS,ELEPHANT):
        for tail in ('','m') if armour!=ELEPHANT else ('',):
            # only the horses' own list of 21 colliders is raised; the other mounts have other lists
            m,j=unit(body,armour+tail,21 if armour in RAISE else 12) if armour!=ELEPHANT else unit(body,None,9,ELEPHANT)
            got=run(m);want=expect(m,j,body,armour);assert got==want,(body,armour)
            does=body in RIDING or body in (BODIES if armour in RAISE else PEGASI if armour in PEGASUS else FLYERS);assert (got!=bytes(m))==does;n+=does;same+=not does
KNOWN={*RAISE,*ORNIUS,*PEGASUS}
for body,armour in [('CD_133','CD_%d'%k) for k in range(270,305) if 'CD_%d'%k not in KNOWN]+[('CD_133',None),('CD_133','CD_390'),('CD_134','CD_290'),('CD_002y','CD_290'),('CD_001','CD_286'),('CD_301b','CD_280'),('CD_x05','CD_290')]:
    m,j=unit(body,armour)
    assert run(m)==bytes(m),(body,armour);same+=1
for mount in (None,'BD_284','CD_285','CD_294','CD_28'):m,j=unit('CD_133',None,mount=mount);assert run(m)==bytes(m),mount;same+=1
m,j=unit('CD_133','CD_290',colliders=20);assert run(m)==bytes(m)
m,j=unit('CD_133','CD_290');assert run(m,0)==bytes(m)
m,j=unit('CD_133',None,mount=ELEPHANT);assert run(m,0)==bytes(m)
print('Capes on mounts:',n,'outfits and mounts as the table says;',same+3,'others untouched; registers and stack kept')
