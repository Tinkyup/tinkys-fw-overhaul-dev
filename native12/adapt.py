"""1.2 replacements where vanilla changed the underlying operation."""
from common import *

def sites(x,y):
    moves={
        0xb9300c:0xb99400,
        0x16af5e4:0x16cdc84,0x897f40:0x897ee0,
        0x959898:0x95a03c,0x9598ac:0x95a050,0x18e05e8:0x190f308,
        0x6e0ae0:0x6e0bc0,0x6e0aec:0x6e0bc8,0x6e0af4:0x6e0bd0,
        0x18dda58:0x190c738,0x18dda68:0x190c74c,0x18dda74:0x190c758,
        0x18ddb20:0x190c804,0x18ddc5c:0x190c940,0x18ddc68:0x190c94c,
        0x18dddf8:0x190cad4,0x18dde00:0x190cadc,0x18dde08:0x190cae8,
        0x1a33960:0x1a63840,0x79ab1c:0x79b29c,0x7ec5ac:0x7ece78,
        0x18e05e4:0x190f304,0x959894:0x95a038,0x9598a8:0x95a04c,
    }
    for p,q in moves.items():assert x[p//4]==y[q//4],hex(p)
    # Native kind 32 is Change Figure. New stock bound 33, stride 40.
    for p,delta in [(0x9ecf14,1),(0x9ecf94,1),(0x9ed33c,1),(0x9ed344,1),
                    (0x9ed35c,40),(0x9ed364,40),(0x9ed3e4,1),(0x9ed3ec,1),
                    (0x9ed404,40),(0x9ed40c,40),(0x9ed4d0,40)]:
        q=p+0x19e0
        assert int(y[q//4])-int(x[p//4])==delta<<(5 if p in (0x9ed344,0x9ed3ec) else 10)
        moves[p]=q
    for p,q in [(0x17e6ec8,0x1807bd0),(0x17e6f18,0x1807c18)]:
        assert int(y[q//4])==0x94000000|(((0x827920-q)//4)&0x3ffffff)
        moves[p]=q
    assert y[0x18bb7d8//4]==0x9100135a and y[0x18bb7dc//4]==0xeb15035f
    assert y[0xb99404//4]==0x94000000|(((0x5f1f0-0xb99404)//4)&0x3ffffff)
    moves[0xb93010]=0xb99404
    moves[0x9ed4a8]=0x9eee88
    moves.update({0x163c85c:0x165a31c,0x163c860:0x165a320,0x163ca48:0x165a508,
                  0x163ff2c:0x165da0c,0x163ff30:0x165da10,0x16445bc:0x16620fc,
                  0x16e9e64:0x1708888,0x15f3b68:0x160fa88,
                  0x79ab00:0x79b280,0x79ab0c:0x79b28c,0x79ab20:0x79b2a0})
    for p,q in zip([0x15f3c68,0x15f3cc8,0x15f3d38,0x15f3da4,0x15f3e10,0x15f3e7c],
                   [0x160fb2c,0x160fb8c,0x160fbfc,0x160fc68,0x160fcd4,0x160fd40]):
        assert int(y[q//4])==0x94000000|(((0x1611520-q)//4)&0x3ffffff)
        moves[p]=q
    for p,q in [(0x6d7654,0x6d7638),(0x6d7670,0x6d7654),(0x6d7a80,0x6d7aa0),
                (0x6e0dc4,0x6e0ea4),(0x7484f0,0x748890),(0x7b9610,0x7b9b10),
                (0x80513c,0x8051dc),(0x805148,0x8051e8),(0xcc7c10,0xcce140),
                (0x165204c,0x166fafc),(0x16e9540,0x1707fa0),(0x16e9548,0x1707fa8),
                (0x1a33754,0x1a63624),(0x1a33970,0x1a63850)]:
        assert x[p//4]==y[q//4]
        moves[p]=q
    moves.update({0xf8960c:0xf90c6c,0xf8961c:0xf90cc4,0xf896a8:0xf90d50,
                  0x14c6820:0x14d3604,0x7ec5b0:0x7ece7c})
    # Repeated destructor sequences aligned to the previous field number.
    # Follow Job02 and Person00 to their new slots, including the clear.
    for p,q in [(0x163bd14,0x16597d4),(0x163bd74,0x1659834)]:
        for off in (0,4):
            assert int(y[(q+off)//4])==int(x[(p+off)//4])+(4<<10)
        moves[p]=q
    return moves

def redundant_growth(raw,y,branch,edge):
    # The former second growth loop now calls the primary growth routine.
    assert branch(int(y[0x6d7130//4]),0x6d7130)==0x6d77a0
    assert y[0x6d77cc//4]==0x79443929
    pending=[0x6d6eb0]
    visited=set()
    while pending:
        p=pending.pop()
        if p==0x6d6ec0 or p in visited:continue
        visited.add(p)
        assert len(visited)<80
        w=int.from_bytes(raw[p],'little')
        if edge(w) and w>>26!=0x25:pending.append(branch(w,p))
        if w>>26!=5:pending.append(p+4)
    for p,d in raw.items():
        w=int.from_bytes(d,'little')
        if p not in visited and len(d)==4 and edge(w):assert branch(w,p) not in visited
    return visited

def operands(data,alloc,x,y):
    from pages import page
    result={}
    # In 1.2 the growth routine carries Unit* in x28. x19 is a
    # temporary buffer, including during world-map roster generation.
    assert y[0x6d6e98//4]==0xaa0003fc
    for p in (0x1114d10,0x11165ac):
        assert data[p]==0xf940c660
        result[p]=0xf940c780  # ldr x0,[x28,#0x188]
    # Slot4 hangs off Job02+0x48. Old Job02 now aliases Person00 and
    # corrupts L_Person01 while leaving the real fourth pointer uninitialized.
    assert y[0x16597d4//4]==0xf942aa60 and y[0x165a4e4//4]==0xf942ab20
    for p in (0x75cce4,0x766f14,0x767774,0x7893a4):
        w=data[p]
        assert w&0xfffffc00==0xf9429800
        result[p]=w+(4<<10)
    # The 1.2 status page shifted its unit and personal slots by 32 bytes.
    for p in [0x76776c,0xd3c014,0xd3c52c,0xd655ac,0x1502724,0x150f3a8,0x15140f8,0x1515ae4]:
        w=data[p]
        assert w&0xffc00000==0xf9400000 and ((w>>10)&4095)*8 in (0x428,0x510,0x520)
        result[p]=w+(4<<10)
    assert result[0xd655ac]==y[0x165da0c//4] and result[0x76776c]==y[0x16620fc//4]
    # Reproduce the displaced ADRP with the new native page and the same register.
    for p,q in {0x657608:0x763db4,0x7674f0:0x165a508,0x7b6998:0x1665a08,
                0x83ae34:0x1499a48,0x1514df4:0x165a31c,0x151c214:0x16659cc,
                0x18bfb74:0x12f0640,0x197c018:0x1992ba0}.items():
        new=int(y[q//4])
        assert new&0x9f00001f==data[p]&0x9f00001f
        result[p]=adrp(alloc[p],data[p],page(q,new))
    for p in alloc:
        w=data[p]
        if w&0x9f000000!=0x90000000:continue
        if page(p,w)==0x22b3000:result[p]=adrp(alloc[p],w,0x22f4000)
        if p in (0x1576c70,0x18228b8,0x184ebe8):result[p]=adrp(alloc[p],w,0x224a000)
        if p==0x1874854:result[p]=adrp(alloc[p],w,0x2259000)
    # The unit pool pointer moved from 0x220a350 to 0x224a358. Its page is set
    # above and the low half is in a separate load.
    assert data[0x1577d44]==0xf941a929
    result[0x1577d44]=0xf941ad29 # ldr x9,[x9,#0x358]
    assert data[0x1823b0c]==0xf941a929
    result[0x1823b0c]=0xf941ad29
    assert data[0x184ebf4]==0xf941a929
    result[0x184ebf4]=0xf941ad29
    # Second load from the page at 0xf7f428. pages.py converts one per page.
    assert data[0xf7f438]==0x9125a108
    result[0xf7f438]=0x912e6108 # add x8,x8,#0xb98
    # Displaced load replayed in the aura hook. Its page comes from the game.
    assert data[0x31822c]==0x91259294 and y[0x10af984//4]==0x91289e94
    result[0x31822c]=0x91289e94 # add x20,x20,#0xa27
    # Army match, monsters: 80% to 90% of the deployed army's average (owner, 2026-12-23). The
    # source ZIP may hold the older word.
    assert data[0xf3f774] in (0x52800a09,0x52800b49)
    result[0xf3f774]=0x52800b49 # mov w9,#90
    # The selected row field of the menu moved from +0x150 to +0x170.
    assert data[0x1966db8]==0xf940a908 and y[0x199368c//4]==0xf940b908
    result[0x1966db8]=0xf940b908 # ldr x8,[x8,#0x170]
    return result

def adrp(pc,op,dest):
    from pages import page
    delta=(dest>>12)-(pc>>12)
    word=(op&0x9f00001f)|((delta&3)<<29)|(((delta>>2)&0x7ffff)<<5)
    assert page(pc,word)==dest
    return word

def cost(rs,y,alloc,branch):
    # 1.2 charges through 0x912590, which applies modifiers first. Test the six
    # mod owners once. A match uses the native half-price exit. A miss replays
    # the displaced load before the game's own discount check.
    assert y[0x91260c//4]==0xf9401e88 and y[0x9126b4//4]==0x13017d13
    unused={0x917bd0,0x918a9c,0x918adc,0x188fc7c,0x188fd3c,0x1491538}
    for r in rs:
        p=int(r['Old'],16)
        if 0x301cf0<=p<0x304ff0 and p in alloc:unused.add(p)
    def jump(p,q,w=0x14000000):return branch(w,p,q)
    words={
        0x91260c:jump(0x91260c,alloc[0x301cf0]),
        alloc[0x301cf0]:jump(alloc[0x301cf0],alloc[0x3026f4],0x94000000),
        alloc[0x301cf4]:0x6b13001f, # cmp w0,w19
        alloc[0x301cf8]:jump(alloc[0x301cf8],alloc[0x301fa4],0x54000001),
        alloc[0x301cfc]:jump(alloc[0x301cfc],alloc[0x301fa8]),
        alloc[0x301fa4]:jump(alloc[0x301fa4],0x9126b0),
        alloc[0x301fa8]:int(y[0x91260c//4]),
        alloc[0x301fac]:jump(alloc[0x301fac],0x912610),
        alloc[0x3026f4]:0xa9bc7bfd, # stp x29,x30,[sp,#-64]!
        alloc[0x3026f8]:0xa90153f3,
        alloc[0x3026fc]:jump(alloc[0x3026fc],alloc[0x30280c]),
        alloc[0x30280c]:0xaa1403e8, # mov x8,x20
        alloc[0x302810]:0x2a1303f4, # mov w20,w19
        alloc[0x302814]:0xaa0803f3, # mov x19,x8
        alloc[0x302818]:jump(alloc[0x302818],alloc[0x304ff0]),
        alloc[0x3009f4]:0x91026100, # add x0,x8,#0x98
    }
    assert None not in words.values()
    return unused|{0x3009f4},words
