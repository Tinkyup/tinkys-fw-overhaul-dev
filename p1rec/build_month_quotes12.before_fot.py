import sys,struct,zstandard;sys.path.insert(0,'/home/claude')
import msbtx
SPK={'Mna':'マーナ','Cas':'カストール'}
VOX={'Mna':['MID_EV14_055_m01_001','MID_EV12_015_m01_005','MID_EV14_055_m01_014','MID_EV14_109_m01_029','MID_EV11_037_m01_017','MID_EV14_056_m01_028'],
     'Cas':['MID_EV11_004_m01_014','MID_EV11_002_m01_002','MID_Skill_LevelUp_Cas0_01','MID_EV11_102_m01_015','MID_SC11_13_m04_004','MID_EV11_006_m01_016','MID_EV11_008_m01_001']}
# month: (balloon, line1, expr1, line2, expr2)   texts = (en, cn)
Q={'Mna':{
'1_02':(("Cold enough for you?","够冷吧？"),("Winter in Dagsion. The wind off the sea cuts\nright through you.","达格西昂的冬天。\n海风简直能把人吹透。"),'',("A warm hall and a good song are all I ask for\non days like this.","这种日子，我只想要温暖的大厅\n和一首好歌。"),'企み'),
'1_03':(("Spring is coming.","春天要来了。"),("The ice is melting along the canals. The city\nfeels lighter already.","运河边的冰在融化。\n整座城都轻快起来了。"),'喜び同意',("Don't expect me to admire the flowers, though.","不过别指望我去赏花。"),''),
'1_04':(("Flowers everywhere. Ugh.","到处都是花。呃。"),("Every stall in the market is selling flowers.\nThe smell is unbearable.","市场里每个摊位都在卖花。\n那气味简直受不了。"),'呆れ2',("Show me a jeweler instead. Now that would be\nworth the walk.","不如带我去看珠宝。\n那才值得走一趟。"),'企み'),
'1_05':(("Practicing my aim.","我在练习瞄准。"),("An archer who stops practicing soon stops\nhitting anything.","不再练习的弓手，\n很快就什么也射不中了。"),'真剣',("Care to watch? I promise not to aim at you.","要来看看吗？我保证不瞄准你。"),'喜び同意'),
'1_06':(("Too hot for this.","热得受不了。"),("Summer in the capital. The crowds and the heat\nare almost too much.","帝都的夏天。\n人潮和暑气都快让人受不了了。"),'',("A cool drink and some music in the evening,\nthough... That I could get used to.","不过傍晚来杯冷饮再听点音乐……\n这我倒是能习惯。"),'喜び同意'),
'1_07':(("The arena is loud today.","今天斗技场好吵。"),("Listen to them roar. All this fuss over people\nhitting each other.","听听他们的吼声。\n为了看人互殴竟能闹成这样。"),'呆れ2',("...Though I suppose a good fight has its own\nkind of rhythm.","……不过，我想一场好的战斗\n也自有它的节奏。"),''),
'1_08':(("Did you hear that song?","你听到那首歌了吗？"),("A bard at the tavern sang an old ballad last\nnight. He was actually rather good.","昨晚酒馆里有个吟游诗人唱了首老歌谣。\n他唱得其实相当不错。"),'喜び同意',("Don't tell anyone I stayed until the end.","别告诉别人我一直听到了最后。"),'企み'),
'1_09':(("Autumn suits this city.","秋天很适合这座城。"),("The heat's finally broken. Dagsion is almost\npleasant in autumn.","暑气终于退了。\n秋天的达格西昂还算宜人。"),'',("Almost. Let's not get carried away.","只是还算。别想太多。"),'喜び同意'),
'1_10':(("Stay sharp.","保持警觉。"),("There's tension in the streets lately. Soldiers\neverywhere, and whispers to match.","最近街上气氛紧张。\n到处都是士兵，流言也一样多。"),'真剣',("Keep your wits about you. I won't always be\naround to watch your back.","打起精神来。\n我可不会一直在旁边替你看着背后。"),''),
'1_11':(("The nights are long now.","夜越来越长了。"),("The days are getting shorter. I find myself\nthinking too much in the dark.","白天越来越短了。\n天一黑我就会想太多。"),'',("Never mind. It's nothing you need to worry\nabout.","算了。没什么需要你担心的。"),'喜び否定'),
'1_12':(("Another year gone.","又是一年过去了。"),("The year is nearly over. So much has happened,\nand yet it all went by so fast.","这一年快结束了。\n发生了那么多事，却过得那么快。"),'',("Well. Here's to whatever comes next.","好吧。为接下来的一切干杯。"),'喜び同意'),
'2_01':(("The world feels different.","世界感觉不一样了。"),("Everything has changed so quickly. I barely\nrecognize the land anymore.","一切变得太快了。\n我几乎认不出这片土地了。"),'真剣',("Still, standing still won't fix anything.\nLet's keep moving.","不过，原地不动解决不了任何事。\n继续前进吧。"),''),
'2_02':(("Watch the skies.","注意天空。"),("I don't like the look of things out there. Too\nmany shadows, too few answers.","外面的情况我不喜欢。\n阴影太多，答案太少。"),'真剣',("If something comes at us, my arrows will\ngreet it first.","要是有什么冲我们来，\n我的箭会先迎接它。"),'企み'),
'2_03':(("Don't push yourself.","别太勉强自己。"),("You've been fighting without rest. Even a\nleader needs to sleep.","你一直在战斗，没有休息。\n就算是领袖也需要睡觉。"),'',("...I'm not worried about you. Not much, anyway.","……我才没担心你。至少没怎么担心。"),'喜び否定'),
'2_04':(("We're close now.","我们快到了。"),("I can feel it. Whatever is coming, it's close.","我感觉得到。无论要来的是什么，\n它都已经近了。"),'真剣',("Good. I'm tired of waiting. Let's end this.","很好。我等腻了。做个了断吧。"),'喜び同意'),
},'Cas':{
'1_02':(("Cold one today.","今天真冷。"),("Winter always gets into my lungs. *cough*\nDon't mind me.","冬天总会钻进我的肺里。*咳*\n别在意我。"),'通常',("Nothing a warm fire and a mug of something\nstrong won't fix.","暖和的炉火加一杯烈酒，\n什么都能治好。"),'ニコ'),
'1_03':(("Ground's thawing.","地开始解冻了。"),("Spring's on its way. Good time to get the\ntroops back into shape.","春天要来了。\n正是让部队恢复状态的好时候。"),'通常',("You included. Don't think I haven't noticed\nyou slacking.","你也一样。\n别以为我没注意到你在偷懒。"),'ニコ'),
'1_04':(("Need a sparring partner?","需要陪练吗？"),("My arms are getting stiff. How about a few\nrounds with the practice halberds?","我的胳膊都僵了。\n用练习戟来几回合怎么样？"),'期待',("I'll go easy on you. Maybe.","我会手下留情的。大概。"),'ニコ'),
'1_05':(("Busy streets today.","今天街上真热闹。"),("Dagsion's crowded with gladiators and\nmerchants this time of year.","每年这个时候，\n达格西昂都挤满了剑斗士和商人。"),'通常',("Keep an eye on your coin purse. Pickpockets\nlove a crowd.","看好你的钱袋。\n扒手最喜欢人多的地方。"),'同意'),
'1_06':(("Hot as a forge.","热得像铁匠炉。"),("This heat's brutal. I've marched through\ndeserts that felt cooler.","这暑气太狠了。\n我行军走过的沙漠都比这凉快。"),'通常',("Tavern's got cold ale, though. That helps.","不过酒馆有冰麦酒。那就好多了。"),'ニコ'),
'1_07':(("Watched the fights?","看比赛了吗？"),("Caught a match at the arena. Some of these\nyoungsters have real talent.","在斗技场看了一场比赛。\n有些年轻人真有天赋。"),'期待',("Sloppy footwork, mind you. Nothing a few\nyears of drilling won't fix.","不过步法太乱。\n练个几年就好了。"),'ニコ'),
'1_08':(("*cough* ...I'm fine.","*咳* ……我没事。"),("Don't fuss. This cough's been with me longer\nthan you've been alive.","别大惊小怪。\n这咳嗽跟着我的时间比你活得还长。"),'ギュッ閉じ',("Worry about the enemy, not about an old dog\nlike me.","去担心敌人吧，\n别担心我这条老狗。"),'通常'),
'1_09':(("Nights are cooling off.","夜里凉下来了。"),("Autumn's here. Reminds me of harvest time\nback in the village.","秋天到了。\n让我想起村里收割的时候。"),'通常',("Cai was always underfoot, getting in the way.\nHeh. Some things never change.","凯那时候总在脚边碍事。\n嘿。有些事永远不会变。"),'ニコ'),
'1_10':(("Something's brewing.","要出事了。"),("Too many soldiers on the move. When the brass\ngets quiet, trouble's coming.","太多士兵在调动。\n上头一安静，麻烦就要来了。"),'通常',("Keep the troops ready. Better a sharp blade\nyou don't need than a dull one you do.","让部队做好准备。\n刀磨好了不用，总比要用时没磨好强。"),'同意'),
'1_11':(("Winter's coming.","冬天要来了。"),("Days are getting shorter. Make sure everyone's\ngot warm gear before the snow.","白天越来越短了。\n下雪前确保每个人都有保暖装备。"),'通常',("A cold soldier's a useless soldier. Trust me\non that one.","冻僵的士兵毫无用处。\n这点信我。"),'ニコ'),
'1_12':(("Year's almost done.","一年快结束了。"),("End of the year already. Feels like it was\nspring just yesterday.","已经年底了。\n感觉昨天还是春天。"),'通常',("We made it through, though. That's worth\na drink.","不过我们挺过来了。值得喝一杯。"),'喜び同意'),
'2_01':(("Strange times.","世道变了。"),("Never thought I'd see the land turned upside\ndown like this.","从没想过会看到这片土地\n变得如此天翻地覆。"),'通常',("Doesn't matter. We do what soldiers do. Keep\nmoving, keep fighting.","无所谓。我们做士兵该做的事。\n继续前进，继续战斗。"),'同意'),
'2_02':(("Stay close.","靠近点。"),("These roads aren't safe anymore. Don't let\nthe young ones wander off alone.","这些路已经不安全了。\n别让年轻人单独乱跑。"),'通常',("And don't you go wandering off either.","你也别乱跑。"),'ニコ'),
'2_03':(("Rest while you can.","能休息就休息。"),("Get some sleep. Old soldier's rule: eat and\nrest whenever you get the chance.","去睡一会儿。老兵的规矩：\n有机会就吃，有机会就睡。"),'通常',("I'll keep watch. Not like I sleep much anyway.\n*cough*","我来守夜。反正我也睡不了多少。\n*咳*"),'ニコ'),
'2_04':(("Here we go.","要来了。"),("Feels like the calm before a big battle. I know\nthat feeling well.","感觉像大战前的平静。\n我对这种感觉很熟悉。"),'期待',("Stay alive out there. I've still got a few\nlessons to teach you.","活着回来。\n我还有几招没教你呢。"),'喜び同意'),
}}
MOT=['PoseHandWaistStart','EmoProudStart','EmoTalkActionM1']
def add_str(M,s):
    off=M._ob+len(M.atr_tail); M.atr_tail=bytes(M.atr_tail)+s.encode()+b'\x00'; return off
def setf(M,n,val,i=None):
    i=len(M.atr_recs)-1 if i is None else i; struct.pack_into('<I',M.atr_recs[i],M.atr_pos[n],add_str(M,val))
def clear(M):
    for n in range(len(M.atr_pos)): setf(M,n,'')
C=zstandard.ZstdCompressor(level=19)
months=sorted(Q['Mna'])
for lang,li in (('USen',0),('CNzh',1)):
    src=f'/home/claude/msg_in/usen/{lang}/'; dst=f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/'
    for k,pm in enumerate(months):
        part,mm=pm.split('_'); fn=f'LG_{part}_M{mm}.msbt.zst'; M,_=msbtx.load(src+fn); n0=len(M.labels)
        T=f'_{part}_M{mm}_Noc_m01'
        for c in Q:
            bal,l1,e1,l2,e2=Q[c][pm]; base=f'_{part}_M{mm}_{c}_m01'; vox=VOX[c][k%len(VOX[c])]
            M.add('MID_LGA'+base,('<BLN>'+bal[li]+'\x00').encode(),'MID_LGA'+T); clear(M); setf(M,3,SPK[c])
            M.add('MID_LGV'+base,b'<TH>\x00','MID_LGV'+T); clear(M)
            M.add('MID_LGV'+base+'_001',(l1[li]+'\x00').encode(),'MID_LGV'+T+'_001'); clear(M)
            setf(M,3,SPK[c]); setf(M,6,e1); setf(M,7,f'拠点_会話開始(アクセス先, ,　{MOT[k%3]})'); setf(M,14,vox); setf(M,15,vox)
            M.add('MID_LGV'+base+'_002',(l2[li]+'\x00').encode(),'MID_LGV'+T+'_002'); clear(M); setf(M,3,SPK[c]); setf(M,6,e2)
        open(dst+fn,'wb').write(C.compress(M.encode()))
        A,_=msbtx.load(src+fn); B,_=msbtx.load(dst+fn)
        assert all(bytes(A.texts[A.labels[l]])==bytes(B.texts[B.labels[l]]) for l in A.labels)
        print(lang,fn,n0,'->',len(B.labels))
