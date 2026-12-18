"""131072 UnitSubMenu extension for the Inventory caller only."""
def install(entry,L,lines,address):
 c=entry(0x17e2328,'and w7,w20,#1','invcaller')+lines('and w7,w20,#1;orr w7,w7,#0x100;b @0x17e232c')
 c+=entry(0x17e60b4,'mov w1,#0x4f0','invsize')+lines('mov w1,#0x500;b @0x17e60b8')
 c+=entry(0x17e6234,'strb w8,[x19,#0x4e2]','invinit')+lines('strb w8,[x19,#0x4e2];ubfx w8,w23,#8,#1;str x8,[x19,#0x4f0];str xzr,[x19,#0x4f8];b @0x17e6238')
 # Mark only the extra Arts-shaped menu item. Preserve normal Arts.
 c+=entry(0x17e6e1c,'strb wzr,[x0,#0x98]','artsinit')+lines('strh wzr,[x0,#0x98];b @0x17e6e20')
 c+=entry(0x17e6f3c,'strb wzr,[x19,#0x4e2]','appendlook')+lines('strb wzr,[x19,#0x4e2];ldrb w8,[x19,#0x4f0];cbz w8,{noadd};ldrb w8,[x19,#0x4e1];cbnz w8,{noadd};ldr x8,[x19,#0x470];ldr x8,[x8,#0x188];cbz x8,{noadd};ldr x8,[x8,#0x18];ldr x8,[x8,#0x570];cbz x8,{noadd};adrp x8,0x2169000;ldr x8,[x8,#0xfa8];ldr x0,[x8];mov w1,#0xa0;mov w2,#0x10;mov w3,wzr;bl @0x652310;cbz x0,{noadd};mov x1,x0;adrp x8,0x2113000;add x8,x8,#0x288;stp x8,xzr,[x0];strh wzr,[x0,#0x10];str wzr,[x0,#0x28];stp xzr,xzr,[x0,#0x30];stp xzr,xzr,[x0,#0x40];mov w8,#0x101;strh w8,[x0,#0x50];strb w8,[x0,#0x52];str xzr,[x0,#0x80];ldr x9,[x19,#0x470];str x9,[x0,#0x90];mov w8,#0x5a00;strh w8,[x0,#0x98];mov x0,x19;bl @0x1714cc0')+[L('noadd'),'b @0x17e6f40']
 for site,original,k,action in [
  (0x17e7930,'adrp x0,0x1b26000','name',address('MID_KeyHelp_Costume').replace('x1,','x0,').replace('x1,#','x0,#')+';ret'),
  (0x17e7ab4,'ldr x19,[x0,#0x90]','enable','mov w8,#1;b @0x17e7b48'),
  (0x17e7954,'ldr x8,[x0]','press','ldr x0,[x0,#8];mov w1,wzr;bl {select};mov w0,#0xd;b @0x17e7a88')]:
  c+=entry(site,original,'inv'+k)+lines('ldrb w8,[x0,#0x99];cmp w8,#0x5a;b.eq {look'+k+'}')+[original,f'b @{site+4:#x}',L('look'+k)]+lines(action)
 return c
