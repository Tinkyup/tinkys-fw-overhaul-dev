import sys,struct,json,zstandard;sys.path.insert(0,'/home/claude')
import msbtx
S=json.load(open('/home/claude/p1rec/social_text.json',encoding='utf8'))
KEY={k:v['key'] for k,v in S['meal'].items()}
LIKES={  # m01 hate .. m04 love : (en, cn)
'Fot':[("What manner of dish is this?!","这是什么菜啊？！"),("'Tis passable.","尚可。"),("Ah, this is rather pleasing.","嗯，颇合我意。"),("Splendid! Truly divine!","妙极了！简直神品！")],
'Mar':[("Bah! This is a disgrace.","哼！简直丢人。"),("Acceptable fare.","还算凑合。"),("Hah! Hearty and fine!","哈！够劲，不错！"),("Magnificent! A feast for warriors!","壮哉！战士的盛宴！")],
'Smi':[("Hm. I would rather not.","嗯……恕我拒绝。"),("Edible enough.","勉强能吃。"),("A pleasant composition.","搭配得宜。"),("Exquisite. I approve.","精妙绝伦，我很满意。")],
'Cla':[("Ugh, no thank you!","呃，不用了谢谢！"),("It'll do, I suppose.","嗯，还行吧。"),("Ooh, this is nice!","哦，这个不错！"),("Hehe, I adore this!","嘿嘿，我超喜欢！")],
'Jun':[("Forgive me... I cannot.","请原谅……我实在吃不下。"),("It is adequate.","尚可。"),("How lovely.","真是不错。"),("Wonderful. Truly wonderful.","太好了，真是太好了。")],
'Car':[("Oh dear... Not this.","哎呀……这个就算了。"),("That's fine.","挺好的。"),("Oh, how nice.","哦，真不错。"),("How delightful!","真是令人开心！")],
'Tah':[("Oof. Not for me.","哎哟，我可不行。"),("Not bad at all.","还真不赖。"),("Now that's tasty.","这个好吃。"),("Ah, my favorite!","啊，我最爱的！")],
'Mna':[("You expect me to eat this?","你要我吃这个？"),("Tolerable.","还能忍受。"),("Hm. Not bad at all.","哼，还不错嘛。"),("Oh! This is exquisite!","哦！真是美味！")],
'Ann':[("Ugh. I'd want a refund.","呃，我要退货。"),("Fair value, I suppose.","还算物有所值吧。"),("Oh, that's good!","哦，这个好吃！"),("Now THIS is worth the price!","这才叫物超所值！")],
'Kra':[("This is unacceptable.","这无法接受。"),("Adequate.","尚可。"),("Hm. Quite good.","嗯，相当不错。"),("Excellent. Truly.","极好。真的。")],
'Aur':[("Um... Do I have to?","呃……一定要吃吗？"),("It's all right.","还可以。"),("Oh, this is good!","哦，这个好吃！"),("I love this so much!","我好喜欢这个！")],
'Cas':[("Ugh. Hard pass.","呃。免了。"),("Eh, it'll do.","嗯，凑合吧。"),("Not bad, not bad.","不错，不错。"),("Now that's a meal!","这才叫一顿饭！")],
}
# voiced clips reused from each character's own lines: m01 liked food, m02 so-so, m03 disliked
VOICE={
'Fot':{'m01':['MID_EV30_033_m01_065','MID_EV30_115_m01_035'],'m02':['MID_EV20_008_m01_024','MID_EV30_032_m01_008'],'m03':['MID_EV30_000_m01_025','MID_EV30_035_m01_005']},
'Mar':{'m01':['MID_EV12_060_m01_021']},
'Cla':{'m01':['MID_EV20_028_m01_036','MID_EV30_030_m01_028'],'m02':['MID_EV20_028_m01_019'],'m03':['MID_EV20_028_m01_019']},
'Car':{'m02':['MID_EV14_102_m01_032'],'m03':['MID_EV14_102_m01_032']},
'Tah':{'m01':['MID_Skill_LevelUp_Tah0_00','MID_LevelUp_Tah0_02'],'m02':['MID_LevelUp_Tah0_02'],'m03':['MID_LevelUp_Min_Tah0_00']},
'Mna':{'m01':['MID_EV12_015_m01_005'],'m02':['MID_EV14_055_m01_001'],'m03':['MID_EV14_055_m01_023','MID_EV14_055_m01_001']},
'Ann':{'m01':['MID_EV12_021_m01_007'],'m03':['MID_SCXX_08_03_m01_031']},
'Kra':{'m01':['MID_Skill_LevelUp_Kra0_00']},
'Aur':{'m01':['MID_EV11_059_m01_014'],'m02':['MID_EV11_058_m01_007'],'m03':['MID_EV11_052_m01_018']},
'Cas':{'m01':['MID_Skill_LevelUp_Cas0_01','MID_EV11_002_m01_002'],'m02':['MID_EV11_004_m01_014'],'m03':['MID_EV11_006_m01_016']},
}

import json as _j
for _c,_g in _j.load(open('/home/claude/p1rec/aud_pick.json')).items():
    for _b,_clips in _g.items():
        if not _clips: continue
        cur=VOICE.setdefault(_c,{}).get(_b,[])
        VOICE[_c][_b]=cur+[x for x in _clips if x not in cur]
VOICE['Ann']['m02']=['MID_EV14_042_m01_053','MID_EV12_036_m01_005']
VOICE['Kra']['m02']=['MID_SV_ClassChange_Kra0_00']
VOICE['Kra']['m03']=['MID_LevelUp_Min_Kra0_00','MID_EV13_060_m01_008']
VOICE['Smi']['m01']=['MID_LGV_Audience_Talk1_Smi_m06_001','MID_LGV_Audience_Talk1_Smi_m03_001']
def add_str(M,s):
    off=M._ob+len(M.atr_tail); M.atr_tail=bytes(M.atr_tail)+s.encode()+b'\x00'; return off
def setf(M,i,n,val): struct.pack_into('<I',M.atr_recs[i],M.atr_pos[n],add_str(M,val))
def getf(M,i,n):
    off=struct.unpack_from('<I',M.atr_recs[i],M.atr_pos[n])[0]-M._ob; e=M.atr_tail.find(b'\x00',off); return bytes(M.atr_tail[off:e]).decode()
C=zstandard.ZstdCompressor(level=19)
for lang,li in (('USen',0),('CNzh',1)):
    src=f'/home/claude/msg_in/usen/{lang}/'; dst=f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/'
    L,_=msbtx.load(src+'LikesDislikes.msbt.zst'); n0=len(L.labels)
    for c,lines in LIKES.items():
        for m,pair in enumerate(lines,1):
            lab=f'MID_Likes_{c}_m{m:02d}'; assert lab not in L.labels
            L.add(lab,(pair[li]+'\x00').encode(),f'MID_Likes_Noc_m{m:02d}'); setf(L,len(L.atr_recs)-1,3,KEY[c])
    open(dst+'LikesDislikes.msbt.zst','wb').write(C.compress(L.encode()))
    M,_=msbtx.load(dst+'Meal.msbt.zst'); nv=0
    for c,blocks in VOICE.items():
        for blk,clips in blocks.items():
            k=1
            while f'MID_SV_Meal_{c}_{blk}_{k:02d}' in M.labels:
                i=M.labels[f'MID_SV_Meal_{c}_{blk}_{k:02d}']; v=clips[(k-1)%len(clips)]
                setf(M,i,14,v); setf(M,i,15,v); nv+=1; k+=1
    open(dst+'Meal.msbt.zst','wb').write(C.compress(M.encode()))
    # verify
    L2,_=msbtx.load(dst+'LikesDislikes.msbt.zst'); M2,_=msbtx.load(dst+'Meal.msbt.zst')
    A,_=msbtx.load(src+'LikesDislikes.msbt.zst')
    assert all(bytes(A.texts[A.labels[l]])==bytes(L2.texts[L2.labels[l]]) for l in A.labels)
    i=M2.labels['MID_SV_Meal_Fot_m01_01']
    print(lang,'likes',n0,'->',len(L2.labels),'voiced meal lines',nv,'| Fot m01_01 voice',getf(M2,i,14),'speaker',getf(M2,i,3),
          '| Likes_Cas_m04',bytes(L2.texts[L2.labels['MID_Likes_Cas_m04']]).decode().strip('\x00'),getf(L2,L2.labels['MID_Likes_Cas_m04'],3))
