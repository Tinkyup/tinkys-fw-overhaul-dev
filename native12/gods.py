"""Let gods earn experience in 1.2 as they did in 131072.

1.2 added a test to every experience path. A unit whose Person field 身分
(+0x34) is 3 counts as a guest, so it earns nothing and its share goes to the
party. The mod recruits gods as normal units. The field only holds 0 to 3, so
comparing it with 255 turns the test off. Real guests are still excluded by
SID_ゲスト, which is a separate test right after this one.

Do not change 身分 instead. The game also takes the God label from it.
"""
GROUPS={
    # Classify the unit, then apply the result. The two must change together.
    'battle and action EXP':(0x8cdef8,0x8cddb8),
    'command battle EXP':(0xdc1730,0x102aa04,0x102ac44,0x102b5a4),
    'miasma and world map EXP':(0x14f5794,0x157c1fc,0x1515e80),
    'class mastery and skill EXP items':(0x96d0c4,0x6eb10c),
    # Hidden level, EXP and mastery panels, and the guest gauge style.
    'EXP and mastery display':(0x165c9e4,0x165f124,0x165f1a0,0x17e1a98,0x1900990,
                               0x15bf304,0x18887b4,0x15e2548,0x15fadb0,0x15fb9a0,
                               0x15fc414,0x15fdfa0,0x17e890c,0x14987a8),
}
SITES=[a for group in GROUPS.values() for a in group]

def words(y):
    result={}
    for a in SITES:
        w=int(y[a//4])
        r=(w>>5)&31
        assert w==0x7100001f|3<<10|r<<5 # cmp wR,#3
        # The value must be the rank, with 0 for a unit without a person.
        prev,load=int(y[a//4-1]),int(y[a//4-3])
        assert prev&0xffe0fc1f==0x1a800000|r and load&0xfffffc00==0x3940d000,hex(a)
        assert (prev>>5)&31==load&31,hex(a)
        result[a]=w|255<<10
    return result
