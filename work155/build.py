import sys,os,struct,json,zstandard
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/work155')
import msbtx
from lines import KEYS,L,SPEAKER,LOOKS
from atr import atr
PV=['None', 'Greeting1', 'Greeting2', 'AfternoonGreeting1', 'AfternoonGreeting2', 'NightGreeting1', 'NightGreeting2', 'Calling1', 'Calling2', 'Calling3', 'CallingSavior', 'Delight', 'Angry', 'Furious', 'Sorrow', 'Surprise', 'Laughter', 'Thought1', 'Thought2', 'Praise', 'Gratitude', 'GreatGratitude', 'Resolve', 'Despair', 'Shock', 'Amaze', 'Bewilderment', 'Contempt', 'Positive', 'Negative', 'Please', 'BringTopics', 'CompileTopics', 'ChangeTopics', 'StartTopics', 'EndTopics', 'Suggestion', 'Reply', 'Yes', 'No', 'Apathy']
SP=json.load(open('/home/claude/work155/speakers.json',encoding='utf8'))
PVU=json.load(open('/home/claude/work155/partvoice.json',encoding='utf8'))
for i,lines in L.items():  # sanity: expression / voice used elsewhere for this speaker
    s=SPEAKER[i]
    for ln in lines:
        if ln is None: continue
        assert ln[2] in SP[s], (i,ln[2]); assert ln[3] in PVU[s], (i,ln[3])
C=zstandard.ZstdCompressor(level=19)
for li,lang in ((0,'USen'),(1,'CNzh')):
    m,_=msbtx.load(f'/home/claude/msg_in/usen/{lang}/Levelup.msbt.zst')
    tail=bytearray(m.atr_tail)
    def sptr(s):
        b=s.encode()+b'\x00'
        k=tail.find(b'\x00'+b)
        if k>=0: k+=1
        else: k=len(tail); tail.extend(b)
        return m._ob+k
    def setattr_(lab,speaker,expr,pv,looks=None):
        r=m.atr_recs[m.labels[lab]]
        if looks: struct.pack_into('<I',r,16,sptr(looks[0])); struct.pack_into('<I',r,20,sptr(looks[1]))
        struct.pack_into('<I',r,12,sptr(speaker)); struct.pack_into('<I',r,24,sptr(expr))
        r[53]=PV.index(pv); r[69]=1; m.aocm[m.labels[lab]]=255
    txt=lambda l:m.texts[m.labels[l]].split(b'\x00')[0]
    added=filled=0
    for i,lines in L.items():
        for d in '01':
            for k,ln in zip(KEYS,lines):
                lab=k.format(i+d); like=k.format('Led0'); src=k.format(i+'0')
                if ln is None:
                    if lab not in m.labels: m.add(lab,txt(src)+b'\x00',src); added+=1
                    continue
                b=ln[li].encode()+b'\x00'
                if lab in m.labels:
                    if d=='0' and not txt(lab): m.texts[m.labels[lab]]=b; filled+=1
                    elif d=='1' and not txt(lab): m.texts[m.labels[lab]]=b
                else: m.add(lab,b,like); added+=1
                setattr_(lab,SPEAKER[i],ln[2],ln[3],LOOKS.get(i))
    m.atr_tail=bytes(tail)
    os.makedirs(f'out/{lang}',exist_ok=True)
    open(f'out/{lang}/Levelup.msbt.zst','wb').write(C.compress(m.encode()))
    m2,_=msbtx.load(f'out/{lang}/Levelup.msbt.zst')
    bad=[l for l in m.labels if m2.texts[m2.labels[l]]!=m.texts[m.labels[l]]]
    t2=lambda l:m2.texts[m2.labels[l]].split(b'\x00')[0].decode()
    chk=[(l,t2(l),atr(m2,l)[3],atr(m2,l)[4],atr(m2,l)[5],atr(m2,l)[6],PV[m2.atr_recs[m2.labels[l]][53]]) for l in ('MID_LevelUp_Fot0_00','MID_LevelUp_Max_Aur0_00','MID_LevelUp_Aur0_00','MID_LevelUp_Led0_00','MID_Skill_LevelUp_Max_Mna1_00','MID_LevelUp_Mna0_00')]
    # untouched vanilla labels keep identical attributes
    v,_=msbtx.load(f'/home/claude/msg_in/usen/{lang}/Levelup.msbt.zst')
    vbad=[l for l in v.labels if not any(x in l for x in L) and atr(v,l)!=atr(m2,l)]
    print(lang,'added',added,'filled',filled,'mismatch',len(bad),'vanilla attr changed',len(vbad)); [print('  ',c) for c in chk]
