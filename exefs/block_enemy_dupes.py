"""After a map's units are placed (main 0x73DF60, called from the map-start step at 0x727660), mark every army unit
(force Player 0 / Absent 4) whose person name (MPID) matches an Enemy (1) or Third-army (2) unit on the map with the
game's own NeverSortie status (unit+0x1A0 bit 0x100; deploy menu greys it out and won't add it). Army units that were
pre-deployed are sent back to the bench the same way the deploy menu does it. Bits from earlier maps are cleared."""
import struct,subprocess,capstone,json,glob,numpy as np
mem=bytearray(open('main.mem','rb').read())
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def asm_many(lines):
    out=subprocess.run(['llvm-mc','-triple=aarch64','-show-encoding'],input='\n'.join(lines),capture_output=True,text=True)
    encs=[l.split('encoding: [')[1].split(']')[0] for l in out.stdout.split('\n') if 'encoding: [' in l]
    assert len(encs)==len(lines),(out.stderr[:2000])
    return [struct.unpack('<I',bytes(int(x,16) for x in e.split(',')))[0] for e in encs]
SITE=0x876070; PLACE=None; TRANSFER=0x6c6290; REPOS=0x73fc60
PAC=struct.unpack_from('<I',mem,SITE)[0]; assert PAC==0xD503237F, hex(PAC)  # pacibsp
P=[]  # program: ('L',name) | ('I',text) | ('B',kind,target)  kind in b,bl,cbz:x9,cbnz:w14,b.eq ...
def I(*xs): P.extend(('I',x) for x in xs)
def L(n): P.append(('L',n))
def B(k,t): P.append(('B',k,t))
# entry stub at SITE (ProcMapSeqSortie start): keep args, run MARK, then the original pacibsp
L('STUB'); I('stp x29,x30,[sp,#-0x60]!','mov x29,sp','stp x0,x1,[sp,#0x10]','stp x2,x3,[sp,#0x20]','stp x4,x5,[sp,#0x30]','stp x6,x7,[sp,#0x40]','str x8,[sp,#0x50]')
B('bl','MARK')
I('ldp x0,x1,[sp,#0x10]','ldp x2,x3,[sp,#0x20]','ldp x4,x5,[sp,#0x30]','ldp x6,x7,[sp,#0x40]','ldr x8,[sp,#0x50]','ldp x29,x30,[sp],#0x60','pacibsp'); B('b',SITE+4)
L('MARK'); I('stp x29,x30,[sp,#-0x60]!','mov x29,sp','stp x19,x20,[sp,#0x10]','stp x21,x22,[sp,#0x20]','stp x23,x24,[sp,#0x30]','stp x25,x26,[sp,#0x40]','str x27,[sp,#0x50]')
P.append(('ADRP',8,0x220a000)); I('ldr x8,[x8,#0x350]'); B('cbz:x8','DONE')
I('ldr x19,[x8,#0x38]'); B('cbz:x19','DONE'); I('mov w20,#250','mov x21,x19')
L('OUTER'); I('ldr x9,[x21,#0x188]'); B('cbz:x9','NEXTO'); I('ldr x10,[x21,#0x1b8]'); B('cbz:x10','NEXTO')
I('ldrb w10,[x10,#0x10]','cmp w10,#0'); B('b.eq','ARMY'); I('cmp w10,#4'); B('b.ne','NEXTO')
L('ARMY'); I('ldrb w11,[x21,#0x1a1]','and w11,w11,#0xfe','strb w11,[x21,#0x1a1]','ldr x22,[x9,#0x20]'); B('cbz:x22','NEXTO')
# 1) enemies the opening actually put on the map (Enemy 1 / Third 2)
I('mov x23,x19','mov w24,#250')
L('INNER'); I('ldr x12,[x23,#0x1b8]'); B('cbz:x12','NEXTI'); I('ldrb w12,[x12,#0x10]','sub w12,w12,#1','cmp w12,#1'); B('b.hi','NEXTI')
I('ldr x12,[x23,#0x188]'); B('cbz:x12','NEXTI'); I('ldr x12,[x12,#0x20]'); B('cbz:x12','NEXTI')
B('bl','STREQ'); B('cbnz:w16','MATCH')
L('NEXTI'); I('add x23,x23,#0x8b0','subs w24,w24,#1'); B('b.ne','INNER')
# 2) the few groups a script always spawns later in the battle (allow-list by group-name hash)
P.append(('ADRP',25,0x220a000)); I('ldr x25,[x25,#0x268]')
L('NODE'); B('cbz:x25','NEXTO'); I('ldr x17,[x25,#0x10]'); B('bl','ALLOWED'); B('cbz:w16','NEXTNODE'); I('ldp x26,x27,[x25,#0x18]')
L('ROW'); I('cmp x26,x27'); B('b.hs','NEXTNODE'); I('ldr x12,[x26],#8'); B('cbz:x12','ROW')
I('ldrb w13,[x12,#0x30]','sub w13,w13,#1','cmp w13,#1'); B('b.hi','ROW')
I('ldr x12,[x12,#0x28]'); B('cbz:x12','ROW'); I('ldr x12,[x12,#0x20]'); B('cbz:x12','ROW')
B('bl','STREQ'); B('cbnz:w16','MATCH'); B('b','ROW')
L('NEXTNODE'); I('ldr x25,[x25]'); B('b','NODE')
L('MATCH'); I('ldrb w11,[x21,#0x1a1]','orr w11,w11,#1','strb w11,[x21,#0x1a1]','ldr x12,[x21,#0x1b8]','ldrb w12,[x12,#0x10]'); B('cbnz:w12','NEXTO')
I('ldrb w11,[x21,#0x1a0]','tst w11,#0x80'); B('b.ne','NEXTO')
I('mov w8,#4','strb w8,[sp,#0x58]','add x1,sp,#0x58','mov x0,x21','mov w2,wzr','mov w3,wzr'); B('bl',TRANSFER)
I('ldrsb w1,[x21,#0x248]','ldrsb w2,[x21,#0x249]','mov x0,x21'); B('bl',REPOS)
L('NEXTO'); I('add x21,x21,#0x8b0','subs w20,w20,#1'); B('b.ne','OUTER')
L('DONE'); I('ldp x19,x20,[sp,#0x10]','ldp x21,x22,[sp,#0x20]','ldp x23,x24,[sp,#0x30]','ldp x25,x26,[sp,#0x40]','ldr x27,[sp,#0x50]','ldp x29,x30,[sp],#0x60','ret')
L('STREQ'); I('cmp x12,x22'); B('b.eq','SEQ'); I('mov x13,x22')
L('SLOOP'); I('ldrb w14,[x12],#1','ldrb w15,[x13],#1','cmp w14,w15'); B('b.ne','SNE'); B('cbnz:w14','SLOOP')
L('SEQ'); I('mov w16,#1','ret')
L('SNE'); I('mov w16,#0','ret')
L('ALLOWED')
I('movz x15,#24499','movk x15,#45623,lsl #16','movk x15,#51805,lsl #32','movk x15,#22732,lsl #48','cmp x17,x15'); B('b.eq','AYES')
I('movz x15,#16247','movk x15,#48469,lsl #16','movk x15,#19283,lsl #32','movk x15,#39894,lsl #48','cmp x17,x15'); B('b.eq','AYES')
I('movz x15,#8589','movk x15,#3802,lsl #16','movk x15,#22427,lsl #32','movk x15,#4339,lsl #48','cmp x17,x15'); B('b.eq','AYES')
I('movz x15,#19946','movk x15,#39268,lsl #16','movk x15,#43611,lsl #32','movk x15,#3240,lsl #48','cmp x17,x15'); B('b.eq','AYES')
I('movz x15,#45809','movk x15,#602,lsl #16','movk x15,#56718,lsl #32','movk x15,#42037,lsl #48','cmp x17,x15'); B('b.eq','AYES')
I('mov w16,#0','ret')
L('AYES'); I('mov w16,#1','ret')
# battle result screen (ProcMapSeqResult start, 0x8CC420): clear NeverSortie on every unit again
SITE2=0x8cc420; assert struct.unpack_from('<I',mem,SITE2)[0]==0xD503237F
L('STUB2'); P.append(('ADRP',9,0x220a000)); I('ldr x9,[x9,#0x350]'); B('cbz:x9','CEND'); I('ldr x9,[x9,#0x38]'); B('cbz:x9','CEND'); I('mov w10,#250')
L('CLOOP'); I('ldr x12,[x9,#0x188]'); B('cbz:x12','CNEXT'); I('ldrb w11,[x9,#0x1a1]','and w11,w11,#0xfe','strb w11,[x9,#0x1a1]')
L('CNEXT'); I('add x9,x9,#0x8b0','subs w10,w10,#1'); B('b.ne','CLOOP')
L('CEND'); I('pacibsp'); B('b',SITE2+4)
# ---- free 7+ word gaps not used by any patch folder, close together (cbz/b.cond reach +-1MB)
used=set()
for p in [q for q in glob.glob('/home/claude/out143/04007EF01F8AE000/*/exefs/*.ips') if 'Enemy Copies' not in q]:
    d=open(p,'rb').read(); i=5
    while d[i:i+4]!=b'EEOF':
        a,n=struct.unpack('>IH',d[i:i+6]); i+=6; used|=set(range(a-0x100,a-0x100+n)); i+=n
w=np.frombuffer(bytes(mem[:27546352]),dtype='<u4'); z=(w==0).astype(np.int8)
dd=np.diff(np.concatenate([[0],z,[0]])); s=np.nonzero(dd==1)[0]; e=np.nonzero(dd==-1)[0]
G=[]
for a,b_ in zip(s,e):
    a=int(a)*4; l=int(b_)-int(a//4) if False else int(b_)-int(a)//4
    if l<7 or not (0x6c0000<a<0x7c0000): continue
    if any(x in used for x in range(a,a+l*4)): continue
    prev=next(md.disasm(bytes(mem[a-4:a]),a-4),None)
    if prev is None or prev.mnemonic not in ('ret','retab','b','br'): continue
    G.append(a)
n_ins=sum(1 for x in P if x[0]!='L')
need=-(-n_ins//6)+1
G=G[:need+2]; assert len(G)>=need, len(G)
print('gaps',[hex(g) for g in G[:need]], 'span',hex(G[need-1]-G[0]))
# ---- layout: 6 instructions per gap, slot 7 = b next gap
addr={}; place=[]; gi=0; k=0
for x in P:
    if x[0]=='L': addr[x[1]]=G[gi]+4*k if k<6 else G[gi+1]; continue
    if k==6: place.append((G[gi]+24,('B','b',G[gi+1]))); gi+=1; k=0
    if x[0]=='L': continue
    place.append((G[gi]+4*k,x)); k+=1
# labels defined right at a gap boundary point to the next gap's first slot (handled above)
texts=[x[1] for a,x in place if x[0]=='I']; enc=iter(asm_many(texts))
code={}
CC={'eq':0,'ne':1,'hi':8,'lo':3,'hs':2}
for a,x in place:
    if x[0]=='I': code[a]=next(enc)
    elif x[0]=='ADRP':
        rd,page=x[1],x[2]; imm=((page>>12)-(a>>12))&0x1fffff; code[a]=0x90000000|((imm&3)<<29)|((imm>>2)<<5)|rd
    else:
        k_,t=x[1],x[2]; t=addr[t] if isinstance(t,str) else t; off=t-a
        if k_ in ('b','bl'): code[a]=((0x94 if k_=='bl' else 0x14)<<24)|((off>>2)&0x3ffffff)
        elif k_.startswith('b.'): assert -(1<<20)<=off<(1<<20); code[a]=0x54000000|(((off>>2)&0x7ffff)<<5)|CC[k_[2:]]
        else:
            op,r=k_.split(':'); sf=r[0]=='x'; rt=int(r[1:]); assert -(1<<20)<=off<(1<<20)
            base={'cbz':0x34000000,'cbnz':0x35000000}[op]|(0x80000000 if sf else 0)
            code[a]=base|(((off>>2)&0x7ffff)<<5)|rt
for a in code: assert struct.unpack_from('<I',mem,a)[0]==0,hex(a)
code[SITE]=(0x14<<24)|(((addr['STUB']-SITE)>>2)&0x3ffffff)
code[SITE2]=(0x14<<24)|(((addr['STUB2']-SITE2)>>2)&0x3ffffff)
for a in sorted(code):
    ins=next(md.disasm(struct.pack('<I',code[a]),a)); print('%08x  %s %s'%(a,ins.mnemonic,ins.op_str))
json.dump(sorted(code.items()),open('block_enemy_dupes_recs.json','w'))
print(len(code),'records')
