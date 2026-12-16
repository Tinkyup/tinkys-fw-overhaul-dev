"""Three Lind emblems in the pack's 40px skill format. Run after the other Icon_System passes."""
from pathlib import Path
import sys,copy,struct,shutil,zstandard
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/p) for p in ('','iconjob','iconjob/rd','work72','gd')]
from vstyle import P,L,bez,tline,GX,GY,ellipse,circle,star4,down,bg,vicon
import numpy as np
import bc7view,bntx3
from install import lookup_ok,encode_rgba
from bntxmerge import unsarc,textures,resarc

def shape(*parts):
    return P(np.vstack(parts))
def blade():
    # Sword on a diagonal, with a ribbon of spell light passing over and behind.
    edge=P([(10,24),(28,6),(39,1),(34,12),(16,30)])
    ridge=P([(13,27),(39,1),(34,12),(16,30)])
    guard=P([(2,19),(8,20),(12,26),(20,32),(21,38),(16,36),(14,32),(7,25),(3,24)])
    hilt=L([(2,38),(12,28)],3.6)|P([(-2,36),(3,33),(7,37),(4,42)])
    gem=P([(9,28),(12,27),(13,30),(10,31)])
    line=bez((35,10),(46,17),(8,28),(9,18))
    light=tline(line,.2,2.4)
    back=tline(bez((9,18),(10,14),(20,10),(26,10)),2.4,.05)
    streak=tline(bez((40,20),(29,29),(22,29)),1.6,0)|tline(bez((2,18),(8,10),(22,6)),.4,1.7)
    main=((edge|guard|hilt)&~tline(line,2.6,5.5)&~gem)|light|back|star4(9,9,6,.27)
    return vicon('indigo',main,ridge|(guard&(GX>12)),ellipse(11,10,8,8)&~circle(11,10,6.6),streak,deep=hilt&(GX+GY>40))

def vigil():
    # Crested helm facing left, lit by a rising halo.
    crown=shape(bez((8,21),(9,6),(30,6),(32,19)),[(29,28),(26,33),(19,27),(17,19)])
    face=P([(4,23),(16,21),(20,32),(13,38),(8,34)])
    rim=P([(3,21),(14,15),(25,16),(22,19),(14,18)])
    cheek=shape([(25,16),(29,15)],bez((29,15),(25,26),(35,33)),[(27,32),(22,27)])
    visor=P([(2,22),(13,18),(24,19),(22,21),(13,21)])
    slots=P([(8,26),(10,25),(12,32)])|P([(11,24.7),(13,24),(15,32)])
    plume=shape(bez((17,10),(25,-4),(39,5),(43,16)),bez((43,16),(34,6),(28,8)),[(35,13),(26,10),(21,11)])
    halo=ellipse(18,20,16.8,16.8)&~circle(18,20,15.3)&(GY<28)
    rays=P([(5,11),(1,3),(7,9)])|P([(10,6),(11,-2),(12,5)])|P([(4,16),(-1,15),(5,14)])
    main=(((crown&~L([(7,20),(15,15),(23,16)],2.6))|rim|cheek|face)&~visor&~slots)|plume
    return vicon('navy',main,(GY>29)|(GX>23)|(plume&(GY>6)),halo,rays|star4(6,10,4,.24),deep=cheek&(GY>23))

def rites():
    # Raven bending over a single drop.
    bird=shape(bez((-3,26),(3,9),(15,1),(26,10)),[(30,15)],
               bez((30,15),(39,17),(40,24),(37,28)),
               bez((37,28),(35,23),(24,21),(21,22)),
               [(26,25),(19,25),(22,30),(15,28),(17,35),(11,31),(9,42),(-2,44)])
    eye=shape(bez((14,12),(18,14),(25,14)),bez((25,14),(22,22),(14,12)))&~circle(21,15,1)
    bill=tline(bez((26,15),(22,18),(23,22)),1.4,.3)|tline(bez((25,20),(32,19),(38,25)),1,.1)
    neck=P([(-2,34),(14,19),(6,30),(12,27),(2,40)])|P([(-1,26),(11,15),(0,31)])
    droplet=shape(bez((32,24),(32,27),(27,30),(28,33)),bez((28,33),(29,38),(36,37),(36,32)),bez((36,32),(36,30),(33,28),(32,24)))
    rays=P([(24,6),(26,-2),(27,6)])|P([(30,10),(40,1),(32,13)])|P([(34,14),(41,12),(36,16)])
    return vicon('magenta',(bird&~eye&~neck&~bill)|droplet,(bird&(GY>19))|(droplet&(GX>33)),circle(20,15,13),rays,deep=(GY>29)&bird)

def pictures():
    return {k:np.clip(np.rint(fn()),0,255).astype(np.uint8) for k,fn in
            [('IconRD_LinBlade',blade),('IconRD_LinVigil',vigil),('IconRD_LinRites',rites)]}
def preview(images):
    tile=np.zeros((48,136,4),np.uint8);tile[:]=[31,30,40,255]
    for i,(key,img) in enumerate(images.items()):
        assert img.shape==(40,40,4)
        tile[4:44,4+i*44:44+i*44]=img
    bc7view.png(str(ROOT/'deliver195/Lind icons.png'),tile.tolist(),6)
    bc7view.png(str(ROOT/'deliver195/Lind native.png'),tile.tolist(),1)
MOD=ROOT/'out143/04007EF01F8AE000/Mods/romfs'
BK=ROOT/'p1rec/bak_lindicons'
LINKS={'SID_FW_帰還の刃':'IconRD_LinBlade','SID_FW_帰還の刃＋':'IconRD_LinBlade',
       'SID_FW_P_帰還の刃':'IconRD_LinBlade','SID_FW_ucls_リンド':'IconRD_LinVigil',
       'SID_FW_終祷':'IconRD_LinRites'}
def read(path):
    d,o,s,e=unsarc(str(path))
    x=bytes(d[o+s:o+e])
    assert lookup_ok(x)
    return d,o,s,e,x,textures(x)
def verify(root,images):
    from sk import SK
    skills=SK(root/'GameData/Skill.bin')
    for key,name in LINKS.items():assert skills.get(key,154)==name
    *_,textures_now=read(root/'Layout/Textures/Icon_System.arc.zst')
    *_,old=read(BK/'Icon_System.arc.zst')
    assert len(textures_now)>=len(old)+3
    full=len(textures_now)==len(old)+3
    if full:assert all(a.name==b.name and bytes(a.data)==bytes(b.data) for a,b in zip(old,textures_now))
    installed={}
    for tex in textures_now[len(old):len(old)+3]:
        key=tex.name.decode().removesuffix('^q')
        img=np.array(bc7view.decode_any(tex),np.uint8)
        assert np.array_equal(img,images[key])
        installed[key]=img
    assert installed.keys()==images.keys()
    preview(installed)
    print('3 Lind textures decoded exactly, 5 skill links verified')
def install(images):
    from sk import SK
    BK.mkdir(exist_ok=True)
    dst=MOD/'Layout/Textures/Icon_System.arc.zst'
    skill=MOD/'GameData/Skill.bin'
    if (BK/dst.name).exists() and len(read(dst)[-1])>len(read(BK/dst.name)[-1])+3:
        return verify(MOD,images)
    for f in (dst,skill):
        if not (BK/f.name).exists():shutil.copy2(f,BK/f.name)
    d,o,s,e,x,ts=read(BK/dst.name)
    order=bntx3.str_order(x)
    assert bntx3.build(ts,x,order)==x
    template=next(t for t in ts if t.name==b'IconSkill_Enemy^q')
    bh=1<<struct.unpack_from('<I',template.brti,0x34)[0]
    for name,img in images.items():
        t=copy.copy(template);t.brti=bytearray(template.brti);t.name=(name+'^q').encode()
        assert t.name not in order
        t.data=encode_rgba(img,bh)
        t.data+=bytes(template.size-len(t.data))
        ts.append(t);order.append(t.name)
    packed=bntx3.build(ts,x,order)
    assert lookup_ok(packed)
    out=zstandard.ZstdCompressor(level=19,write_checksum=True).compress(resarc(d,o,s,e,packed))
    assert dst.read_bytes() in (out,(BK/dst.name).read_bytes()),'Archive changed since backup'
    before=SK(skill)
    after=SK(skill)
    for key,name in LINKS.items():
        if after.get(key,154)!=name:after.sptr(key,154,name)
    tmp=skill.with_suffix('.iconstage')
    after.save(str(tmp))
    check=SK(tmp)
    assert list(before.rows)==list(check.rows)
    for k in before.rows:
        if k:
            for j in range(len(before.F)):
                assert check.get(k,j)==(LINKS[k] if k in LINKS and j==154 else before.get(k,j)),(k,j)
    arc=dst.with_suffix('.iconstage')
    arc.write_bytes(out)
    *_,staged=read(arc)
    assert [(a.name,bytes(a.data)) for a in ts]==[(a.name,bytes(a.data)) for a in staged]
    arc.replace(dst);tmp.replace(skill)
    verify(MOD,images)
if __name__=='__main__':
    imgs=pictures()
    if sys.argv[1:]==['--install']:install(imgs)
    elif sys.argv[1:]:verify(Path(sys.argv[1]),imgs)
    else:preview(imgs)
