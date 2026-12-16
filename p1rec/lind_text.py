"""Lind, USen and CNzh. Entries follow sorted Lyrah labels, excluding non-speaking <TH> headers."""
import struct,re,textwrap,zstandard
import msbtx
bird_answers='Nod Tilt Gaze LookAbout Sky SingSoft Intimidate Preen Spread Closer'.split()
# English | Chinese | PartVoice number (Lin0, both languages)
script="""
[Scout]
You have the look of someone who has seen a dead man.|你这副神情，像是见了死人。|16
I was one, at Alcineus Span. Yet here I am, and my sword arm still works.|在那座桥上，我确实死过一次。可我如今还握得动剑。|26
Do you have a use for the Baneful Knight?|你可有用得着我这凶骑士的地方？|36
Then give me a place in the vanguard.|那就把先锋的位置留给我。|17
If I fall again, spare me the funeral. One was quite enough.|若我再死一次，就免了葬礼吧。一次足矣。|11
Wise, perhaps. You know where to find me.|也许这样才明智。想找我，你知道该去哪里。|26
An army needs more than a banner.|光有一面旗，可算不上军队。|21
Give them a reason to follow you. Then come back.|先让他们心甘情愿追随你，再来找我。|30
[ScoutInfo]
A former Dagdan general. Wields a sword and black magic from horseback.|昔日帝国将领。擅长在马背上施展剑术与黑魔法。|0
[GiftReaction]
My birthday? I suppose I have two now.|生辰？这么说来，如今我有两个了。|16
How sweet. I can feel my teeth aching already.|真甜。光看着，牙就疼了。|26
Where did you find this? I have been searching for it for years.|你从何处寻得此物？我已找了好些年。|18
For me? Thank you. I shall keep it.|给我的？多谢。我收下了。|11
[Meal]
Pass me the pepper. All of it.|把胡椒递给我。整罐都拿来。|16
Ah. Now I can taste the meat.|嗯，这才吃得出肉味。|17
Sit down. I dislike eating alone.|坐吧。我不喜欢独自用餐。|7
You may have the last piece.|最后一块归你。|11
Is that sugar? In the stew?|炖肉里……放了糖？|26
I am suddenly quite full.|我忽然觉得饱了。|30
[LikesDislikes]
I would sooner go hungry.|我宁可饿着。|21
It will do.|尚可。|7
A little more, if you please.|劳驾，再添一些。|11
Keep the pot here.|把锅留下。|18
Surely there is someone better suited.|总该有人比我更合适吧。|26
I know enough to begin.|略懂一二，能做。|7
Leave that to me.|交给我。|16
Watch closely. I shall only show you once.|看仔细了。我只示范一次。|36
[Levelup]
The old edge returns.|昔日的锋芒回来了。|17
I remember this feeling.|我还记得这种感觉。|16
My hand is steady again.|我的手又稳了。|11
Even death has its limits.|连死亡也有极限。|18
A poor showing.|难看。|26
So that was the trick.|原来诀窍在这里。|11
I shall try that in battle.|下次上阵就试试。|16
A useful lesson.|受教了。|17
Nothing left to learn here.|此处已无可学之物。|36
[Classchange]
The weight sits differently.|分量倒是不同。|7
A change of tack, then.|那便换个路数。|11
I can fight in this.|穿这身也能上阵。|16
[Roster]
Served as a general of Dagda.|曾任帝国将领。|0
Was imprisoned beneath Dagsion.|曾被囚于帝都地牢。|0
Returned to command the imperial advance.|重掌兵权，率军出征。|0
Fell at Alcineus Span.|在桥上战死。|0
Returned to Dagsion and took up arms again.|重返帝都，再度执剑。|0
Sweets, noisy crowds|甜食、喧闹的人群|0
Reading by lamplight|挑灯夜读|0
Old books, peppered meat|古书、胡椒烤肉|0
Former Dagdan general|原帝国将领|0
[Arena_Train]
Draw. I shall count the openings.|拔剑吧。让我数数你有几个破绽。|36
Keep your eyes on my hands.|看清我的手。|7
A spell has a reach of its own.|别忘了法术也有射程。|16
Better. You saw that one coming.|不错。这一次你看穿了。|11
Enough. You have earned a rest.|够了。歇一歇吧。|17
My mistake. Show me that cut again.|是我失算了。那一剑，再来一次。|26
[Serve]
Where are the brooms kept?|扫帚放在哪里？|7
An early watch. That suits me.|清早值守，正合我意。|16
There is a cat asleep on my cloak.|有只猫睡在了我的披风上。|11
Leave the old volumes to me.|旧书交给我整理。|16
Must we sing so loudly?|非要唱得这么响吗？|26
A cloth and a little oil should suffice.|一块布，再加些油就够了。|7
We finished before the bell.|赶在钟响之前做完了。|17
The last of it, I hope.|这下总算完了吧。|7
That will pass inspection.|这样便能交差了。|11
I missed a spot.|漏了一处。|26
[Gmap_Explore]
A dead end.|死路。|26
See the tracks here?|看见这里的足迹了吗？|7
I knew someone had hidden something here.|我就知道这里藏着东西。|18
[Gmap_Wait]
I shall take the first watch.|头一班岗我来守。|7
Keep the fire low.|火堆别烧得太旺。|7
There is room by the fire.|火堆旁还有空位。|11
My mother knew the names of all those stars.|那些星星的名字，母亲全都知道。|16
Sleep. I know the sounds of the dark.|睡吧。黑暗中的声响，我再熟悉不过了。|7
[Gmap_CaptureAnimal]
It knew the wind better than I did.|它比我更懂风向。|26
[System_Facility]
The Baneful Knight of Dagda. Enjoys a quiet corner and an old book.|昔日的帝国凶骑士。喜欢在僻静处读古书。|0
[Thermae]
Hotter than I expected.|比想象中烫。|11
I could stay a little longer.|再泡一会儿也好。|16
For once my shoulder is quiet.|肩膀难得不疼了。|17
Let me have a moment of peace.|让我清静片刻。|7
I feel quite alive.|这才像是活着。|18
[Stage_Act]
They fell silent when I drew my sword.|我一拔剑，台下便鸦雀无声。|18
I heard applause. Quite a novelty.|竟有人为我鼓掌。真新鲜。|17
At least I remembered my lines.|至少没忘词。|7
I came in a scene too soon.|我早上场了一幕。|26
[Stage_Watch]
The villain was superb.|演反派的那位真是出色。|18
A convincing death. I should know.|死得很逼真。这一点我最清楚。|11
Nobody grips a sword like that.|哪有人那样握剑。|26
[Bird]
How did you get past the guards?|你是怎么躲过守卫的？|11
There you are. I kept the window open.|来了啊。我特意留着窗。|16
Do you remember me? Give me a nod.|还记得我吗？点点头吧。|17
How curious. Can you tilt your head like I do?|有趣。能像我一样歪歪头吗？|11
Look me in the eye. Few dare to.|看着我的眼睛。敢这么做的人可不多。|17
Will you look around for me? We may have company.|替我看看四周。或许有人来了。|16
Look at the sky. There is still daylight left.|抬头看看天空吧。天还亮着。|18
Sing softly. My mother used to hum at this hour.|轻声唱吧。母亲从前常在这时哼歌。|15
How would you frighten off a general?|你打算怎么吓退一位将军？|36
One feather is out of place. Tidy it, will you?|有根羽毛乱了。理一理吧。|17
Spread your wings. Let me see how wide they are.|张开翅膀，让我瞧瞧有多宽。|18
Come a little closer. I have a crumb for you.|再靠近些。有块面包屑给你。|11
Off you go, then.|去吧。|7
I shall leave the window open tomorrow, too.|明天我也会给你留窗。|16
[Ending]
When the fighting ended, Lind left his sword at the gate of Dagsion. Years later a traveler found him mending books in a village library. He kept a window open for the birds.|战事平息后，霖多将剑留在帝都城门旁。多年以后，有旅人在乡村的藏书室中见到他。他正修补着旧书，窗户为小鸟敞开着。|0
[LG_3_M02]
I know this street.|这条街我认得。|0
In my cell I could tell the hour by the smith's hammer.|当年在牢里，听铁匠打铁便知时辰。|7
Today I walked here to see the man who kept time for me.|今日我特意走来，看看那位替我报时的人。|11
[LG_3_M03]
You heard the news too?|你也听说了？|0
They say Lind died at the bridge. I heard it in the market this morning.|今早在集市上，听人说霖多死在了桥上。|7
I bought an apple and asked if they were certain.|我买了个苹果，顺口问他们可否当真。|16
[LG_3_M04]
An old debt.|一笔旧账。|0
The blacksmith refused my coin for sharpening Angela.|铁匠磨好了我的剑，却不肯收钱。|7
His son served under me. I had forgotten the boy's name. He had not.|他儿子曾在我麾下。我忘了那孩子的名字。他没忘。|26
[LG_3_M05]
Hear that song?|听见歌声了吗？|0
My mother sang that tune. I have forgotten most of the words.|母亲唱过这支曲子。歌词我已忘了大半。|7
A child here taught me the rest. I paid for the lesson in apples.|这里的孩子教会了我余下的几句。我付了几个苹果作学费。|11
[LG_3_M06]
One more watch.|再守一班岗。|0
For years I counted the hours until someone opened a door.|多年来，我数着时辰，等人来开门。|7
Now they give me the key and trust me to stand guard. Strange, is it not?|如今他们把钥匙交给我，托我守门。你说奇怪不奇怪？|16
"""

skill={
 'MSID_FW_ReturnBlade':('Return Blade','归刃'),
 'MSID_H_FW_ReturnBlade':('Sword attacks gain 15% of Mag as Atk.\nMagic attacks gain 15% of Str as Atk.','使用剑时，攻击增加魔力的15%。\n使用魔法时，攻击增加力量的15%。'),
 'MSID_H_FW_ReturnBladePlus':('Sword attacks gain 20% of Mag as Atk.\nMagic attacks gain 20% of Str as Atk.','使用剑时，攻击增加魔力的20%。\n使用魔法时，攻击增加力量的20%。'),
 'MSID_FW_P_ReturnBlade':('Prestige Return Blade','荣耀·归刃'),
 'MSID_H_FW_P_ReturnBlade':('Sword attacks gain 25% of Mag as Atk.\nMagic attacks gain 25% of Str as Atk.\nRestores HP equal to 20% of damage dealt.','使用剑时，攻击增加魔力的25%。\n使用魔法时，攻击增加力量的25%。\n回复相当于造成伤害20%的生命值。'),
 'MSID_FW_UCls_Lin':('Grave Vigil','守夜'),
 'MSID_H_FW_UCls_Lin':('[High Savant] Below 50% HP, unit strikes first\nwhen able to counterattack. Diadem of Revival\ntrigger rate rises to Lck%.','【高阶墓志铭】生命值低于一半时，\n若能反击则先攻，再生天冠的\n发动率提升至幸运值%。'),
 'MSID_FW_LastRites':('Last Rites','终祷'),
 'MSID_H_FW_LastRites':('Grants Hit+15 and Crit+10 during combat\nif foe is below full HP.','敌人的生命值未满时，\n战斗中命中+15、必杀+10。')}
def lines(text,li,fn):
    if fn.startswith('LG_') and text.startswith('<BLN>'):return text
    width=(46,22) if fn!='Roster' else (29,15)
    if not li:return textwrap.fill(text,width[0],break_on_hyphens=False)
    out=''
    while len(text)>width[1]:
        i=width[1]
        while i and text[i] in '。，？！、…」':i-=1
        out+=text[:i]+'\n';text=text[i:]
    return out+text
def attr(m,j,n):
    start=struct.unpack_from('<I',m.atr_recs[j],m.atr_pos[n])[0]-m._ob
    return bytes(m.atr_tail[start:]).split(b'\0')[0].decode()
def put(m,j,n,v):
    struct.pack_into('<I',m.atr_recs[j],m.atr_pos[n],m._ob+len(m.atr_tail))
    m.atr_tail=bytes(m.atr_tail)+v.encode()+b'\0'
def write_messages(stage):
    blocks={}
    for s in script.strip().splitlines():
        if s.startswith('['):fn=s[1:-1];blocks[fn]=[]
        else:
            en,cn,v=s.split('|')
            assert not re.search('[a-zA-Z]',cn)
            blocks[fn].append((en,cn,int(v)))
    enc=zstandard.ZstdCompressor(level=16)
    for li,lang in enumerate(('USen','CNzh')):
        total=0
        for fn in list(blocks)+['Skill','Die']:
            p=stage(f'Msg/{lang}/{fn}.msbt.zst')
            m,_=msbtx.load(str(p))
            if fn=='Skill':
                for k,t in skill.items():
                    val=t[li]
                    assert max(map(len,val.splitlines()))<=(55,24)[li]
                    like='MSID_H_FW_Augury' if k.startswith('MSID_H_') else 'MSID_FW_Augury'
                    m.add(k,val.encode()+b'\0',like)
            elif fn=='Die':
                for k in ['MID_DIE_Lin0_01','MID_RETREAT_Lin0_01']:
                    j=m.labels[k];assert attr(m,j,3)=='リンド'
                    put(m,j,3,'FW_リンド')
            else:
                it=iter(blocks[fn])
                for like in sorted(k for k in m.labels if re.search('_Lyr0?(?:_|$)',k) and not k.startswith('MID_EV_')):
                    k=like.replace('_Lyr','_Lin')
                    template=m.texts[m.labels[like]].split(b'\0')[0]
                    if template==b'<TH>':text='<TH>';v=0
                    else:
                        a=next(it,None);assert a,(fn,like)
                        text=a[li];v=a[2]
                        if k.startswith('MID_LGA_'):text='<BLN>'+text
                        text=lines(text,li,fn)
                    if k in m.labels:
                        assert fn=='System_Facility' and not m.texts[m.labels[k]].strip(b'\0'),k
                        m.texts[m.labels[k]]=text.encode()+b'\0'
                    else:m.add(k,text.encode()+b'\0',like)
                    j=m.labels[k];total+=1
                    for n in range(len(m.atr_pos)):
                        value=attr(m,j,n)
                        if n in (14,15) and value:put(m,j,n,'')
                        elif 'ライラー' in value:
                            put(m,j,n,value.replace('FW_ライラー','FW_リンド').replace('ライラー','FW_リンド'))
                    if v:
                        assert attr(m,j,3)=='FW_リンド',(k,attr(m,j,3))
                        m.atr_recs[j][53]=v
                        if fn=='Bird':
                            m.atr_recs[j][69]=1
                            if m.aocm is not None:m.aocm[j]=255
                    if fn=='System_Facility' and m.aocm is not None:m.aocm[j]=m.aocm[m.labels[like]]
                assert next(it,None) is None,fn
            p.write_bytes(enc.compress(m.encode()))
            check,_=msbtx.load(str(p))
            assert check.labels==m.labels
        print(lang,total,'Lind entries plus skills and defeat speakers')
