"""Lyrah's native 1.2 ability categories and personal display order."""
from common import *
strings=('SID_FW_傀儡糸','SID_FW_傀儡糸＋','SID_FW_P_傀儡糸')
magic='SID_[e]FW_ucls_ライラー'
heal='SID_FW_ucls_ライラー'

def classify(m):
    from registry import index,sheet,values
    offsets=index(m)
    fields=sheet(m,0)[1]['fields']
    assert fields[8][1:3]==('u8',1) and fields[140][1:3]==('b16',2)
    before=dict(values(m,0))
    assert before[heal][30]=="[['SID_ナバテア竜', 'SID_撃破済み']]"
    assert 'FW_job_ドルイド＋ジ・アヴァタール' in before[magic][30]
    for k in (*strings,magic):
        a=offsets[k]+fields[8][-1]
        assert m.data[a] in ((0,11) if k==magic else (1,10))
        m.data[a]=11 if k==magic else 10
    a=offsets[magic]+fields[140][-1]
    assert struct.unpack_from('<H',m.data,a)[0] in (32775,32783)
    struct.pack_into('<H',m.data,a,32783)
    for k,r in values(m,0):
        allowed={8,140} if k==magic else {8} if k in strings else set()
        assert {i for i,(a,b) in enumerate(zip(before[k],r)) if a!=b}<=allowed

def prioritize(composed,reserved,main,result,extra,path):
    from registry import ids,IsFile
    from growth_hooks import assemble
    f=work/(work/'latest.txt').read_text().strip()/'Mods/romfs/GameData/Skill.bin'
    nums=ids(IsFile(f.read_bytes()))
    low,mid,high=[nums[k] for k in strings]
    assert low+2==mid+1==high
    body=nums['SID_神威の肉体']
    display=nums['SID_[e]FW_disp_Lyrah']
    i=next(i for i,r in enumerate(result) if r[1]=='0xd4fd0c')
    site=int(result[i][2],16)
    assert main[site]==0x2a0c03f5
    # Only reorder the two already active personals. Keep full encoded IDs.
    gap=composed['gapasm']
    gap.used=lambda:reserved|set(main)
    code=[('L','Order'),'mov w21,w12','cmp w25,#1','b.hi {Done}',
          'and w0,w12,#0x7fff',f'mov w1,#{body}','cmp w0,w1','b.eq {Start}',
          f'sub w0,w0,#{low}','cmp w0,#2','b.hi {Done}',
          ('L','Start'),'ldr x0,[x19,#0x6f0]',
          'ldr x1,[x19,#0x6f8]','mov w2,wzr','mov w3,wzr','mov w4,wzr',
          f'mov w5,#{display}',f'mov w6,#{body}','mov w7,wzr',
          ('L','Scan'),'cmp x0,x1','b.hs {End}','ldr w8,[x0],#4','and w9,w8,#0x7fff',
          'cmp w9,w5','csel w4,w8,w4,eq','cmp w9,w6','csel w3,w8,w3,eq',
          f'sub w10,w9,#{low}','cmp w10,#2','b.hi {Scan}','cmp w9,w7',
          'csel w2,w8,w2,hi','csel w7,w9,w7,hi','b {Scan}',
          ('L','End'),'cbz w2,{Done}','cbz w3,{Done}','cbz w4,{Done}',
          'cmp w25,#0','csel w21,w2,w3,eq',('L','Done'),f'b @{site+4:#x}']
    labels,words=assemble(code,gap)
    main[site]=gap.b(site,labels['Order'])
    result[i]=(*result[i][:-1],hex(main[site]))
    for a,w in words.items():
        assert a not in main and a not in reserved
        main[a]=w
        extra.append((path,hex(a),hex(w),'Lyrah personal order'))
