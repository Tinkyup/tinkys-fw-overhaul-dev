"""Protect hides the bystanders in Full Animations (owner, 2026-12-29: "in simple it should NOT hide, only in Full animations it should HIDE").

The same change as p1rec/shield_scene_code.py of 2026-12-29, for native 1.2, whose input IPS is older. The hiding waited for the native
hide bit ([board+0x4b8] & 4). Only the callable that calls 0x11156c0(1) sets it, and the zoom-in 0x1115a00 queues that one only for scene
flag 0x80. A Protect scene has flag 0x40 without 0x80, so nobody was ever hidden.

Four old words become jumps, found by their 131072 address:
  FACE   HoldFacing, every update of a scene character: the protector hides the others as soon as the camera mode is 3.
  HIDEW  the old hide routine: HideNodes replaces it. Its caller in the placement still only sets bit 27 of the participants.
  START  a new scene and END the full scene's exit: Restore shows exactly the nodes that carry the mark.
Simple Animations (flag 0x8000, mode 1) never hide. The native hide bit is neither read nor written."""
from skirmish_relevel import ins,target
PURPOSE='Protect hides bystanders in Full Animations'
HOOKS={'FACE':(0x1086b50,'ldr w9, [x19, #0x60]'),'START':(0x1109898,'adrp x16, #0x22f4000'),'END':(0x10f5490,'adrp x16, #0x21b1000')}   # 131072 site of the jump to it, its first word
HIDEW=(0xa94fa8,'ldr w10, [x10, #0x70]')
EXPECT={0x1115a40:'tbnz w8, #7, #0x1115b34',0x1115a98:'tbnz w8, #7, #0x1115b34',0x10fda48:'tbnz w9, #7, #0x10fda84',0x10fdae4:'mov w9, #0x2040',
        0x10fdb10:'b #0x11155d0',0x108f0f0:'add x0, x19, #0x1f0',0x1111f18:'ldr w9, [x20, #0x2c0c]'}
HIDF,NODES,MARK=0xde4,0xde8,0x4857   # in page 0x22f4000 (131072: 0x22b3de4, 0x22b3de8); MARK at node+0x126
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def armies(out):return ['adrp x9,0x224a000','ldr x9,[x9,#0x358]',f'cbz x9,{out}','ldr x9,[x9,#0x38]',f'cbz x9,{out}',
                        'movz x10,#0x7be0','movk x10,#8,lsl #16','add x9,x9,x10','mov w10,#4']
def code(at):
    main=[]
    for k in (0,1):   # a main character without a model yet: hide nobody, the next update tries again
        main+=[f'ldr x{k+1},[x9,#{0x28+0x18*k:#x}]',f'cbz x{k+1},{{HideOut}}',f'ldr x{k+1},[x{k+1},#0x58]',f'cbz x{k+1},{{HideOut}}',
               f'ldr x{k+1},[x{k+1},#8]',f'cbz x{k+1},{{HideOut}}']
    return [('L','Face'),'ldr w9,[x19,#0x60]','sub w10,w9,#2','cmp w10,#1','b.hi {FaceGo}',
        'adrp x9,0x21b1000','ldr x9,[x9,#0x1b8]','ldr x9,[x9]','cbz x9,{FaceGo}','ldr x10,[x9,#8]','cbz x10,{FaceGo}',
        'ldr w11,[x10,#0x74]','and w11,w11,#0x80000000','cbz w11,{FaceGo}',
        'adrp x11,0x2259000','ldr w11,[x11,#0x380]','cmp w11,#3','b.ne {FaceGo}',
        'mov w15,#1','mov x16,x19','bl {HideNodes}',('L','FaceGo'),'ldr w9,[x19,#0x60]',f'b @{at["FACE"]+4:#x}',
        # x9 scene table, x10 its info, x16 protector, w15 = 1 hide / 0 only bit 27 of the participants
        ('L','HideNodes'),'ldr w10,[x10,#0x70]','mov w11,#0x20c0','and w11,w10,w11','cmp w11,#0x40','b.ne {HideOut}',
        'tst w10,#0x8000','csel w15,w15,wzr,eq',
        'ldr x3,[x16,#0x58]','cbz x3,{HideOut}','ldr x3,[x3,#8]','cbz x3,{HideOut}',*main,
        'ldr w10,[x16,#0x60]','cmp w10,#2','csel x10,x1,x2,eq','adrp x11,0x22f4000',f'str x3,[x11,#{NODES:#x}]',f'str x10,[x11,#{NODES+8:#x}]',
        'cbz w15,{HideMark}',f'str w15,[x11,#{HIDF:#x}]',('L','HideMark'),f'movz w13,#{MARK:#x}',*armies('{HideOut}'),
        ('L','HideArmy'),'ldr x11,[x9]','add x9,x9,#0x18',('L','HideUnit'),'cbz x11,{HideNext}',
        'ldr x12,[x11,#0xe8]','cbz x12,{HideStep}','cmp x12,x1','b.eq {Actor}','cmp x12,x2','b.eq {Actor}','cmp x12,x3','b.eq {Actor}',
        'cbz w15,{HideStep}','ldp x5,x6,[x11,#0xf0]',
        ('L','HideNode'),'ldrb w14,[x12,#0x120]','cbz w14,{HideChild}','strb wzr,[x12,#0x120]','strh w13,[x12,#0x126]',
        ('L','HideChild'),'cmp x5,x6','b.hs {Actor}','ldr x12,[x5],#8','b {HideNode}',
        ('L','Actor'),'ldr x12,[x11,#8]','cbz x12,{HideStep}','ldr w14,[x12,#0x1a0]','orr w14,w14,#0x8000000','str w14,[x12,#0x1a0]',
        ('L','HideStep'),'ldr x11,[x11,#0x1b0]','b {HideUnit}',
        ('L','HideNext'),'subs w10,w10,#1','b.ne {HideArmy}',('L','HideOut'),'ret',
        # x9-x17 only
        ('L','Restore'),'adrp x9,0x22f4000',f'ldr w10,[x9,#{HIDF:#x}]','cbz w10,{ShowOut}',f'str wzr,[x9,#{HIDF:#x}]',*armies('{ShowOut}'),
        'mov w13,#1',f'movz w17,#{MARK:#x}',('L','ShowArmy'),'ldr x11,[x9]','add x9,x9,#0x18',('L','ShowUnit'),'cbz x11,{ShowNext}',
        'ldr x12,[x11,#0xe8]','cbz x12,{ShowStep}','ldp x14,x15,[x11,#0xf0]',
        ('L','ShowNode'),'ldrh w16,[x12,#0x126]','cmp w16,w17','b.ne {ShowChild}','strh wzr,[x12,#0x126]','strb w13,[x12,#0x120]',
        ('L','ShowChild'),'cmp x14,x15','b.hs {ShowStep}','ldr x12,[x14],#8','b {ShowNode}',
        ('L','ShowStep'),'ldr x11,[x11,#0x1b0]','b {ShowUnit}',
        ('L','ShowNext'),'subs w10,w10,#1','b.ne {ShowArmy}',('L','ShowOut'),'ret',
        # inside the scene builder, whose return address is on the stack; w8 stays
        ('L','Start'),'bl {Restore}','adrp x16,0x22f4000',f'b @{at["START"]+4:#x}',
        # a tail jump: x30 is the caller's
        ('L','End'),'stp x29,x30,[sp,#-16]!','bl {Restore}','ldp x29,x30,[sp],#16','adrp x16,0x21b1000',f'b @{at["END"]+4:#x}']
def add(composed,reserved,modules,result,extra,path):
    from elite_encounters import place
    gap=composed['gapasm'];main=modules[path]
    check(bytes(gap.mem))
    rows={int(r[1],16):i for i,r in enumerate(result) if r[0]==path and r[2] not in ('','-')}
    at={}
    for k,(site,want) in HOOKS.items():
        q=int(result[rows[site]][2],16);at[k]=target(main[q],q)
        assert ins(main[at[k]],at[k])==want,(k,hex(at[k]))
    at['HIDEW']=int(result[rows[HIDEW[0]]][2],16);assert ins(main[at['HIDEW']],at['HIDEW'])==HIDEW[1]
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    names,words=place(code(at),gap,taken)
    assert not set(words)&taken
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
    index={int(r[2],16):i for i,r in enumerate(result) if r[0]==path and r[2] not in ('','-') and r[3]=='candidate'}
    for k,name in (('FACE','Face'),('START','Start'),('END','End'),('HIDEW','HideNodes')):
        i=index[at[k]];assert result[i][-1]==hex(main[at[k]]) and not result[i][4],result[i]
        main[at[k]]=gap.b(at[k],names[name])
        result[i]=(*result[i][:-1],hex(main[at[k]]))
    print('Protect in Full Animations',{k:hex(names[k]) for k in ('Face','HideNodes','Restore','Start','End')})
