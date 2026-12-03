import sys,struct,zstandard;sys.path.insert(0,'/home/claude')
import msbtx
SPK={'Mna':'マーナ','Cas':'カストール'}
# (balloon, line1, expr1, motion1, line2, expr2, voice clip for line1)  each text = (en, cn)
Q={
'Mna':{
 '02':(("Dagsion has changed.","达格西昂变了。"),("So this is Dagsion now. Rubble where there\nonce was splendor.","这就是如今的达格西昂吗。\n昔日的繁华已成瓦砾。"),'','PoseHandWaistStart',
       ("Still, the people rebuild. I can respect that\nmuch.","不过，人们仍在重建。\n这一点我还是敬佩的。"),'真剣','MID_EV14_055_m01_001'),
 '03':(("Don't stare.","别盯着我看。"),("I'm aware some still remember me as an enemy\ngeneral. Let them whisper.","我知道还有人记得我曾是敌将。\n随他们议论去吧。"),'呆れ2','EmoProudStart',
       ("My bow answers to you now. That should be\nanswer enough.","如今我的弓为你而拉。\n这就足以说明一切了。"),'','MID_EV14_055_m01_014'),
 '04':(("Music softens the ruins.","乐声能抚慰废墟。"),("A street musician played near the market today.\nNot bad, for a mortal.","今天市场附近有个街头乐师在演奏。\n以凡人而言，还不错。"),'喜び同意','EmoTalkActionM1',
       ("Even here, people still make time for music.\nPerhaps there is hope yet.","即便在这里，人们仍会抽空奏乐。\n或许希望还在。"),'喜び否定','MID_EV12_015_m01_005'),
 '05':(("I'm keeping watch.","我在警戒。"),("The dead grow restless. I can feel it, as I once\ncould in the underworld.","亡者愈发躁动。我感觉得到，\n就像当年在冥界时一样。"),'真剣','PoseHandWaistStart',
       ("When the time comes, point me at the target.\nI won't miss.","到时候，告诉我目标在哪。\n我不会失手。"),'企み','MID_EV14_109_m01_029'),
 '06':(("It's nearly over.","快结束了。"),("The final battle draws near. I never imagined\nI'd fight it on this side.","决战将近。\n我从没想过会站在这一边作战。"),'','EmoProudStart',
       ("...I don't regret it. Now go. We both have\npreparations to make.","……我并不后悔。去吧，\n我们都还有准备要做。"),'喜び同意','MID_EV14_056_m01_028'),
},
'Cas':{
 '02':(("Place has seen better days.","这地方今非昔比啊。"),("Dagsion's taken a beating. Reminds me of the\ntowns I marched through as a soldier.","达格西昂被打得够惨。\n让我想起以前当兵时路过的那些城镇。"),'通常','PoseHandWaistStart',
       ("People always rebuild, though. Stubborn lot.\nI like that.","不过人们总会重建。\n一群倔家伙。我喜欢。"),'ニコ','MID_EV11_004_m01_014'),
 '03':(("*cough* I'm fine.","*咳咳* 我没事。"),("Don't give me that look. The cough's an old\nfriend by now.","别那样看我。\n这咳嗽早就是老朋友了。"),'ギュッ閉じ','EmoTalkActionM1',
       ("Long as I can still swing a halberd, I'm not\ngoing anywhere.","只要我还挥得动戟，\n我哪儿也不去。"),'ニコ','MID_EV11_102_m01_015'),
 '04':(("Could use a drink.","真想喝一杯。"),("Found a tavern down in the slums that pours\na decent ale. Don't tell Cai.","在贫民街找到一家酒馆，\n麦酒还算像样。别告诉凯。"),'ニコ','EmoTalkActionM1',
       ("Join me sometime. A commander ought to know\nhow to unwind.","有空一起来。\n当指挥官的也得懂得放松。"),'喜び同意','MID_Skill_LevelUp_Cas0_01'),
 '05':(("Keep your guard up.","保持警惕。"),("Fights are getting nastier. Make sure the young\nones aren't taking stupid risks.","仗越打越凶了。\n看好那些年轻人，别让他们冒傻风险。"),'通常','PoseHandWaistStart',
       ("That goes for you too. Leaders who charge in\nfirst don't last.","你也一样。\n总是冲在最前面的头领活不长。"),'同意','MID_SC11_13_m04_004'),
 '06':(("Almost there.","快到头了。"),("Feels like the end of a long march. Funny,\nI never thought I'd live to see it.","感觉像是长途行军快到终点了。\n说来好笑，我从没想过能撑到这一天。"),'通常','EmoProudStart',
       ("Let's finish this together. Then I'm buying\nthe first round.","一起把这事了结吧。\n然后第一轮酒我请。"),'喜び同意','MID_EV11_008_m01_001'),
}}
FT={'Mna':("A former general of the underworld.","曾经的冥界将领。")}
def add_str(M,s):
    off=M._ob+len(M.atr_tail); M.atr_tail=bytes(M.atr_tail)+s.encode()+b'\x00'; return off
def setf(M,n,val,i=None):
    i=len(M.atr_recs)-1 if i is None else i; struct.pack_into('<I',M.atr_recs[i],M.atr_pos[n],add_str(M,val))
def clear(M,i):
    for n in range(len(M.atr_pos)): setf(M,n,'',i)
C=zstandard.ZstdCompressor(level=19)
for lang,li in (('USen',0),('CNzh',1)):
    src=f'/home/claude/msg_in/usen/{lang}/'; dst=f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/'
    for mm in ('02','03','04','05','06'):
        fn=f'LG_3_M{mm}.msbt.zst'; M,_=msbtx.load(src+fn); n0=len(M.labels)
        T=f'_3_M{mm}_Noc_m01'
        for c,months in Q.items():
            bal,l1,e1,mo1,l2,e2,vox=months[mm]; base=f'_3_M{mm}_{c}_m01'
            M.add('MID_LGA'+base,('<BLN>'+bal[li]+'\x00').encode(),'MID_LGA'+T); clear(M,len(M.atr_recs)-1); setf(M,3,SPK[c])
            M.add('MID_LGV'+base,b'<TH>\x00','MID_LGV'+T); clear(M,len(M.atr_recs)-1)
            M.add('MID_LGV'+base+'_001',(l1[li]+'\x00').encode(),'MID_LGV'+T+'_001'); clear(M,len(M.atr_recs)-1)
            setf(M,3,SPK[c]); setf(M,6,e1); setf(M,7,f'拠点_会話開始(アクセス先, ,　{mo1})'); setf(M,14,vox); setf(M,15,vox)
            M.add('MID_LGV'+base+'_002',(l2[li]+'\x00').encode(),'MID_LGV'+T+'_002'); clear(M,len(M.atr_recs)-1)
            setf(M,3,SPK[c]); setf(M,6,e2)
        open(dst+fn,'wb').write(C.compress(M.encode()))
        A,_=msbtx.load(src+fn); B,_=msbtx.load(dst+fn)
        assert all(bytes(A.texts[A.labels[l]])==bytes(B.texts[B.labels[l]]) for l in A.labels)
        print(lang,fn,n0,'->',len(B.labels))
    fn='System_Facility.msbt.zst'; M,_=msbtx.load(src+fn)
    for c,t in FT.items():
        M.add(f'MID_FT_CharacterHelp_{c}',(t[li]+'\x00').encode(),'MID_FT_CharacterHelp_Cas')
    open(dst+fn,'wb').write(C.compress(M.encode()))
    B,_=msbtx.load(dst+fn); print(lang,fn,bytes(B.texts[B.labels['MID_FT_CharacterHelp_Mna']]).decode())
