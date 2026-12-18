"""Agarthan primary glow after the optional Cavalier setter, before Mat_Acc."""
def install(entry,L,lines,mov64):
 c=entry(0x10a73e4,'add x20,x20,#0x964','agar')
 # Same appearance string as divine_glow. Only CD_192/193 body paths.
 c+=lines('ldrb w8,[x21,#0xb8];tst w8,#1;b.ne {aglong};lsr w10,w8,#1;add x11,x21,#0xb9;b {agname}')
 c+=[L('aglong'),'ldp x10,x11,[x21,#0xc0]',L('agname')]+lines('cmp x10,#6;b.lo {agout};add x12,x11,x10;mov x13,x12')
 c+=[L('agslash')]+lines('cmp x13,x11;b.eq {agid};ldurb w9,[x13,#-1];cmp w9,#47;b.eq {agid};sub x13,x13,#1;b {agslash}')
 c+=[L('agid')]+lines('sub x12,x12,x13;cmp x12,#6;b.lo {agout};ldr w8,[x13]')+mov64(9,int.from_bytes(b'CD_1','little'))
 c+=lines('cmp w8,w9;b.ne {agout};ldrh w8,[x13,#4];and w8,w8,#0xfffffeff;mov w9,#0x3239;cmp w8,w9;b.ne {agout}')
 c+=lines('stp x29,x30,[sp,#-0x50]!;stp x22,x23,[sp,#16];str x24,[sp,#32];stp d8,d9,[sp,#40];stp d10,d11,[sp,#56];ldr x8,[x19,#0xf0];ldr x8,[x8,#0x18];ldp x22,x23,[x8,#0x138]')
 c+=[L('agmat')]+lines('cmp x22,x23;b.eq {agdone};ldr x24,[x22];add x22,x22,#16;cbz x24,{agmat};ldrb w8,[x24,#0x178];tst w8,#1;b.ne {agheap};lsr w10,w8,#1;add x11,x24,#0x179;b {agcheck}')
 c+=[L('agheap'),'ldp x10,x11,[x24,#0x180]',L('agcheck')]+lines('cmp x10,#9;b.ne {agmat};ldr x8,[x11]')+mov64(9,int.from_bytes(b'Mat_Dres','little'))
 c+=lines('cmp x8,x9;b.ne {agmat};ldrb w8,[x11,#8];cmp w8,#115;b.ne {agmat};adrp x8,0x216c000;ldr x8,[x8,#0xa70];ldr s11,[x8]')
 for j in range(3):
  c+=lines(f'ldrb w8,[x21,#{56+j}];ucvtf s0,w8;movz w9,#0x437f,lsl #16;fmov s1,w9;fdiv s0,s0,s1;fmov s1,s11;bl @0x1a428b0;fmov s{8+j},s0')
 c+=lines('fmaxnm s0,s8,s9;fmaxnm s0,s0,s10;fcmp s0,#0.0;b.le {agblack};fdiv s8,s8,s0;fdiv s9,s9,s0;fdiv s10,s10,s0')
 c+=[L('agblack')]+lines('fmov s0,s8;mov v0.s[1],v9.s[0];mov v0.s[2],v10.s[0];fmov s1,#1.0;mov v0.s[3],v1.s[0];ldr x8,[x24];ldr x8,[x8,#0x40];mov x0,x24;adrp x1,0x1b14000;add x1,x1,#0xdd1;mov w2,#13;blr x8')
 c+=[L('agdone')]+lines('ldp d10,d11,[sp,#56];ldp d8,d9,[sp,#40];ldr x24,[sp,#32];ldp x22,x23,[sp,#16];ldp x29,x30,[sp],#0x50')
 return c+[L('agout'),'add x20,x20,#0x964','b @0x10a73e8']
