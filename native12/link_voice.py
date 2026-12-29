"""Assist (link) lines of Lind and Nomved in command battles, native 1.2 code (owner, 2026-12-28: "Make sure every area a recruitable
character should have is covered (combat, hub life, etc)").

The speaker's line of an assist is the cue Call / Call_Senior and the partner's reply Response / Response_Senior. Lind and Nomved have
neither. p1rec/link_voice_code.py already plays Strategy_Join(_Senior) and Thanks(_Senior) instead for a fixed list of voice codes
(its mode A); both have those cues. The last compare of that list now branches here: CODES go to mode A, everybody else to the compare.
Jurah, Smyrnos and Klapka have recorded Call / Response lines since 1.2 and, with p1rec/unit_gaps_voice.py, the cues for them: OWN no longer
match the list (owner, 2026-12-28: "fix everything except for the first one", the recruit audit)."""
from skirmish_relevel import ins,target
SITES,PLAY=(0xf7f1c8,0xf7fbf8),0xe9f970      # speaker and partner; the call they replaced
CODES=('Lin0','Nom0')
OWN=('Jun0','Smi0','Kra0')
NEVER=0xffff         # no voice code ends in these two bytes
LAST='mov w11, #0x724b'       # "Kr" of Kra0
PURPOSE='assist lines of Lind and Nomved'
def walk(main,a):
    """the straight path of the routine: following `b`, passing conditional branches"""
    while True:
        t=ins(main[a],a);yield a,t
        if t=='ret':return
        a=target(main[a],a) if t.startswith('b #') else a+4
def find(main):
    start,=set(target(main[s],s) for s in SITES);assert all(main[s]>>31 for s in SITES)
    path=list(walk(main,start));at,=[a for a,t in path if t==LAST]
    first=[i for i,(a,t) in enumerate(path) if t=='mov w11, #0x614d'][0]      # "Ma" of Mar0, the first of mode A
    # both halves of a compare can lie in different gaps
    steps=[(a,t) for a,t in path[first:] if not t.startswith('b #')]
    assert [t.split()[0] for a,t in steps[:4]]==['mov','movk','cmp','b.eq'] and steps[2][1]=='cmp w10, w11',steps[:4]
    return start,at,int(steps[3][1].split('#')[1],16)
def own(main,start):
    """{address of the second half of the compare of each OWN code: its word with NEVER instead}"""
    steps=[(a,t) for a,t in walk(main,start) if not t.startswith('b #')];out={}
    for c in OWN:
        lo,hi=(int.from_bytes(c.encode()[i:i+2],'little') for i in (0,2))
        at,=[b for (a,t),(b,v) in zip(steps,steps[1:]) if t==f'mov w11, #{lo:#x}' and v==f'movk w11, #{hi:#x}, lsl #16']
        out[at]=main[at]&~(0xffff<<5)|NEVER<<5;assert ins(out[at],at)==f'movk w11, #{NEVER:#x}, lsl #16'
    return out
def code(at,mode):
    out=[('L','Codes')]
    for c in CODES:
        v=int.from_bytes(c.encode(),'little');out+=[f'movz w11,#{v&0xffff:#x}',f'movk w11,#{v>>16:#x},lsl #16','cmp w10,w11',f'b.eq {{Mode}}']
    return out+[f'movz w11,#0x724b',f'b @{at+4:#x}',('L','Mode'),f'b @{mode:#x}']
def build(gap,main,taken):
    from growth_hooks import assemble
    start,at,mode=find(main);gap.used=lambda:taken
    labels,words=assemble(code(at,mode),gap)
    assert not set(words)&taken
    words[at]=gap.b(at,labels['Codes'],False)
    words|=own(main,start)
    return words,at
def add(composed,reserved,modules,result,extra,path):
    main=modules[path];words,at=build(composed['gapasm'],main,set(reserved)|{a for w in modules.values() for a in w})
    changed={at,*own(main,find(main)[0])}
    for a in changed:
        i,=[i for i,r in enumerate(result) if r[0]==path and r[2]==hex(a) and r[-1]]
        assert result[i][-1]==hex(main[a]) and not result[i][4],result[i]
        result[i]=(*result[i][:-1],hex(words[a]))
    for a,w in words.items():
        main[a]=w
        if a not in changed:extra.append((path,hex(a),hex(w),PURPOSE))
    print('Assist lines: hook',hex(at),len(words),'words')
