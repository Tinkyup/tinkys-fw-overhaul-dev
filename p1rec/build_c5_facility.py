"""Shenlo / Churness / Chiara: every facility and world-map line family a regular recruit has - bath, theatre (act /
watch), arena training, temple service, world-map exploring / camp / failed capture, task-strength lines, fast-travel
help. Engine of build_pair_facility.py (entries cloned from Troy's, speaker swapped, a voice reference by mood).
Churness and Chiara have one voiced line each in the game (their defeat line), used only on the 'bad outcome' lines."""
src = open('/home/claude/p1rec/build_pair_facility.py', encoding='utf8').read()
exec(src[:src.index('VOX = {')])
VOX = {'Shi': dict(n=['MID_EV12_013_m01_020', 'MID_SC15_11_m04_001'], h=['MID_SC15_11_m06_001', 'MID_SC00_13_m09_002'], s=['MID_RETREAT_Shi0_01', 'MID_SC00_13_m05_001']),
       'Cir': dict(n=[''], h=[''], s=['MID_EV_DIE_SC00_08_Cir_001']),
       'Che': dict(n=[''], h=[''], s=['MID_EV_DIE_SC00_08_Che_001'])}
SPK = {'Shi': 'シンラ', 'Cir': 'チルネシュ', 'Che': 'チェイエン'}
def R(pat, md, s, c, h): return (pat, md, {'Shi': s, 'Cir': c, 'Che': h})
T = {
 'Thermae': [
  R('MID_SV_Thermae_%s_m01_01', 'h', ("Hot water. The body loosens. Acceptable.", "热水。身体松开了。尚可。"), ("Ahh. Now this is a winning hand.", "啊。这才叫一手好牌。"), ("Mm. My shoulders needed this.", "嗯。我的肩膀正需要这个。")),
  R('MID_SV_Thermae_%s_m01_02', 'n', ("We bathed in snowmelt at the monastery.", "在修道院，我们用雪水沐浴。"), ("Bet I can hold my breath longer than you.", "赌我憋气比你久。"), ("An archer's back is always sore.", "弓手的背总是酸的。")),
  R('MID_SV_Thermae_%s_m01_03', 'n', ("Breathe in. Hold. Release.", "吸气。屏住。呼气。"), ("No dice in the bath. I checked the rules.", "澡堂里不准掷骰子。我查过规矩了。"), ("Is my brother behaving over there?", "我哥在那边没惹事吧？")),
  R('MID_SV_Thermae_%s_m02_01', 'h', ("I acknowledge it. This was worthwhile.", "我承认。这很值得。"), ("Hah! I feel like I just won big.", "哈！感觉像刚赢了一大笔。"), ("Lovely. My luck's holding.", "真舒服。好运还在。")),
  R('MID_SV_Thermae_%s_m03_01', 'n', ("Clean. Clear. Ready.", "身净。心明。准备就绪。"), ("Not bad. Worth the price of entry.", "不坏。值回门票钱。"), ("That was nice. Thank you.", "很舒服。谢谢。"))],
 'Stage_Act': [
  R('MID_SV_StageAct_%s_m01_01', 'h', ("They applaud. I did not expect that.", "他们在鼓掌。我没料到。"), ("Hear that? We cleaned out the house!", "听见没？我们把全场都赢下了！"), ("They loved it. Lucky us.", "他们很喜欢。我们真走运。")),
  R('MID_SV_StageAct_%s_m02_01', 'h', ("The form was correct. I am satisfied.", "动作无误。我很满意。"), ("Good show. I'd bet on us again.", "演得好。我还会押我们。"), ("That went well. I hit every mark.", "很顺利。每个点我都踩准了。")),
  R('MID_SV_StageAct_%s_m03_01', 'n', ("Adequate. I will rehearse further.", "尚可。我会继续排练。"), ("Eh. We broke even.", "嗯。不赚不赔。"), ("It was fine. I've shot better.", "还行。我发挥过更好的。")),
  R('MID_SV_StageAct_%s_m04_01', 's', ("I failed. It is unacceptable.", "我失败了。这不可接受。"), ("Snake eyes. Sorry, everyone.", "掷了个最小点。对不住，各位。"), ("Rotten luck. That was on me.", "真倒霉。是我的错。"))],
 'Stage_Watch': [
  R('MID_SV_StageWatch_%s_m01_01', 'h', ("Remarkable. Such discipline in every motion.", "了不起。一举一动皆有章法。"), ("Hah! Worth every coin!", "哈！每一枚钱都值！"), ("Wonderful. I didn't blink once.", "精彩。我一次都没眨眼。")),
  R('MID_SV_StageWatch_%s_m02_01', 'n', ("It held my attention.", "它吸引住了我。"), ("Decent. I'd watch it again.", "还不错。可以再看一遍。"), ("A pleasant evening.", "愉快的夜晚。")),
  R('MID_SV_StageWatch_%s_m03_01', 's', ("They lacked training.", "他们缺乏训练。"), ("I'd have bet against that one.", "这出戏我会押它砸。"), ("Oh dear. They missed every cue.", "哎呀。他们每个点都没接上。"))],
 'Arena_Train': [
  R('MID_SV_ArenaTrain_%s_m01_01', 'n', ("I will measure you. Begin.", "我来衡量你。开始吧。"), ("Friendly wager on this one?", "这一场，小赌一把？"), ("Don't go easy on me.", "别对我手下留情。")),
  R('MID_SV_ArenaTrain_%s_m02_01', 'n', ("Show me your form.", "让我看看你的架势。"), ("Let's see what you've got.", "让我看看你的本事。"), ("I'll keep my distance. Ready?", "我会拉开距离。准备好了？")),
  R('MID_SV_ArenaTrain_%s_m03_01', 'h', ("You cannot stop my advance.", "你无法阻挡我前进。"), ("Here I come!", "我来了！"), ("Loosing!", "放箭！")),
  R('MID_SV_ArenaTrain_%s_m04_01', 'h', ("As expected. Again.", "不出所料。再来。"), ("Hah! Pay up!", "哈！给钱！"), ("Right on the mark.", "正中靶心。")),
  R('MID_SV_ArenaTrain_%s_m05_01', 'h', ("I acknowledge your ability.", "我承认你的实力。"), ("Good bout. Double or nothing?", "打得好。翻倍再来？"), ("Good match. I learned something.", "好比试。我学到了东西。")),
  R('MID_SV_ArenaTrain_%s_m06_01', 's', ("Defeat? It is unacceptable.", "失败？这不可接受。"), ("Tch. Snake eyes.", "啧。最小点。"), ("Rotten luck. You win.", "真倒霉。你赢了。"))],
 'Serve': [
  R('MID_SV_Serve_%s_m01_01', 'n', ("Temple duty. I know it well.", "神殿的差事。我很熟悉。"), ("Work's work. Where do I start?", "活儿就是活儿。从哪儿开始？"), ("I'm ready. What needs doing?", "我准备好了。要做什么？")),
  R('MID_SV_Serve_%s_m01_02', 'h', ("Order in all things. This pleases me.", "万事有序。这令我愉快。"), ("Easier than guard duty.", "比站岗轻松。"), ("I like tidy work.", "我喜欢有条理的活儿。")),
  R('MID_SV_Serve_%s_m01_03', 'n', ("These are not my gods. I will be civil.", "这些不是我的神。我会守礼。"), ("Think the gods take bets?", "你说神明接受下注吗？"), ("Quiet in here. I don't mind it.", "这里很安静。我不讨厌。")),
  R('MID_SV_Serve_%s_m01_04', 'h', ("Precisely done.", "做得分毫不差。"), ("Look at that. I'm a natural.", "瞧瞧。我天生是这块料。"), ("There. Neat and even.", "好了。整整齐齐。")),
  R('MID_SV_Serve_%s_m01_05', 's', ("My attention wandered. A failing.", "我走神了。是我的过失。"), ("My back's killing me.", "我的腰快断了。"), ("My arms are tired. Bow arms.", "胳膊酸了。拉弓的胳膊。")),
  R('MID_SV_Serve_%s_m01_06', 'n', ("Slowly. Haste is a failing.", "慢一点。急躁是过失。"), ("Careful. They'll dock our pay.", "小心。会扣我们工钱的。"), ("Careful with that. Steady hands.", "小心拿。手要稳。")),
  R('MID_SV_Serve_%s_m02_01', 'h', ("Flawless. I acknowledge our work.", "毫无瑕疵。我认可这次的工作。"), ("Done! That's a clean win.", "干完了！赢得漂亮。"), ("Perfect. Not a thing out of place.", "完美。没有一处不妥。")),
  R('MID_SV_Serve_%s_m03_01', 'n', ("It is finished.", "完成了。"), ("That's that. Drinks?", "就这样。喝一杯？"), ("All done. Shall we go?", "都做完了。走吧？")),
  R('MID_SV_Serve_%s_m04_01', 'h', ("Well done. You as well.", "做得好。你也是。"), ("Not bad for a sellsword, eh?", "对佣兵来说不赖吧？"), ("We make a good team.", "我们配合得不错。")),
  R('MID_SV_Serve_%s_m05_01', 's', ("I performed poorly. I will atone.", "我表现不佳。我会弥补。"), ("Bad roll. Sorry about that.", "手气不好。对不住。"), ("Rotten luck. I dropped it.", "真倒霉。我失手了。"))],
 'Gmap_Explore': [
  R('MID_Gmap_Explore_BAD_%s_001', 's', ("Nothing. The effort was wasted.", "一无所获。白费了力气。"), ("Came up empty. Snake eyes.", "两手空空。最小点。"), ("Nothing. Rotten luck.", "什么都没有。真倒霉。")),
  R('MID_Gmap_Explore_GOOD_%s_001', 'n', ("The search bore fruit.", "搜寻有了成果。"), ("Found something. A fair payout.", "找到东西了。回报还行。"), ("Found something. Not bad.", "找到东西了。不错。")),
  R('MID_Gmap_Explore_PERFECT_%s_001', 'h', ("An exceptional find. I acknowledge it.", "非同寻常的发现。我认可。"), ("Jackpot! Look at this!", "头奖！快看这个！"), ("Oh! Lucky me. Look!", "哦！我真走运。看！"))],
 'Gmap_Wait': [
  R('MID_Gmap_Fix_Normal_%s_m01_001', 'n', ("I will keep the first watch.", "我来守第一班。"), ("Camp. Who's up for cards?", "扎营了。谁来打牌？"), ("I'll take the high ground and watch.", "我去高处守着。")),
  R('MID_Gmap_Fix_Normal_%s_m02_001', 'h', ("The fire is good. Sit.", "火很好。坐吧。"), ("Fire, food, a fair game. Good night.", "有火，有吃的，赌局公道。好夜晚。"), ("Warm fire. My string will stay dry.", "火很暖。弓弦不会受潮了。")),
  R('MID_Gmap_Fix_Normal_%s_m03_001', 'n', ("I am reciting. Do not interrupt.", "我在诵念。别打断我。"), ("Chiara's counting our coin again.", "齐厄伊妍又在数我们的钱了。"), ("Churness lost at dice again.", "齐尔涅修掷骰子又输了。")),
  R('MID_Gmap_Fix_Normal_%s_m04_001', 'n', ("The stars. We were told we outshone them.", "星辰。他们说我们比星辰更亮。"), ("Same stars as back in Arago.", "和亚拉格的星星一样。"), ("I can count more stars than anyone.", "我能数出的星星比谁都多。")),
  R('MID_Gmap_Fix_Normal_%s_m05_001', 'n', ("Hm? I was not asleep. I was still.", "嗯？我没睡。我在入定。"), ("Hm? Just resting my eyes.", "嗯？闭目养神而已。"), ("Hm? I was fletching. Go on.", "嗯？我在粘箭羽。你说。"))],
 'Gmap_CaptureAnimal': [
  R('MID_Gmap_CaptureAnimalFailed_%s_001', 's', ("The beast escaped. Unacceptable.", "那头兽逃了。不可接受。"), ("It got away. I'd bet on the animal.", "它跑了。下次我押动物赢。"), ("It ran. Rotten luck.", "它跑了。真倒霉。"))],
 'LikesDislikes': [
  R('MID_Strengths_%s_m01', 's', ("This is not my discipline.", "这不是我所修之道。"), ("Long odds on this one.", "这事胜算不大。"), ("Not my strong suit.", "这不是我的强项。")),
  R('MID_Strengths_%s_m02', 'n', ("It can be done.", "可以做到。"), ("Fair odds. I'll manage.", "胜算一般。能应付。"), ("I'll manage.", "能应付。")),
  R('MID_Strengths_%s_m03', 'h', ("Leave it to me.", "交给我。"), ("Easy money.", "轻松钱。"), ("I like our chances.", "我看好这事。")),
  R('MID_Strengths_%s_m04', 'h', ("This is what I was made for.", "我正是为此而生。"), ("A sure bet! I'm in!", "稳赢的局！算我一个！"), ("Lucky me. This is my specialty.", "我真走运。这是我的专长。"))],
}
FT = {'MID_FT_CharacterHelp_Shi': ("A Mediator of the Order of Mithras.", "米特拉斯修道会的调停者。"),
      'MID_FT_CharacterHelp_Cir': ("A mercenary from Arago. Chiara's twin.", "亚拉格的佣兵。齐厄伊妍的双胞胎哥哥。"),
      'MID_FT_CharacterHelp_Che': ("A mercenary from Arago. Churness's twin.", "亚拉格的佣兵。齐尔涅修的双胞胎妹妹。")}
exec(src[src.index('n = 0\nfor lang, li in'):])
