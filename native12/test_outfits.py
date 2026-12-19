"""Exercise native appearance entries with mocked asset hashes and variable reads."""
from common import *
from outfits import fnv
from outfit_alt_data import PIDS,P3_PIDS
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
u.mem_map(0,0x2800000)
u.mem_write(0,(root/'deliver195/patch12/seg10').read_bytes())
def put(p,v):u.mem_write(p,struct.pack('<Q',v))
blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k)
    assert n==4
    u.mem_write(p-256,blob[k+6:k+10])
def run(p,q):
    u.emu_start(p,q,count=3000)
    assert u.reg_read(UC_ARM64_REG_PC)==q and u.reg_read(UC_ARM64_REG_SP)==0x2400000
def get(n):return u.reg_read(UC_ARM64_REG_X0+n)
def setr(n,v):u.reg_write(UC_ARM64_REG_X0+n,v)
def intercept(u,pc,*args):
    if pc==0x14c0740:options.append(get(2))
    elif pc==0x7f0960:
        assert get(0)==0x2259db0
        keys.append(get(1))
    elif pc==0x9b16a0:setr(0,1)
    elif pc==0x65cd00:setr(0,0 if get(1)==1 else var)
    else:return
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
u.hook_add(UC_HOOK_CODE,intercept)
person,ext,var=0x2300000,0x2310000,0x2320000
put(person+24,ext)
setr(19,person)
setr(23,0x2259000)
setr(24,0x224a000)
put(0x224ab10,0x2330000)
u.reg_write(UC_ARM64_REG_SP,0x2400000)
ids=set(PIDS)|set(P3_PIDS)|{'PID_example'}
for pid in ids:
    put(ext+0x570,fnv('衣装_'+pid.split('_',1)[1]))
    options=[]
    run(0x14c1314,0x14c131c)
    for value in [3]+[4]*(pid in P3_PIDS)+[5]*(pid in PIDS):
        assert get(1)==value,(pid,get(1),value)
        run(0x14c13bc,0x14c131c)
        assert options[-1]==value
    assert get(1)==2
    run(0x14c13bc,0x14c13c0)
for v in range(6):
    put(var+32,v)
    setr(0,var)
    run(0x7f03a4,0x7f03a8)
    assert get(8)==(1 if v==1 else 2)
    put(ext+0x570,1)
    keys=[]
    run(0x7f03f8,0x7f03fc)
    assert keys==list(map(fnv,{3:['FWP12'],4:['FWT3'],5:['FWALT','FWT3']}.get(v,[])))
keys=[]
run(0x7f0940,0x7f0944)
assert keys==[fnv('FWSW'),fnv('FWTS')]
setr(22,ext)
setr(26,person)
u.mem_write(ext+0x163,b'\x01')
put(person+128,1)
put(person+136,var)
put(var,var+8)
u.mem_write(var+8,b'AB_103FA_W#\0')
put(0x2259e10,0x2500000)
for mask in range(8):
    for i,key in enumerate(('SID_歩兵','重装移動','資格試験')):
        h=fnv(key)
        node=0x2600000+i*16
        put(node,h)
        put(0x2500000+8*(h&4095),node if mask>>i&1 else 0)
    run(0x7f16f8,0x7f16fc)
    assert get(8)==int(mask==1)
print(len(ids),'person lists, 6 variants, global keys and 8 animation cases passed')
