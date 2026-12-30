"""Capes on horses lie over the horse's back and its armour, native 1.2 code (owner, 2026-12-24: "clear the cape from all horse
mounted classes from clipping? Great knight also has a different height / Dyan cape for one still clips").

A rider's cape collides with the bare horse only (list 1 of the cloth colliders), never with its armour, and joints without
cloth_use_capsule are tested as points. So the strips slide down both sides and the cloth between them goes through the
horse's back. LOAD (131072 0x109f034, just after the horse's armour is attached in the unit loader 0x109d680) now does this for
the outfits in BODIES, only with a horse and one of the horse armours CD_276 to CD_298:
- the horse's four hip colliders grow by RAISE of that armour (the armours sit 5 to 16 cm above the horse);
- cape joints use the game's capsule test, with at least the radius of the outfit's class;
- cape joints without a sideways limit of their own get one, so the strips stay on the horse's back.
Cape = a cloth group whose first joint hangs from a bone Mant / Spin(e) / Clav(icle) / Cape, or is called Jnt_?_ClothCD?__M*. All values are written to the loaded
unit, not to files: on foot nothing changes. The unit loader builds the colliders anew each time.
Since 2026-12-25 (owner: "riding and flying mounts INCLUDING elephants and ornius") also on Ornius, wyvern and pegasus mounts (told by their
armour) and on the elephant, which wears none (told by its model in slot 5): FLYERS and PEGASI with AIR, WINGS and BROAD, no raised colliders.
Since 2026-12-30 the capes of RIDING (cut for the saddle) are taken off the mount's colliders instead, on every mount.
Values: blendwork/cape_horses (offline cloth model; fit.py, choose.py, survey.py)."""
import struct
from skirmish_relevel import ins
LOAD=0x10a75d4        # native; 131072 0x109f034
OLD=0x109f034
PURPOSE='capes on horses'
EXPECT={LOAD-0x18:'bl #0x1110160',LOAD-0x14:'tbz w0, #0, #0x10a75d4',LOAD-0x10:'ldr x1, [x19, #0x1c8]',LOAD:'ldr x0, [x19, #0x248]',LOAD+4:'add x1, x19, #0x1d0',
        0x10a5ef4:'ldr x8, [x19, #0x1c0]',0x10a5ef8:'add x22, x19, #0x1c0',0x10a7070:'add x0, x23, #0x18',0x10a7080:'bl #0xa703e0',0x10a7028:'ldr x23, [sp, #0x78]'}
from mount_capes_table import AIR,BODIES,BROAD,CLASSES,ELEPHANT,FLYERS,ORNIUS,PEGASI,PEGASUS,RAISE,RIDING,WINGS
bits=lambda v:struct.unpack('<I',struct.pack('<f',v))[0]
def word(reg,v):
    v=bits(v);assert not v&0xffff,'use a value whose low half is zero'
    return f'movz w{reg},#{v>>16:#x},lsl #16'
def key(body):
    """the number that Hook computes from a body's name: CD_022x -> 22*16+9, CD_352a -> 352+2400"""
    n,c=body[3:6],body[6:]
    if n[0] in 'lmnouvwx':return (ord(n[0])-48)*100+int(n[1:])+2400
    n=int(n)
    return n+2400 if n>=300 else n*16+(ord(c)-0x70 if c else 0)
def code():
    colon=int.from_bytes(b':CD_','little');tags=[int.from_bytes(s,'little') for s in (b'Mant',b'Spin',b'Clav',b'Cape')]
    const=lambda r,v:[f'movz w{r},#{v&0xffff:#x}',f'movk w{r},#{v>>16:#x},lsl #16']
    # x8 = the mount: 0 a horse, 1 Ornius or wyvern, 2 the pegasus family, 3 the elephant; w14 = how much the hip colliders grow (horses only)
    kinds={}
    for b in {*BODIES,*FLYERS,*PEGASI}:kinds.setdefault((BODIES.get(b,''),b in FLYERS,b in PEGASI),set()).add(key(b))
    for b in RIDING:kinds.setdefault(('R',False,False),set()).add(key(b))   # their capes touch no mount at all
    flat=[k for v in kinds.values() for k in v];assert len(flat)==len(set(flat)),'one setting per outfit number'
    mask=lambda l:const(10,sum(1<<int(a[3:6])-276 for a in l))+['lsr w10,w10,w12']
    out=[('L','Hook'),'ldr x9,[x19,#0x1c8]',*const(11,colon),'cbz x9,{Bare}','ldur w10,[x9,#0x16]','cmp w10,w11','b.ne {End}',
        'ldrb w10,[x9,#0x1a]','cmp w10,#0x32','b.ne {End}','ldrb w10,[x9,#0x1b]','ldrb w12,[x9,#0x1c]','mov w13,#10','madd w12,w10,w13,w12',
        'sub w12,w12,#604','cmp w12,#22','b.hi {End}',                       # 604 = 48*11+76: w12 = armour number - 276
        'mov w14,#0','mov w8,#1',*mask(ORNIUS),'tst w10,#1','b.ne {Body}','mov w8,#2',*mask(PEGASUS),'tst w10,#1','b.ne {Body}','mov w8,#0',*mask(RAISE),'tst w10,#1','b.eq {End}']
    rest=max(set(RAISE.values()),key=list(RAISE.values()).count)
    out+=[word(14,rest)]
    for a,v in sorted(RAISE.items()):
        if v!=rest:out+=[f'cmp w12,#{int(a[3:6])-276}','b.ne {Arm%s}'%a[3:6],word(14,v),('L','Arm'+a[3:6])]
    # without armour: only the elephant, by the name of its model (slot 5, just before the armour's)
    out+=['b {Body}',('L','Bare'),'ldr x9,[x19,#0x1c0]','cbz x9,{End}','ldur w10,[x9,#0x13]','cmp w10,w11','b.ne {End}','ldur w10,[x9,#0x17]','and w10,w10,#0xffffff',
        *const(12,int.from_bytes(ELEPHANT[3:].encode(),'little')),'cmp w10,w12','b.ne {End}','mov w13,#10','mov w14,#0','mov w8,#3',('L','Body')]
    out+=['ldr x9,[x19,#0x198]','cbz x9,{End}','ldur w10,[x9,#0x13]','cmp w10,w11','b.ne {End}',
        'ldrb w10,[x9,#0x17]','ldrb w11,[x9,#0x18]','ldrb w12,[x9,#0x19]','madd w10,w10,w13,w11','madd w10,w10,w13,w12','mov w11,#5328','sub w10,w10,w11',
        'cmp w10,#300','b.hs {Late}','ldrb w11,[x9,#0x1a]','sub w11,w11,#0x70','cmp w11,#9','csel w11,w11,wzr,ls','add w10,w11,w10,lsl #4','b {Pick}',
        ('L','Late'),'add w10,w10,#2400',('L','Pick')]
    name=lambda k:'Set'+(k[0] or 'N')+str(k[1]+2*k[2])
    for k,v in sorted(kinds.items()):
        for n in sorted(v):
            out+=([f'cmp w10,#{n}'] if n<4096 else [f'movz w11,#{n}','cmp w10,w11'])+['b.eq {%s}'%name(k)]
    out+=['b {End}']
    for k in sorted(kinds):
        c,air,wings=k;out+=[('L',name(k))]
        if c=='R':out+=['mov w14,#0','mov w12,#0','mov w13,#0','b {Go}'];continue
        if c:limit,radius=CLASSES[c];out+=['cbnz w8,{Not%s}'%name(k),word(12,limit) if limit else 'mov w12,#0',word(13,radius),'b {Go}',('L','Not'+name(k))]
        else:out+=['cbz w8,{End}']
        out+=['b {Air}'] if air and wings else ['cmp w8,#2',('b.ne' if air else 'b.eq')+' {Air}','b {End}'] if air or wings else ['b {End}']
    out+=[('L','Air'),word(12,AIR[0]),word(13,AIR[1]),'cmp w8,#2','b.lo {Go}','b.hi {Broad}',word(12,WINGS[0]),word(13,WINGS[1]),'b {Go}',('L','Broad'),word(12,BROAD[0]),word(13,BROAD[1]),'b {Go}']
    return out+[('L','Go'),
        # x16 = the cloth of the body model: the entry of its parts whose owner is the model and whose colliders are the unit's
        'ldr x11,[sp,#0x78]','cbz x11,{End}','add x11,x11,#0x18','ldr x17,[x9,#0x210]','ldr x15,[x9,#0x218]',
        ('L','Part'),'cmp x17,x15','b.eq {End}','ldr x16,[x17],#8','cbz x16,{Part}','ldr x10,[x16,#8]','cmp x10,x9','b.ne {Part}','ldr x10,[x16,#0x48]','cmp x10,x11','b.ne {Part}',
        # hip colliders of the horse
        'cbz w14,{Joints}','ldp x0,x1,[x11,#0x30]','sub x1,x1,x0','cmp x1,#0x930','b.ne {End}','fmov s1,w14',
        *[t for k in (0,14,17,20) for t in (f'ldr s0,[x0,#{k*0x70+8:#x}]','fadd s0,s0,s1',f'str s0,[x0,#{k*0x70+8:#x}]')],
        ('L','Joints'),'fmov s1,w13','mov w14,#1','ldp x0,x1,[x16,#0x18]',
        ('L','Group'),'cmp x0,x1','b.eq {End}','ldp x2,x3,[x0,#8]','cmp x2,x3','b.eq {Next}','ldr x4,[x0]','cbz x4,{Next}',
        'ldr x5,[x4,#0x20]','ldr x6,[x2,#0x60]','sub x6,x6,x5','lsr x6,x6,#6','ldrh w8,[x4,#0x50]','cmp x6,x8','b.hs {Next}',
        'ldr x7,[x4]','ldr x5,[x7,#8]','add x5,x5,x6,lsl #4','ldr x5,[x5,#0x20]','ldrb w5,[x5,#0x12]','cmp w5,#0x4d','b.eq {Cape}',
        'ldr x5,[x4,#0x10]','mov w7,#0x60','madd x5,x6,x7,x5','ldrh w6,[x5,#0x2a]','cbz w6,{Next}','cmp w6,w8','b.hs {Next}',
        'ldr x7,[x4]','ldr x7,[x7,#8]','add x5,x7,x6,lsl #4','ldr x5,[x5,#0x20]','ldr w5,[x5,#8]',
        *[t for v in tags for t in (*const(6,v),'cmp w5,w6','b.eq {Cape}')],'b {Next}',
        ('L','Cape'),'cbz w13,{Off}','strb w14,[x0,#0x83]','strb wzr,[x0,#0x82]',
        ('L','Joint'),'ldr x7,[x2]','cbz x7,{Skip}','strb w14,[x2,#0x98]','ldr s0,[x2,#0x68]','fmaxnm s0,s0,s1','str s0,[x2,#0x68]',
        'cbz w12,{Skip}','ldrb w7,[x2,#0x8c]','cbnz w7,{Skip}','strb w14,[x2,#0x8c]','eor w8,w12,#0x80000000','stp w8,w12,[x2,#0x90]',
        ('L','Skip'),'add x2,x2,#0xa0','cmp x2,x3','b.ne {Joint}',
        'b {Next}',('L','Off'),'strb wzr,[x0,#0x83]',
        ('L','Next'),'add x0,x0,#0xb0','b {Group}',
        ('L','End'),'ldr x0,[x19,#0x248]',f'b @{LOAD+4:#x}']
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def add(composed,reserved,modules,extra,path):
    from elite_encounters import place
    gap=composed['gapasm'];main=modules[path]
    check(bytes(gap.mem))
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    labels,words=place(code(),gap,taken)
    assert LOAD not in taken and not set(words)&taken
    words[LOAD]=gap.b(LOAD,labels['Hook'])
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
