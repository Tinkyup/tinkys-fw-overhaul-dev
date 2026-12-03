import struct,capstone
mem=bytearray(open('main.mem','rb').read())
d=open('in/main','rb').read(); bid=d[0x40:0x60].hex().upper()
P=[  # (address, old instruction, new instruction, what)
 (0x14927d4,0x7100115F,0x71001D5F,'can-select check: cmp w10,#4 -> #7'),
 (0x1491b60,0x52800082,0x528000E2,'help text number: mov w2,#4 -> #7'),
 (0x1491ce0,0x52800082,0x528000E2,'help text number (2nd path): mov w2,#4 -> #7'),
 (0x1490e98,0x52800082,0x528000E2,'selected count display: mov w2,#4 -> #7'),
 (0x188f37c,0x7a44bb20,0x7a47bb20,'battle blessing menu: stop after 4 -> 7 entries'),
 (0x827a44,0x97ffffbf,0x52800020,'mount/battalion route check -> always true'),
 (0x827a9c,0x97ffffa9,0x52800020,'mount/battalion route check -> always true'),
 (0x953bb0,0x97fb4f64,0x52800020,'mount/battalion route check -> always true'),
 (0x9e1318,0x97f9198a,0x52800020,'mount/battalion route check -> always true'),
 (0x15a42fc,0x97ca0d91,0x52800020,'mount/battalion route check -> always true'),
 (0x15a449c,0x97ca0d29,0x52800020,'mount/battalion route check -> always true'),
 (0x15d1a28,0x97c957c6,0x52800020,'mount/battalion route check -> always true'),
 (0x15d1b48,0x97c9577e,0x52800020,'mount/battalion route check -> always true'),
 (0x15d1c6c,0x97c95735,0x52800020,'mount/battalion route check -> always true'),
 (0x15d1d54,0x97c956fb,0x52800020,'mount/battalion route check -> always true'),
 (0x1641a48,0x97c797be,0x52800020,'mount/battalion route check -> always true'),
 (0x1702228,0x97c495c6,0x52800020,'mount/battalion route check -> always true'),
 (0x17e16b0,0x97c118a4,0x52800020,'mount/battalion route check -> always true'),
 (0x17e677c,0x97c10471,0x52800020,'mount/battalion route check -> always true'),
 (0x17e67bc,0x97c10461,0x52800020,'mount/battalion route check -> always true'),
 (0x17e6ec8,0x97c1029e,0x52800020,'mount/battalion route check -> always true'),
 (0x17e6f18,0x97c1028a,0x52800020,'mount/battalion route check -> always true'),
 (0x19d1edc,0x97b95699,0x52800020,'mount/battalion route check -> always true'),
 (0x6e0ae0,0x528ccce8,0x52800008,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x6e0aec,0x72acccc8,0x72a80008,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x6e0af4,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x6ff364,0x528ccce8,0x52800008,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x6ff36c,0x72acccc8,0x72a80008,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x6ff374,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x6ff6a8,0x528ccce8,0x52800008,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x6ff6b0,0x72acccc8,0x72a80008,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x6ff6b8,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x17c190c,0x528cccf8,0x52800018,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x17c1920,0x72acccd8,0x72a80018,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x17c192c,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x17c195c,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x17c61c4,0x528cccf6,0x52800016,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x17c61d8,0x72acccd6,0x72a80016,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x17c61e0,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x17c6208,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18c2ee8,0x528cccf9,0x52800019,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x18c2efc,0x72acccd9,0x72a80019,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x18c2f08,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18c2f38,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18dd9e4,0x528ccce8,0x52800008,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x18dd9f8,0x72acccc8,0x72a80008,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x18dda04,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18dda58,0x528cccf7,0x52800017,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x18dda68,0x72acccd7,0x72a80017,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x18dda74,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddaa4,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddb20,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddb50,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddc4c,0x528cccf7,0x52800017,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x18ddc5c,0x72acccd7,0x72a80017,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x18ddc68,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddc98,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddcf4,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddd24,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18ddd70,0x528cccf7,0x52800017,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x18ddd80,0x72acccd7,0x72a80017,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x18ddd8c,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18dddbc,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
 (0x18dddf8,0x528ccce8,0x52800008,'Bld: Str/5 -> Str/4 (magic low half 0x6667 -> 0)'),
 (0x18dde00,0x72acccc8,0x72a80008,'Bld: Str/5 -> Str/4 (magic high half 0x6666 -> 0x4000)'),
 (0x18dde08,0x9361fd08,0x9360fd08,'Bld: Str/5 -> Str/4 (asr #33 -> #32)'),
]
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
ips=bytearray(b'IPS32')
for a,old,new,what in P:
    cur=struct.unpack_from('<I',mem,a)[0]; assert cur==old,(hex(a),hex(cur))
    struct.pack_into('<I',mem,a,new)
    ins=next(md.disasm(bytes(mem[a:a+4]),a))
    print('%08x %-45s -> %s %s'%(a,what,ins.mnemonic,ins.op_str))
    ips+=struct.pack('>IH',a+0x100,4)+struct.pack('<I',new)
ips+=b'EEOF'
name=bid+'.ips'
open('out/'+name,'wb').write(ips); print(name,len(ips))
pch='@nsobid-%s\n@flag offset_shift 0x100\n\n@enabled\n'%bid.rstrip('0')+''.join('%08X %08X\n'%(a,struct.unpack('>I',struct.pack('<I',n))[0]) for a,o,n,w in P)+'@stop\n'
open('out/blessings_7.pchtxt','w').write(pch); print(pch)
