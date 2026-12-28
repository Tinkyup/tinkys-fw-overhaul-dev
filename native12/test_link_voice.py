"""Assist lines (link_voice.py): the real routine for every voice code of the pack's list, Lind, Nomved and units with own lines, for the
four cue names and a named line. Checks the cue name that reaches the game's own play call.
argv: as test_recruit_gate.py."""
import sys,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if len(sys.argv)>2:segment,ips=(Path(a).resolve() for a in sys.argv[1:3])
else:
    from common import work
    segment,ips=root/'deliver195/patch12/seg10',work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled'
sys.path[:0]=[str(root/p) for p in ('native12','p1rec','','gd','exefs','deliver195/arm-test/root/usr/lib/python3/dist-packages')]
import numpy as np
from unicorn import *
from unicorn.arm64_const import *
import link_voice as S
seg=segment.read_bytes();blob=ips.read_bytes();patch={};p=5
while blob[p:p+4]!=b'EEOF':
    a,n=struct.unpack_from('>IH',blob,p);p+=6
    for k in range(0,n,4):patch[a-256+k]=int.from_bytes(blob[p+k:p+k+4],'little')
    p+=n
if 'new' in sys.argv:
    import os;here=os.getcwd();os.chdir(root/'exefs')
    import gapasm
    os.chdir(here)
    gapasm.mem=seg+bytes(-len(seg)%4096);words,_=S.build(gapasm,patch,set(patch));patch.update(words);print(len(words),'words added')
start=S.target(patch[S.SITES[0]],S.SITES[0])
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=w
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x100000);u.mem_write(0,image.tobytes())
Q=lambda a,*v:u.mem_write(a,struct.pack(f'<{len(v)}Q',*v))
X=lambda i:UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_LR if i==30 else UC_ARM64_REG_X0+i
UNIT,A,B,C,CODE,ARG,LONG,SLOT,SP,END=(0x3000000+0x1000*i for i in (0,1,2,3,4,5,6,7,0xf0,0xf8))
Q(UNIT+0xd0,A);Q(A+0x88,B);Q(B+0x20,1,C);Q(C+0x188,CODE);Q(CODE,CODE+0x100)
Q(B+0x188,0)
got=[]
def string(a):
    b=u.mem_read(a,24)
    if b[0]&1:n,d=struct.unpack_from('<QQ',b,8);return bytes(u.mem_read(d,n)).decode()
    return bytes(b[1:1+(b[0]>>1)]).decode()
def hook(u,pc,size,_):
    if pc==S.PLAY:
        got.append((string(u.reg_read(X(1))),u.reg_read(X(0)),u.reg_read(X(8))));u.reg_write(UC_ARM64_REG_PC,u.reg_read(X(30)))
u.hook_add(UC_HOOK_CODE,hook,begin=S.PLAY,end=S.PLAY)
def run(voice,arg):
    u.mem_write(CODE+0x100,voice.encode()+bytes(8));raw=arg.encode()
    if len(raw)<23:u.mem_write(ARG,bytes([len(raw)*2])+raw+bytes(23-len(raw)))
    else:u.mem_write(LONG,raw+b'\0');Q(ARG,0x41,len(raw),LONG)
    for i in range(29):u.reg_write(X(i),0xabc000+i)
    u.reg_write(X(0),UNIT);u.reg_write(X(1),ARG);u.reg_write(X(8),SLOT);u.reg_write(X(29),1);u.reg_write(X(30),END);u.reg_write(UC_ARM64_REG_SP,SP);got.clear()
    u.emu_start(start,END,count=2000)
    assert u.reg_read(UC_ARM64_REG_PC)==END and u.reg_read(UC_ARM64_REG_SP)==SP and [u.reg_read(X(i)) for i in range(19,29)]==[0xabc000+i for i in range(19,29)]
    (name,unit,slot),=got;assert (unit,slot)==(UNIT,SLOT);return name
SWAP={'Call':'Strategy_Join','Call_Senior':'Strategy_Join_Senior','Response':'Thanks','Response_Senior':'Thanks_Senior'}
LIST='Mar0 Smi0 Cla0 Jun0 Car0 Gra0 Mna0 Lec0 Day0 Sol0 Lyr0 Fot0 Ish0'.split();n=0
for voice in LIST+['Kra0','Nin0','Shi0','Gla0','Lin1','Nom1','Lin0','Nom0']:
    for arg in [*SWAP,'Name_Nin0','A_line_name_of_30_characters_x']:
        want=SWAP.get(arg,arg) if voice in LIST or voice in S.CODES else arg
        if voice=='Kra0':want={'Call':'Call_Senior','Call_Senior':'Call_Senior'}.get(arg,SWAP.get(arg,arg))
        name=run(voice,arg);assert name==want,(voice,arg,name,want);n+=1
print(n,'cases OK')
