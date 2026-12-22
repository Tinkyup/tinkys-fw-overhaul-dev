"""Run the English text size hook on the stock 1.2 fit code, for every text box in the game's layouts.

Default: the built Mods IPS of the current stage. FW12_SEG and FW12_IPS name other files (cloud sessions).
FW_PANES: optional TSV of layout text boxes (arc, layout, pane, font, w, h, sx, sy, fw, fh, ...)."""
import os,struct,sys
from pathlib import Path
import textsize
from unicorn import *
from unicorn.arm64_const import *
if 'FW12_SEG' in os.environ:
    seg=Path(os.environ['FW12_SEG']).read_bytes();blob=Path(os.environ['FW12_IPS']).read_bytes()
else:
    from common import *
    seg=(root/'deliver195/patch12/seg10').read_bytes()
    blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
textsize.check(seg)
patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=blob[k+6:k+10]
assert textsize.FIT in patch
def machine(patched):
    u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_write(0,seg)
    if patched:
        for p,w in patch.items():u.mem_write(p,w)
    u.reg_write(UC_ARM64_REG_CPACR_EL1,3<<20)
    return u
PANE,RAW,OUT,SPACE,FP=0x2300000,0x2310000,0x2310010,0x2310020,0x2320000
new,stock=machine(True),machine(False)
def fit(u,lang,w,h,fw,fh,units,lines=1,cs=0.0,lower=0.745):
    """units: widest line in font units (49 = the font's own width)."""
    # Pack the pane with the game's own code first.
    u.mem_write(PANE+0x50,struct.pack('<2f',w,h));u.mem_write(PANE+0xf8,struct.pack('<4f',fw,fh,0,cs))
    u.reg_write(UC_ARM64_REG_X19,PANE);u.reg_write(UC_ARM64_REG_X29,FP);u.emu_start(0x196dd6c,0x196dda4)
    x25=struct.unpack('<Q',u.mem_read(FP+0x18,8))[0]
    u.mem_write(textsize.LANG,lang.encode().ljust(8,b'\0'))
    u.mem_write(RAW,struct.pack('<2f',units*fw/49,lines*fh));u.mem_write(FP-0x28,struct.pack('<2f',fw,fh));u.mem_write(SPACE,struct.pack('<f',cs))
    saved={r:0x7000+r for r in (22,23,26,27,28)}
    for r,v in {**saved,19:SPACE,20:RAW,21:PANE,24:OUT,25:x25}.items():
        u.reg_write(UC_ARM64_REG_X29 if r==29 else UC_ARM64_REG_X0+r,v)
    u.reg_write(UC_ARM64_REG_SP,0x2600000);u.reg_write(UC_ARM64_REG_S8,struct.unpack('<I',struct.pack('<f',lower))[0])
    u.emu_start(textsize.FIT,0x196e2a8,count=400)
    assert u.reg_read(UC_ARM64_REG_PC)==0x196e2a8 and u.reg_read(UC_ARM64_REG_SP)==0x2600000
    assert all(u.reg_read(UC_ARM64_REG_X0+r)==v for r,v in saved.items())
    assert u.reg_read(UC_ARM64_REG_X25)==x25 and u.reg_read(UC_ARM64_REG_X20)==RAW
    get=lambda a,n:struct.unpack(f'<{n}f',u.mem_read(a,4*n))
    return (*get(FP-0x28,2),*get(OUT,2),*get(SPACE,1))
near=lambda a,b:abs(a-b)<2e-3*max(1,abs(b))
# Help boxes: one size for every line length the game's own help uses, and it fits the box.
for w,h,s in ((368,92,.85),(346,96,.7994),(346,64,.7994),(360,100,.8317)):
    sizes={fit(new,'en-US',w,h,22.05,31.5,x,3)[:2] for x in range(50,962,13)}|{fit(new,'en-US',w,h,22.05,31.5,961,3)[:2]}
    assert len(sizes)==1,(w,sizes)
    a,b=sizes.pop();assert near(a/22.05,s) and near(b/31.5,s),(w,a/22.05,b/31.5)
    assert fit(new,'en-GB',w,h,22.05,31.5,961,3)[2]<=w
# Name rows.
for w in (192,194,216,218,222,224,236,240):
    sizes={fit(new,'en-US',w,36,24.5,35,x)[:2] for x in range(50,509)};assert len(sizes)==1
    a,b=sizes.pop();assert near(a/24.5,.755) and near(b/35,.755)
# Longer than that: narrowed by the game's own code on top, height kept.
a=fit(new,'en-US',192,36,24.5,35,548);assert near(a[2],192) and near(a[1]/35,.755) and near(a[0]/24.5,192/(548*.5))
# Letter spacing follows.
assert near(fit(new,'en-US',368,92,22.05,31.5,300,3,cs=2.0)[4],1.7)
# Every other language: identical to stock.
panes=[(192,36,24.5,35),(368,92,22.05,31.5),(346,96,22.05,31.5)]
if 'FW_PANES' in os.environ:
    panes=sorted({tuple(map(float,(p[4],p[5],p[8],p[9]))) for p in (l.rstrip('\n').split('\t') for l in open(os.environ['FW_PANES'],encoding='utf-8'))})
changed=[]
for w,h,fw,fh in panes:
    for x in (40,384,500,900,1300):
        ref=fit(stock,'en-US',w,h,fw,fh,x)
        for lang in ('zh-Hans','zh-Hant','ja','fr','de','es-419','ko'):assert fit(new,lang,w,h,fw,fh,x)==ref,(lang,w,h)
        if fit(new,'en-US',w,h,fw,fh,x)!=ref and (w,h,fw) not in changed:changed.append((w,h,fw))
print(len(panes),'kinds of text box; other languages identical to stock; English size set in',len(changed))
for c in changed:print('  %g x %g, font %g'%c)
print('text size checks passed')
