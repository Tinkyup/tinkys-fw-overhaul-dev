"""Bilingual editorial pass after all text generators, including gift_renown.py."""
from pathlib import Path
import sys,shutil,textwrap,zstandard,collections
sys.path.insert(0,'.')
import msbtx
src=Path('out143/04007EF01F8AE000/Mods/romfs/Msg')
backup=Path('p1rec/bak_dialogue201')
out=Path('deliver195/dialogue201')
patches=collections.defaultdict(dict)
def pair(table,key,en,cn=None):
 patches[table][key]=(en,cn)
def talk(month,who,lines):
 for j,(en,cn) in enumerate(lines,1):
  pair('LG_'+month,f'MID_LGV_{month}_{who}_m01_{j:03}',en,cn)
talk('2_M01','Sol',[
 ("I passed my own mourners on the way here. One had brought flowers from my garden.","来时，我与前来悼念我的人擦肩而过。\n其中一人捧着我庭院里的花。"),
 ("I ought to have thanked her. And yet...what does one say on such an occasion?","本该向她道声谢的。可这种时候……\n究竟该如何开口呢？")])
talk('3_M02','Sol',[
 ("Five years, and still they mourn me. I had thought the sunrise would give me away.","五年了，世人还在悼念我。\n我还以为，日出早已泄露了天机。"),
 ("Ah, but look at you. How you have grown! In bearing, I mean. You were always that tall.","倒是你，真是长进了不少。\n我说的是气度。个头嘛，倒是没变。")])
talk('2_M04','Gil',[
 ("Dead?! Who told you that? I merely withdrew to the rear!","死了？！谁说的？\n本王不过是退到了后方！"),
 ("Well, yes, quite far to the rear. What would become of Arago if I fell?","是、是退得远了些。\n可万一本王有个闪失，亚拉格该怎么办？")])
talk('3_M02','Gil',[
 ("Five years, and the servants STILL forget to bow. I've written down every last name.","五年了，仆人们还是会忘记行礼。\n本王可把他们的名字都记下来了。"),
 ("What shall I do with the list? Well... I hadn't quite got that far.","你问本王打算拿这份名单做什么？\n唔……这倒还没想好。")])
pair('Arena_Train','MID_SV_ArenaTrain_Mys_m02_01',"A draw? Oh, let's get on with it!",'平手？啧，赶紧再来！')
pair('Bird','MID_SV_Bird_Mys_m02_04',"North? West? Oh, go on, point your beak. I've waited long enough for that ship.",'往北？往西？快用嘴指个方向吧。\n那艘船，我可等够了。')
pair('Gmap_Explore','MID_Gmap_Explore_GOOD_Cas_001','A fair catch for a day on dry land.','没下水，也能有这般收获。')
pair('Gmap_Explore','MID_Gmap_Explore_GOOD_Che_001','That should cover our expenses.','这下够付旅费了。')
def ending(who,en,cn):
 pair('Ending','MID_END_Solo_Living_'+who+'_001',en,cn.replace('|','\n'))
ending('Lin',"Lind left his sword at the gate of Dagsion. Years later, a traveler found him mending books in a village library. The window stood open. Now, when Lind paused to listen, all he heard was birdsong.",
'战事平息后，霖多将剑留在帝都城门旁。|多年后，有旅人在村里的藏书室见到了他。|他正坐在敞开的窗边修补旧书。|如今他停下手来，侧耳倾听时，|耳畔唯有鸟鸣。')
ending('Ann',"The first Heroic Games Anna managed upon her return to Solel's temple drew a record crowd. By noon, every last souvenir had been sold. The temple accounts tell us precisely how much the stalls earned that day. On the subject of Anna's share, they are curiously silent.",
'安娜回到索雷尔神殿后，|经手的第一场大剑斗祭便盛况空前。|还没到正午，纪念品就已销售一空。|那天各摊位赚了多少钱，|神殿的账簿上记得一清二楚。|唯独安娜分得多少，却只字未提。')
ending('Che',"Among the records of postwar Arago, few are as detailed as the ledgers Chiara kept for her mercenary company. Beside each contract she noted the sum agreed upon and the sum paid. Wherever the two differed, a third entry invariably followed. It read, in her neat hand, \"Collected in full.\"",
'在亚拉格留存的战后史料中，|鲜有比齐厄伊妍的佣兵团账簿更详尽的。|每份契约旁都记着约定的报酬和实收的款项。|凡是两笔数目不符之处，|后面必定还跟着一行娟秀的小字。|“已如数收齐。”')
ending('Cir',"Churness returned to Arago and raised a mercenary company. A sword and a bow flew side by side on its banner, in honor of the twins who had fought beneath it in years past. His men swore he never broke his word. None would swear he'd ever lost an honest game of dice.",
'齐尔涅修回到亚拉格，组建了一支佣兵团。|团旗上并列的一剑一弓，|象征着昔日并肩作战的孪生兄妹。|部下们敢发誓，团长从未食言。|可若问他掷骰子时是否也这般老实，|就没人敢起誓了。')
ending('Ish',"When the underworld fell, Eishet gave up the name of Iliana and set out across Dagda. Wherever a great bout was to be fought, she could be found among the spectators. She claimed to have little fondness for mortals, yet knew even the youngest fighters by name.",
'冥界崩毁后，伊谢艾特舍弃了伊莉亚娜之名，|踏上了游历鞑古扎的旅途。|每逢精彩的比试，观众席上总有她的身影。|她嘴上说着并不喜欢凡人，|却连初次上场的年轻斗士都叫得出名字。')
ending('Lon',"Long returned to what remained of Kunlun. Each morning, beneath the sea of stars, he practiced the forms of his village. One day a child began to imitate him. By the time Long was an old man, his first pupil was teaching those same forms to a new generation.",
'龙回到了昆仑之乡的旧址。|每个清晨，他都在星海下演练故乡的拳法。|一天，一个孩子跟着他比画起来。|等到龙年老时，当初那个孩子|已将这一招一式传给了下一代。')
ending('Gan','Yanjin kept a careful record of every day he spent in his lady\'s service. Long after his Heart Core fell silent, the record came to light. The last page bore a single entry. "She laughed today. The record is agreeable."',
'岩进将侍奉大人的每一天都仔细记录了下来。|他的心核沉寂许久之后，|人们才发现了那份记录。|最后一页上只写着一句话。|“今天大人笑了。这份记录令人满意。”')
pair('Roster','MID_Roster_Career_Lyr_001','Leads the Order of Mithras as Magistra Raksha.')
pair('Roster','MID_Roster_Position_Lyr_001','Magistra of the Order of Mithras')
pair('ScoutInfo','MID_ScoutInfo_Characteristic_Lyr','The unmasked Magistra of the Order of Mithras. A master of black magic.','摘下面具的米特拉斯修道会长。\n精通黑魔法。')
pair('System_Facility','MID_FT_CharacterHelp_Lyr','The unmasked Magistra of the Order of Mithras.')
pair('Achievement','MATID_H_Reward_FW_EnemyLv',None,'困难难度下敌军追加的等级。\n用左右键或确认键调整（0～20）。\n未设定时+5，关闭时为0。下张地图起生效。')
for status in ('','R_'):
 pair('Skill','MSID_H_'+status+'FW_BulwarkStance',
 ('[Infantry] Until next phase, takes 20% damage when attacked. ' if not status else 'Takes 20% damage when attacked. ')+'Halves damage taken in place of allies through Prestige Duty.',
 ('【步兵】' if not status else '')+'受到攻击时，伤害减至20%。\n因“荣耀·守护骑士的职责”代为承受的伤害减半。'+('\n（持续到自己的下一个行动阶段）' if not status else ''))
 pair('Skill','MSID_H_'+status+'FW_Backstab',"Foes can't target unit. Next attack is a guaranteed crit and halves foe's Spd on hit. If foe falls, unit takes foe's equipped weapon.",'敌人无法以本单位为目标。\n下次攻击必定必杀，命中时使敌人速度减半。\n若打倒敌人，夺取其装备中的武器。')
pair('Skill','MSID_H_FW_ShieldAlly',"Until the next player phase, unit takes hits for an adjacent ally. Damage is halved after applying unit's own defenses.",'选择相邻的我方单位，代其承受攻击。\n以自身的防御能力计算伤害后，伤害减半。\n（持续到我方的下一个行动阶段）')
pair('Skill','MSID_H_R_FW_ShieldAlly',"Takes hits for an ally. Damage is halved after applying unit's own defenses.",'代替我方承受攻击。\n以自身的防御能力计算伤害后，伤害减半。')
for code,en,cn in [
 ('Mount','A deed for this mount. Cai will deliver it to your stable.','坐骑的契约。凯伊会将这匹坐骑\n送到你的马厩。'),
 ('Legion','A contract for this battalion. Theodora will dispatch it to your army.','军团的契约。赛奥朵拉会将这支军团\n派往你的军队。'),
 ('KarmaBundle','Contains 50 karma shards.','内含50个因果碎片。'),
 ('Kunlun','Use to learn this Kunlun magic.','使用后习得这项昆仑魔法。'),
 ('Manual','Use to learn this authority art.','使用后习得这项指挥战技。'),
 ('Qi','Use to learn this qi skill.','使用后习得这项气功技能。'),
 ('Scroll','Use to learn this hidden combat art.','使用后习得这项秘传战技。')]:
 pair('Item','MIID_H_FW_'+code,en,cn)

# Keep item names intact. Wrap at word boundaries when a whole title will not fit.
for labs,fav,dis in [
 ('Cir_8450','Board-Game Tactics, Rugged Blade','Training Weights, books, farming'),
 ('Day_8965','Board-Game Tactics, Rugged Blade','Training Pillar, farming, animals'),
 ('Dan_13060 Dan_13062 Dan_13063 Dan_13066','Poems of the Greats, Eastern Love Story, Tales of Adventure','Meal Voucher'),
 ('Lou_12804 Lou_12805 Lou_12808','The Works of Dante, Tales of the Arena, Tales of Adventure','Rancid Garum'),
 ('Moo0_8452 Moo0_8453','Herbal Recipe Guide, Box of Treats','Rancid Garum, liquor, spicy food'),
 ('Moo1_12808','Herbal Recipe Guide, Box of Treats, Pastry Cookbook','Rancid Garum, liquor, spicy food'),
 ('Orp_8709','History of a Master, Decorative Arrows','Training Weights, liquor, blades'),
 ('Shi_8709','History of a Master, Training Pillar','Box of Treats, animals, liquor'),
 ('Tah_12805 Tah_12806','Training Bracelet, Eastern Love Story, Tales of the Arena','liquor, relics'),
 ('Tia0_8452 Tia0_8454','Tome from Away, Thick Foreign Tome','Rancid Garum, liquor, coffee'),
 ('Tia1_12809','Tome from Away, Thick Foreign Tome, Eastern Love Story','Rancid Garum, liquor, coffee')]:
 for lab in labs.split():
  gift='Favorites: '+fav+'\nDislikes: '+dis
  pair('System_Hub',lab,gift)
def wrap(t,w):
 return '\n'.join(textwrap.fill(line,w,break_long_words=False,break_on_hyphens=False) for line in t.splitlines())
changed=[]
cc=collections.Counter()
for table,changes in patches.items():
 for lang,j in [('USen',0),('CNzh',1)]:
  rel=Path(lang,table+'.msbt.zst')
  if not any(p[j] for p in changes.values()):continue
  for d in (backup,out):(d/lang).mkdir(parents=True,exist_ok=True)
  if not (backup/rel).exists():shutil.copyfile(src/rel,backup/rel)
  m,_=msbtx.load(str(backup/rel))
  original=m.texts[:]
  idx=set()
  for label,pairtext in changes.items():
   txt=pairtext[j]
   if not txt:continue
   i=m.labels[label]
   assert not any(c in original[i] for c in (b'\x0e',b'\x0f')) and original[i].endswith(b'\0')
   width={'System_Hub':36,'Item':46,'Ending':43,'Skill':55,'Bird':38,'Gmap_Explore':38,'Arena_Train':38,'ScoutInfo':44}.get(table,51)
   if j==0:
    txt=wrap(txt,width)
    if table=='System_Hub':
     fav,dis=pairtext[j][11:].split('\nDislikes: ')
     import itertools
     choices=[]
     for pos,neg in [('Favorites: ','Dislikes: '),('Likes: ','Dislikes: '),('+ ','- ')]:
      for seq in itertools.permutations(fav.split(', ')):
       for cut in range(1,len(seq)+1):
        lines=[pos+', '.join(seq[:cut])+(',' if cut<len(seq) else '')]
        if cut<len(seq):lines.append(', '.join(seq[cut:]))
        lines.extend(textwrap.wrap(neg+dis,36))
        if len(lines)<=3 and max(map(len,lines))<=36:choices.append('\n'.join(lines))
     txt=choices[0] if choices else wrap(pairtext[j].replace('Favorites: ','+ ').replace('Dislikes: ','- '),36)
   maxlen=24 if j else width
   limit=11 if table=='Ending' else 3
   assert max(map(len,txt.splitlines()))<=maxlen and len(txt.splitlines())<=limit,(label,txt)
   m.texts[i]=txt.encode()+b'\0'
   idx.add(i)
   cc[lang]+=1
  (out/rel).write_bytes(zstandard.ZstdCompressor(level=19).compress(m.encode()))
  c,_=msbtx.load(str(out/rel))
  assert c.labels==m.labels and c.texts==m.texts
  assert all(a==b or i in idx for i,(a,b) in enumerate(zip(original,c.texts)))
  assert (src/rel).read_bytes() in ((backup/rel).read_bytes(),(out/rel).read_bytes()),rel
  changed.append(rel)
print(cc,len(changed),'files',sum(map(len,patches.values())),'labels')
if '--apply' in sys.argv:
 for rel in changed:
  if (src/rel).read_bytes()!=(out/rel).read_bytes():shutil.copyfile(out/rel,src/rel)
